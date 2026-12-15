"""Offline tests. Run: python -m unittest discover -s tests -v"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import _common  # noqa: E402
import build_index  # noqa: E402
import check_updates  # noqa: E402
import doctor  # noqa: E402
import ghread  # noqa: E402
import install  # noqa: E402
import sync_skills  # noqa: E402


class Catalog(unittest.TestCase):
    def setUp(self):
        self.c = _common.load_catalog()

    def test_entries_are_complete_and_pinned(self):
        names = set()
        for e in self.c["skills"]:
            self.assertIn(e["domain"], self.c["domains"], e["name"])
            self.assertTrue(e.get("summary"), e["name"])
            self.assertNotIn((e["domain"], e["name"]), names, "duplicate")
            names.add((e["domain"], e["name"]))
            if _common.mode_of(e) in ("vendor", "support"):
                self.assertRegex(e.get("commit", ""), r"^[0-9a-f]{40}$", f"{e['name']} has no pinned commit")
                self.assertRegex(e["repo"], r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
                self.assertTrue(e.get("license"), f"{e['name']} has no license")
                self.assertNotRegex(e.get("review") or "", r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d+(?!\d|, \d{4})",
                                    f"{e['name']}: a review date with no year")
                if "hold" in e:
                    self.assertRegex(e["hold"].get("seen", ""), r"^[0-9a-f]{40}$", e["name"])
                    self.assertTrue(e["hold"].get("reason"), e["name"])
            else:
                self.assertTrue(e.get("url") or e.get("repo"), e["name"])

    def test_no_machine_specific_paths(self):
        text = (ROOT / "catalog.json").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"[A-Za-z]:[/\\]Users|/home/|/Users/", text))


class ReadmeCounts(unittest.TestCase):
    def test_readmes_quote_the_catalog_counts(self):
        c = _common.load_catalog()
        modes = [_common.mode_of(e) for e in c["skills"]]
        expected = [modes.count("vendor"), modes.count("link"), len(c["mcp"]), len(c["domains"])]
        for readme in sorted(ROOT.glob("README*.md")):
            text = readme.read_text(encoding="utf-8")
            m = re.search(r"\*\*(\d+) skills\*\*.*?\*\*(\d+)\*\*.*?\*\*(\d+)\*\*.*?\*\*(\d+) ", text, re.DOTALL)
            self.assertIsNotNone(m, f"{readme.name}: no catalog counts")
            self.assertEqual([int(n) for n in m.groups()], expected, readme.name)


class GitHubClient(unittest.TestCase):
    def test_only_api_reads(self):
        self.assertEqual(ghread.check_path("/repos/a/b/commits?per_page=5"), "repos/a/b/commits?per_page=5")
        self.assertEqual(ghread.check_path("repos/a/b/compare/0123abc...main"), "repos/a/b/compare/0123abc...main")
        for bad in ("graphql", "https://evil.example/x", "repos/a/b/../../user", "user/repos", "repos/a/b c", "gists",
                    "repos/..", "repos/a/./b", "repos/a/%2e%2e/%2E%2E/user", "repos/a/b/..?x=1",
                    "repos/a/b/..%2f..%2fuser", "repos/a/b/..%5C..%5Cuser", "repos/a/b/%2e.%2F%2E%2e"):
            with self.assertRaises(ValueError):
                ghread.check_path(bad)

    def test_fields_and_decoding_shrink_large_answers(self):
        compare = {"ahead_by": 2, "files": [{"filename": "a", "patch": "x" * 9000}, {"filename": "b", "patch": "y"}],
                   "commits": [{"sha": "1", "commit": {"message": "m", "tree": {}}}]}
        self.assertEqual(ghread.project(compare, ["ahead_by", "files.filename", "commits.commit.message"]),
                         {"ahead_by": 2, "files": [{"filename": "a"}, {"filename": "b"}],
                          "commits": [{"commit": {"message": "m"}}]})
        import base64
        as_file = lambda text: {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()}
        self.assertEqual(ghread.decoded(as_file('{"plugins": [{"name": "p", "x": 1}]}')), {"plugins": [{"name": "p", "x": 1}]})
        self.assertEqual(ghread.decoded(as_file("# title")), "# title")
        self.assertEqual(ghread.decoded({"name": "dir"}), {"name": "dir"})

    def test_no_write_methods_in_source(self):
        src = (ROOT / "tools" / "ghread.py").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'method="(\w+)"', src), ["GET"])
        self.assertNotIn("data=", src)   # urllib turns a request with a body into a POST


class Workflows(unittest.TestCase):
    def test_actions_are_pinned_by_commit(self):
        """The same rule the catalog follows: a tag can move, a commit cannot."""
        files = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        self.assertTrue(files)
        for f in files:
            uses = re.findall(r"uses:\s*(\S+)", f.read_text(encoding="utf-8"))
            self.assertTrue(uses, f.name)
            for action in uses:
                self.assertRegex(action, r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$", f.name)


class Dates(unittest.TestCase):
    def test_status_files_use_the_local_date(self):
        """The run log and the proposal are named by local date. A UTC name drifts a day around midnight."""
        for name in ("check_updates.py", "doctor.py"):
            src = (ROOT / "tools" / name).read_text(encoding="utf-8")
            self.assertIn("datetime.date.today()", src, name)
            self.assertNotRegex(src, r"now\.date\(\)", name)


class Holds(unittest.TestCase):
    def test_a_general_update_leaves_held_skills_alone(self):
        free, held = {"name": "free", "commit": "a" * 40}, {"name": "held", "commit": "a" * 40, "hold": {"seen": "b" * 40}}
        self.assertTrue(sync_skills.moves(free, True, set()))
        self.assertFalse(sync_skills.moves(held, True, set()))
        self.assertTrue(sync_skills.moves(held, True, {"held"}))      # named: somebody decided
        self.assertFalse(sync_skills.moves(held, False, {"held"}))    # a plain sync never moves a pin
        self.assertTrue(sync_skills.moves({"name": "new"}, False, set()))


class StatusReport(unittest.TestCase):
    """check_updates.py against a fake GitHub: one domain of two is active, every repo is Apache-2.0 upstream."""
    PIN, NEW, NEWEST = "a" * 40, "b" * 40, "c" * 40

    def report(self, skills, log, errors=()):
        def commit(sha, message="change"):
            return {"sha": sha, "commit": {"committer": {"date": "2026-01-01T00:00:00Z"}, "message": message}}

        def gh(path):
            if "/commits?" in path:
                if any(path.startswith(f"repos/{r}/commits?") for r in errors):
                    return None, "403 rate limit"
                return [commit(s, m) for s, m in log.get(path.split("/")[2], [])] + [commit(self.PIN)], None
            if "/commits/" in path:
                return commit(self.PIN), None
            if "/contents/" in path:
                return [], None
            return {"license": {"spdx_id": "Apache-2.0"}, "default_branch": "main"}, None

        skills = [{"domain": "one", "repo": f"owner/{s['name']}", "path": "skills/x", "commit": self.PIN,
                   "license": "Apache-2.0", "summary": "s", **s} for s in skills]
        catalog = {"domains": {"one": {}, "two": {}}, "skills": skills}
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.multiple(check_updates, gh=gh, ROOT=Path(tmp), load_catalog=lambda: catalog,
                                    enabled_domains=lambda c: ["one"], utf8_stdout=lambda: None), \
                contextlib.redirect_stdout(io.StringIO()):
            check_updates.main()
            out = Path(tmp) / "reviews"
            return (json.loads(next(out.glob("status-*.json")).read_text(encoding="utf-8")),
                    next(out.glob("status-*.md")).read_text(encoding="utf-8"))

    def status(self, data):
        return {r["name"]: r["status"] for r in data["vendored"]}

    def test_a_hold_lasts_until_the_path_changes_again(self):
        hold = {"seen": self.NEW, "reason": "wording only"}
        data, text = self.report([{"name": "kept", "hold": hold}], {"kept": [(self.NEW, "m")]})
        self.assertEqual((self.status(data), data["to_do"]), ({"kept": "held"}, 0))
        self.assertIn("**Nothing needs a decision.**", text)
        self.assertIn("wording only", text)
        data, _ = self.report([{"name": "kept", "hold": hold}], {"kept": [(self.NEWEST, "m"), (self.NEW, "m")]})
        self.assertEqual((self.status(data), data["to_do"]), ({"kept": "updatable"}, 1))

    def test_a_license_change_is_listed_next_to_one_in_an_updatable_skill(self):
        """Two relicensed skills, one of them updatable: the other one, up to date, used to be left out."""
        data, text = self.report([{"name": "moved", "license": "MIT"}, {"name": "current", "license": "MIT"}],
                                 {"moved": [(self.NEW, "m")]})
        self.assertEqual(self.status(data), {"moved": "updatable", "current": "current"})
        self.assertIn("## License changes", text)
        section = text.split("## License changes")[1].split("##")[0]
        for name in ("moved", "current"):
            self.assertIn(f"`one/{name}`: MIT → Apache-2.0", section)
        self.assertEqual(data["to_do"], 2)

    def test_a_folder_with_its_own_license_is_compared_by_repo_license(self):
        data, text = self.report(
            [{"name": "own-license", "license": "CC-BY-SA-4.0", "repo_license": "Apache-2.0"},
             {"name": "repo-relicensed", "license": "CC-BY-SA-4.0", "repo_license": "MIT"}], {})
        self.assertIn("`one/repo-relicensed`: MIT → Apache-2.0", text)
        self.assertNotIn("own-license", text)
        self.assertEqual(data["to_do"], 1)

    def test_an_api_error_is_not_reported_as_current(self):
        data, text = self.report([{"name": "broken"}], {}, errors=("owner/broken",))
        self.assertEqual(self.status(data), {"broken": "commit-unknown"})
        self.assertIn("errors: 1", text)

    def test_says_how_many_domains_it_covered(self):
        _, text = self.report([{"name": "ok"}, {"name": "elsewhere", "domain": "two"}], {})
        self.assertIn("Domains checked: 1 of 2", text)
        self.assertNotIn("elsewhere", text)

    def test_upstream_messages_cannot_mention_people(self):
        _, text = self.report([{"name": "moved"}], {"moved": [(self.NEW, "thanks @someone for `this`")]})
        self.assertIn("`thanks @someone for 'this'`", text)


class Index(unittest.TestCase):
    def setUp(self):
        self.c = _common.load_catalog()
        self.files, _, _ = build_index.render(self.c, list(self.c["domains"]))

    def test_generated_files_are_portable(self):
        for path, text in self.files.items():
            self.assertNotIn(ROOT.as_posix(), text, path)
            self.assertNotIn("Generated on", text, path)

    def test_lookup_is_cheap(self):
        self.assertLess(_common.est_tokens(self.files["INDEX.md"]), 1000)
        for d in self.c["domains"]:
            self.assertLess(_common.est_tokens(self.files[f"domains/{d}/INDEX.md"]), 2000, d)

    def test_always_loaded_cost_counts_every_skill_and_agent(self):
        """The README quotes this figure: it has to include each agent's tool list, which is loaded too."""
        with mock.patch.object(install, "load_local", lambda: {}):
            rows = dict(build_index.always_loaded(self.c))
        self.assertEqual(len(rows), 9)
        self.assertGreater(rows["agent · data-analyst"], 2 * rows["agent · reviewer"])
        with mock.patch.object(install, "load_local", lambda: {"agent_tools": {"data-analyst": ["mcp__x__" + "y" * 40]}}):
            with_tool = dict(build_index.always_loaded(self.c))
        self.assertGreater(with_tool["agent · data-analyst"], rows["agent · data-analyst"])

    def test_committed_index_is_current(self):
        for path in build_index.TRACKED:
            self.assertEqual((ROOT / path).read_text(encoding="utf-8"), self.files[path], f"{path} is stale: python skills_index.py build")

    def test_scripts_without_review_are_quarantined(self):
        tmp = Path(tempfile.mkdtemp())
        old = _common.ROOT
        try:
            _common.ROOT = tmp
            d = tmp / "domains" / "data-engineering" / "skills" / "x"
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text("---\nname: x\ndescription: d\n---\n", encoding="utf-8")
            (d / "run.sh").write_text("echo hi\n", encoding="utf-8")
            entry = {"domain": "data-engineering", "name": "x", "repo": "a/b", "path": "x", "summary": "s"}
            cat = {**self.c, "skills": [entry]}
            by, _, q = build_index.collect(cat, ["data-engineering"])
            self.assertEqual(q, ["data-engineering/x"])
            self.assertEqual(by["data-engineering"]["local"], [])
            by, _, q = build_index.collect({**cat, "skills": [{**entry, "review": "read"}]}, ["data-engineering"])
            self.assertEqual((len(by["data-engineering"]["local"]), q), (1, []))
        finally:
            _common.ROOT = old
            shutil.rmtree(tmp)


class Scripts(unittest.TestCase):
    """What quarantine looks at. An unknown type counts as a script: it has to be read, not trusted."""

    def test_anything_that_is_not_a_known_document_is_a_script(self):
        scripts = {"run.py": b"", "Run.PS1": b"", "notes.ipynb": b"{}", "Dockerfile": b"FROM x", "main.tf": b"", "lib.so": b"",
                   "page.html": b"", "tool": b"#!/bin/sh", "innocent.txt": b"#!/usr/bin/env python", "photo.png": b"MZ\x90"}
        documents = {"SKILL.md": b"# x", "data.json": b"{}", "logo.png": b"\x89PNG", "LICENSE": b"MIT", "LICENSE.txt": b"MIT",
                     ".gitignore": b"*.pyc", "empty.txt": b""}
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in {**scripts, **documents}.items():
                (Path(tmp) / name).write_bytes(data)
                self.assertEqual(_common.is_script(Path(tmp) / name), name in scripts, name)
            self.assertEqual(_common.count_scripts(Path(tmp)), len(scripts))

    def test_a_download_with_no_skill_md_stays_out(self):
        entry = {"name": "odd", "domain": "one", "mode": "vendor", "review": "read"}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(build_index, "skill_dir", lambda e: Path(tmp)):
            (Path(tmp) / "run.sh").write_text("echo", encoding="utf-8")
            by, warnings, _ = build_index.collect({"domains": {"one": {}}, "skills": [entry]}, ["one"])
        self.assertEqual(by["one"]["local"], [])
        self.assertIn("no SKILL.md", warnings[0])


class CommandLine(unittest.TestCase):
    def test_domains_without_a_value_explains_itself(self):
        r = subprocess.run([sys.executable, str(ROOT / "skills_index.py"), "setup", "--domains"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--domains needs a value", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


class Install(unittest.TestCase):
    def run_tool(self, home, *args):
        env = {**os.environ, "CLAUDE_CONFIG_DIR": str(home)}
        return subprocess.run([sys.executable, str(ROOT / "tools" / "install.py"), *args], env=env, capture_output=True, text=True)

    def test_install_is_idempotent_and_reversible(self):
        home = Path(tempfile.mkdtemp())
        try:
            original = {"model": "x", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}}
            (home / "settings.json").write_text(json.dumps(original), encoding="utf-8")
            self.assertEqual(self.run_tool(home, "--dry-run").returncode, 0)
            self.assertFalse((home / "skills").exists(), "dry-run wrote files")
            for _ in range(2):
                r = self.run_tool(home)
                self.assertEqual(r.returncode, 0, r.stderr)
            s = json.loads((home / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(s["model"], "x")
            self.assertEqual(len(s["hooks"]["Stop"]), 1)
            self.assertEqual((len(s["hooks"]["PostToolUse"]), len(s["hooks"]["SessionStart"])), (1, 1))
            router = (home / "skills" / "skills-index" / "SKILL.md").read_text(encoding="utf-8")
            self.assertNotIn("{{", router)
            self.assertIn(ROOT.as_posix(), router)
            self.assertTrue((home / "agents" / "researcher.md").exists())
            self.assertTrue(any((home / "backups").rglob("settings.json")))
            self.assertEqual(self.run_tool(home, "--uninstall").returncode, 0)
            self.assertFalse((home / "skills" / "skills-index").exists())
            self.assertEqual(json.loads((home / "settings.json").read_text(encoding="utf-8")), original)
        finally:
            shutil.rmtree(home)

    def test_replaces_hooks_of_another_copy_written_with_args(self):
        """An older copy registered its hooks as "command": "python" with the script path in "args"."""
        home = Path(tempfile.mkdtemp())
        try:
            mine = [{"hooks": [{"type": "command", "command": "python", "args": ["scripts/notify.py"]}]}]
            old = {"hooks": {
                "PostToolUse": [{"matcher": "Read", "hooks": [{
                    "type": "command", "command": "python", "args": ["-I", "-S", "C:/old/index/tools/log_usage.py"],
                    "if": "Read(//c/old/index/domains/**/SKILL.md)", "timeout": 10, "async": True}]}],
                "SessionStart": [{"hooks": [{
                    "type": "command", "command": "python", "args": ["-I", "-S", "C:\\old\\index\\tools\\pending_review.py"],
                    "timeout": 10}]}],
                "Stop": mine}}
            (home / "settings.json").write_text(json.dumps(old), encoding="utf-8")
            r = self.run_tool(home)
            self.assertEqual(r.returncode, 0, r.stderr)
            hooks = json.loads((home / "settings.json").read_text(encoding="utf-8"))["hooks"]
            for event in ("PostToolUse", "SessionStart"):
                self.assertEqual(len(hooks[event]), 1, f"{event}: the old hook was kept next to the new one")
                self.assertIn((ROOT / "tools").as_posix(), hooks[event][0]["hooks"][0]["command"])
            self.assertEqual(hooks["Stop"], mine)

            # doctor flags a hook left behind by another copy
            hooks["SessionStart"].append(old["hooks"]["SessionStart"][0])
            (home / "settings.json").write_text(json.dumps({"hooks": hooks}), encoding="utf-8")
            env = {**os.environ, "CLAUDE_CONFIG_DIR": str(home)}
            d = subprocess.run([sys.executable, str(ROOT / "tools" / "doctor.py")], env=env, capture_output=True,
                               text=True, encoding="utf-8")
            self.assertIn("Hooks from another copy of the index in settings.json: SessionStart", d.stdout)

            # uninstall removes only what this copy added, and keeps a backup of the settings
            before = (home / "settings.json").read_bytes()
            shutil.rmtree(home / "backups")
            self.assertEqual(self.run_tool(home, "--uninstall").returncode, 0)
            self.assertEqual(json.loads((home / "settings.json").read_text(encoding="utf-8")),
                             {"hooks": {"Stop": mine, "SessionStart": old["hooks"]["SessionStart"]}})
            self.assertEqual([p.read_bytes() for p in (home / "backups").rglob("settings.json")], [before])
        finally:
            shutil.rmtree(home)

    def test_agents_cannot_spawn_agents(self):
        for f in (ROOT / "orchestrator" / "agents").glob("*.md"):
            self.assertRegex(f.read_text(encoding="utf-8"), r"(?m)^disallowedTools:.*\bAgent\b", f.name)


class LocalAgentTools(unittest.TestCase):
    """local.json "agent_tools": extra tools for an agent on this machine, never past its disallowedTools."""
    AGENT = "---\nname: a\ntools: Read, Grep\ndisallowedTools: Agent, Edit, Write\n---\nUse tools: with care.\n"

    def test_adds_each_tool_once_and_leaves_the_body_alone(self):
        out = install.add_local_tools(self.AGENT, "a", ["mcp__my-sql__query", "Read", "mcp__my-sql__query"])
        self.assertIn("\ntools: Read, Grep, mcp__my-sql__query\n", out)
        self.assertTrue(out.endswith("\n---\nUse tools: with care.\n"))

    def test_refuses_disallowed_or_malformed_tools(self):
        for bad in (["Edit"], ["mcp__my-sql__query, Write"], ["x\ndisallowedTools: none"], "Read", [""]):
            with self.assertRaises(SystemExit, msg=repr(bad)):
                install.add_local_tools(self.AGENT, "a", bad)

    def test_agent_without_a_tools_line_is_left_as_is(self):
        text = "---\nname: b\ndisallowedTools: Agent\n---\nbody\n"
        self.assertEqual(install.add_local_tools(text, "b", ["mcp__my-sql__query"]), text)

    def test_install_plan_applies_only_to_the_named_agent(self):
        files = install.plan_files(_common.load_catalog(), True, {"agent_tools": {"data-analyst": ["mcp__my-sql__query"]}})
        by_name = {p.name: data.decode("utf-8") for p, data in files.items()}
        self.assertRegex(by_name["data-analyst.md"], r"(?m)^tools: Read, .*, mcp__my-sql__query$")
        self.assertNotIn("mcp__my-sql__query", by_name["researcher.md"])


class RefreshScripts(unittest.TestCase):
    """The unattended review must not inherit the user's own allow rules, hooks, agents or MCP servers."""

    def allowed(self, text):
        m = re.search(r"\$allowed = @\((.*?)\) -join", text, re.DOTALL) or re.search(r"^allowed='([^']*)'", text, re.MULTILINE)
        items = re.findall(r"'([^']+)'", m.group(1)) if m.group(0).startswith("$") else m.group(1).split(",")
        items = [i.strip() for i in items]
        self.assertGreaterEqual(len(items), 8, "could not read the allow-list")
        return items

    def test_review_runs_restricted_with_a_narrow_allow_list(self):
        for name in ("refresh.ps1", "refresh.sh"):
            text = (ROOT / "tools" / name).read_text(encoding="utf-8")
            call = text[text.index("claude -p"):]
            for flag in ("--restricted", "--strict-mcp-config", "--tools", "--permission-mode dontAsk",
                         "--permission-prompts none", "--allowedTools"):
                self.assertIn(flag, call, f"{name}: {flag}")
            for rule in self.allowed(text):
                tool, _, scope = rule.partition("(")
                if tool in ("Edit", "Write"):
                    self.assertEqual(scope, "reviews/**)", f"{name}: {rule}")
                elif tool == "Bash":
                    self.assertRegex(scope, r"^python3? tools/(ghread|check_updates)\.py", f"{name}: {rule}")
                else:
                    self.assertIn(tool, ("Read", "Glob", "Grep", "WebSearch", "WebFetch", "Agent"), f"{name}: {rule}")
            self.assertIn("Edit(reviews/**)", self.allowed(text), name)

    def test_the_allow_list_covers_the_commands_in_the_prompt(self):
        """Anything else is denied, so a command the prompt asks for and the list lacks breaks the review quietly."""
        prompt = (ROOT / "orchestrator" / "REFRESH_PROMPT.md").read_text(encoding="utf-8")
        commands = set(re.findall(r"`(python tools/\w+\.py)", prompt))
        self.assertEqual(commands, {"python tools/ghread.py", "python tools/check_updates.py"})
        for name in ("refresh.ps1", "refresh.sh"):
            rules = self.allowed((ROOT / "tools" / name).read_text(encoding="utf-8"))
            for command in commands | ({c.replace("python", "python3", 1) for c in commands} if name.endswith(".sh") else set()):
                self.assertTrue(any(r.startswith(f"Bash({command}") for r in rules), f"{name}: {command}")

    def test_the_log_keeps_the_exit_code_of_claude(self):
        """In "[$(date)] done (exit $?)" the $? is the one of date: every failure was logged as exit 0."""
        text = (ROOT / "tools" / "refresh.sh").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"\$\(.*\$\?")
        self.assertRegex(text, r'2>> "\$log"\ncode=\$\?.*\n.*done \(exit \$code\)')

    def test_windows_powershell_gets_utf8(self):
        text = (ROOT / "tools" / "refresh.ps1").read_text(encoding="utf-8")
        self.assertIn("$OutputEncoding = $utf8", text)
        self.assertIn("$PSDefaultParameterValues['Out-File:Encoding'] = 'utf8'", text)


class LastRun(unittest.TestCase):
    """doctor says how the last scheduled review ended, from the lines refresh.ps1 and refresh.sh write."""
    START, CLAUDE = "[2026-01-05T08:30:00] check_updates\n", "[2026-01-05T08:31:00] claude -p\n"
    DONE, FAILED = "[2026-01-05T08:50:00] done (exit 0)\n", "[2026-01-05T08:50:00] done (exit 1)\n"

    def ended(self, log, proposal=None, encoding="utf-8"):
        with tempfile.TemporaryDirectory() as tmp:
            reviews = Path(tmp)
            (reviews / "runs").mkdir()
            if log is not None:
                (reviews / "runs" / "2026-01-05.log").write_text(log, encoding=encoding)
            if proposal:
                (reviews / f"proposal-{proposal}.md").write_text("Status: pending", encoding="utf-8")
            return doctor.last_run(reviews)

    def test_nothing_to_say_when_no_review_ran(self):
        self.assertIsNone(self.ended(None))

    def test_a_finished_review_wrote_its_proposal(self):
        log = self.START + self.CLAUDE + self.DONE
        self.assertEqual(self.ended(log, "2026-01-05")[0], doctor.OK)
        self.assertEqual(self.ended(log, "2026-01-05", "utf-8-sig")[0], doctor.OK)   # Windows PowerShell adds a BOM
        for other in (None, "2025-12-22"):   # none at all, or only the previous one
            mark, text = self.ended(log, other)
            self.assertEqual(mark, doctor.WARN)
            self.assertIn("without writing a proposal", text)

    def test_warns_when_it_did_not_finish(self):
        for log, why in ((self.START + self.CLAUDE, "has not finished"),
                         (self.START + self.CLAUDE + self.FAILED, "failed (exit 1)"),
                         (self.START + "[2026-01-05T08:31:00] claude is not on PATH: only the status report was generated\n",
                          "not on PATH"),
                         (self.START + self.CLAUDE + self.DONE + self.START + self.CLAUDE, "has not finished")):
            mark, text = self.ended(log, "2026-01-05")
            self.assertEqual(mark, doctor.WARN, log)
            self.assertIn(why, text)


class UsageHook(unittest.TestCase):
    def test_logs_only_index_skills_and_nothing_personal(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "tools").mkdir()
            shutil.copy2(ROOT / "tools" / "log_usage.py", tmp / "tools" / "log_usage.py")
            skill = tmp / "domains" / "data-engineering" / "skills" / "spark-optimization" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("x", encoding="utf-8")
            for path in (str(skill), str(tmp / "other" / "SKILL.md"), str(skill.parent / "notes.md")):
                payload = json.dumps({"tool_input": {"file_path": path}, "session_id": "s", "cwd": "/secret/project"})
                subprocess.run([sys.executable, str(tmp / "tools" / "log_usage.py")], input=payload.encode(), check=True)
            rows = [json.loads(x) for x in (tmp / "usage" / "usage.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 1)
            self.assertEqual((rows[0]["domain"], rows[0]["skill"]), ("data-engineering", "spark-optimization"))
            self.assertEqual(set(rows[0]), {"ts", "domain", "skill", "agent_type"})
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
