# skills-index

**A local, audited index of Claude Code skills that costs almost no context until you need it.**
Built by a data engineer for day-to-day work with Spark, SQL, Microsoft Fabric and Power BI, but it covers 12 domains.

[Full catalog](CATALOG.md) · [Security model](SECURITY.md)

```bash
git clone https://github.com/LargoLujan/claude-skills-index
cd claude-skills-index
python skills_index.py setup --domains data-engineering,microsoft-data,data-analysis
```

That one command downloads the skills pinned to an exact commit, audits them, builds the index and installs four
small skills (one of them is the router), five worker agents and two hooks into `~/.claude`. Requirements: Python 3.9+
and git.
No packages to install. `python skills_index.py install --dry-run` shows exactly what it would touch first.

## The problem

Good skills are scattered across dozens of repos, and installing them all does not scale. Claude Code lists the name
and description of every installed skill in each session, within a budget of
[1% of the context window](https://code.claude.com/docs/en/skills), and drops the descriptions that do not fit. The list
for this catalog would take about 10,700 tokens. In a 200,000-token window there is room for about 2,000, so Claude
stops seeing what most of the skills are for. In a one-million-token window it nearly fits, and you carry it in every
session.

And third-party skills are instructions (sometimes scripts) written by strangers:
[Snyk's ToxicSkills study](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) found a critical issue
in 13.4% of the 3,984 public skills it scanned.

## How it works

Claude Code always lists the names and descriptions of the index's own four skills and five agents. The third-party
skills stay on disk until a task needs one:

| Step | What Claude reads | Estimated cost |
|---|---|---|
| Always loaded | one line per skill and agent of the index; the router's names your active domains | ~900 tokens with three domains, ~1,000 with all twelve |
| 1 | `INDEX.md`: the domain table | ~630 tokens (330 with three domains) |
| 2 | `domains/<domain>/INDEX.md`: one line per skill | 410 to 1,340 tokens |
| 3 | the one `SKILL.md` it picked | whatever that skill weighs |

The first version listed every skill in `INDEX.md`, and a data-engineering lookup cost about 8,100 tokens.
The same lookup (steps 1 and 2) now costs about 1,500. Run `python skills_index.py build --stats` to measure yours.

What is in the catalog today: **118 skills** pinned to a commit, **60** link-only resources, **29** MCP servers
(recommended, never installed for you) across **12 domains**. See [CATALOG.md](CATALOG.md).

## Commands

| Command | What it does |
|---|---|
| `setup [--domains a,b]` | sync + audit + build + install + doctor |
| `domains` | list domains and which ones are active on this machine |
| `sync [--update]` | download skills at their pinned commit (or move pins forward, except the ones on hold) |
| `audit` | list scripts and risky patterns in every skill, write `AUDIT.md` |
| `build [--stats]` | regenerate the indexes and measure their token cost |
| `install [--dry-run]` / `uninstall` | add or remove the router, agents and hooks in `~/.claude` |
| `check` | compare every pin with upstream, read-only, write `reviews/status-*.md` |
| `doctor` | verify everything still holds: pins, content hashes, index, hooks, usage log, last review, pending proposals |

## Safety, in short

- **Pinned**: every skill is fetched at a fixed commit; a content hash detects local changes.
- **Quarantine**: a skill that ships scripts stays out of the index until a human reads them and writes a
  `review` note in `catalog.json`. Any file that is not a known document, data or image type counts as a script.
- **Not redistributed**: third-party skills are not in this repo. They come from their source and keep their license.
- **Read-only upstream checks**: the scheduled review talks to GitHub through `tools/ghread.py`, which can only GET.
- **Reversible install**: backups before overwriting, a manifest, and `uninstall` removes only what it added.
- **Nothing installs itself**: MCP servers and plugins are suggestions. You decide.

Details and the threat model are in [SECURITY.md](SECURITY.md).

## The orchestrator

The main session plans, decides and verifies. Cheaper models do the legwork, each with a self-contained brief and
the right skills from the index. No agent can spawn other agents, so cost does not multiply. The read-only ones have
no edit tools, but they do have `Bash`: see [what that means](SECURITY.md#what-it-does-not-guarantee).

| Agent | Model | Job |
|---|---|---|
| `researcher` | Haiku | search and summarize, read-only |
| `implementer` | Sonnet | one scoped change, verified with tests |
| `reviewer` | Sonnet | review a diff against its spec, read-only |
| `data-analyst` | Sonnet | validate data and SQL through read-only MCP tools |
| `documenter` | Haiku | documentation |

The manual is [orchestrator/ORCHESTRATION.md](orchestrator/ORCHESTRATION.md). The `project-kickoff` skill writes a
`.claude/PROJECT_KIT.md` proposal per project (which skills, agents and MCP servers to use) and installs nothing
without your OK.

## Keeping it fresh

`tools/refresh.ps1` (Windows) and `tools/refresh.sh` (Linux/macOS) run a two-phase review: a deterministic check
with no LLM, then a headless Claude run that may only read, search and write a proposal under `reviews/`. It runs in
restricted mode: your own permissions, hooks and MCP servers are not loaded, so they cannot widen what it may do.
Schedule it about every two weeks:

```powershell
# Windows
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$PWD\tools\refresh.ps1`""
$t = New-ScheduledTaskTrigger -Weekly -WeeksInterval 2 -DaysOfWeek Monday -At 9:30am
Register-ScheduledTask -TaskName 'Skills index review' -Action $a -Trigger $t
```

```bash
# Linux/macOS (cron, 1st and 15th at 09:30)
30 9 1,15 * * PATH="$HOME/.local/bin:/usr/local/bin:$PATH" /path/to/claude-skills-index/tools/refresh.sh
```

Cron starts with a short `PATH`. If it does not include the folder where `claude` is (`which claude`), only the first
phase runs, and `doctor` tells you so.

A SessionStart hook tells you when a proposal is waiting. Applying it is always your call (`review-index` skill).

## Add a skill

Add an entry to `catalog.json` (`"mode": "vendor"` to download, `"link"` to only reference it), then run
`python skills_index.py setup`. If the skill has scripts it will sit in quarantine until you review them.

To leave a skill at its pin although it changed upstream, add a `hold` to its entry, with the last commit you looked at
and why: `"hold": {"seen": "<40-character sha>", "reason": "..."}`. `check` lists it as held until it changes again.

## Settings for this machine

`local.json` sits next to `catalog.json` and is never committed:

```json
{
  "domains": ["data-engineering", "microsoft-data"],
  "agent_tools": {"data-analyst": ["mcp__my-sql__query", "mcp__my-sql__describe_object"]}
}
```

- `domains` is what `setup --domains` writes.
- `agent_tools` adds tools to an agent's `tools:` line when it is installed, for example the read tools of your own
  MCP servers, whose names stay out of this repo. Reinstalling keeps them; a tool the agent disallows is refused.
  Run `python skills_index.py install` after changing it.

## Status and limits

- CI runs on Linux and Windows on every push: the offline tests (Python 3.9 and 3.12), plus an end-to-end job that
  does the one-command setup, the read-only upstream check against the real GitHub API, the scheduled review script,
  `doctor` and `uninstall`. A weekly workflow repeats the upstream check for the whole catalog and keeps one issue with the
  report, opened only when something needs a decision.
- Not covered by CI: the second phase of the scheduled review (headless Claude writing a proposal), which needs
  Claude Code signed in on your machine.
- Token figures are estimates (4 characters per token), good for comparing layouts.

MIT license for the tooling and catalog. Third-party skills keep their own licenses.
