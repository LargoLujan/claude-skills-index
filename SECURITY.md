# Security model

A skill is a set of instructions, and sometimes scripts, written by someone else and handed to an agent that can
read your files and run commands. This index treats every third-party skill as untrusted input.

## What the tooling guarantees

| Risk | Control | Where |
|---|---|---|
| A skill changes upstream after you vetted it | Fetched at a pinned 40-character commit, never a branch | `catalog.json`, `tools/sync_skills.py` |
| A skill changes on your disk by accident | Content hash stored at download and checked by `doctor`; `sync` re-downloads on mismatch. The hash sits next to the skill, so it does not stop someone who can write there | `.source.json`, `tools/doctor.py` |
| A skill ships a script nobody read | Quarantine: no `review` note in the catalog means it is left out of the index. Any file that is not a known document, data or image type counts as a script, and so does anything that starts like a program | `tools/build_index.py` |
| Hidden instructions or exfiltration patterns | Static audit flags network, deletion, obfuscation, credential access, instruction-injection phrases and invisible Unicode. Nothing is executed | `tools/audit_skills.py` → `AUDIT.md` |
| Skills that grant themselves tools or run on load | The audit flags `allowed-tools`, `hooks` and dynamic context in `SKILL.md` | `AUDIT.md` |
| The unattended review writes somewhere it should not | It runs with `--restricted` and `--strict-mcp-config`, so your own allow rules, hooks, agents and MCP servers do not apply and the file tools cannot leave the index folder. Its allow-list: read, search, fetch web pages, start subagents, GET from GitHub, write under `reviews/` | `tools/refresh.*`, `tools/ghread.py` |
| The installer damages your Claude Code setup | Dry run, backups, manifest, exact uninstall; only two hook entries are added to `settings.json` | `tools/install.py` |
| A local setting lets an agent write or spawn agents | `agent_tools` in `local.json` cannot add a tool the agent lists in `disallowedTools` (`Edit`, `Write`, `Agent` for the read-only agents) | `tools/install.py` |
| The usage log leaks project details | It records timestamp, domain, skill and agent type. No paths, no session ids | `tools/log_usage.py` |
| License violations | Skills are not redistributed here; non-copyable licenses are link-only | `catalog.json` (`mode`) |

## What it does not guarantee

- The audit is pattern matching. It finds things to read; it does not prove a skill is safe. The human review is
  the control, the audit only tells you where to look.
- A `review` note covers the skill, not one version of it. When you move a pin, nothing forces a second reading of the
  scripts: the `review-index` skill asks for it, and you have to do it.
- A pinned commit protects against upstream changes, not against a skill that was already bad when it was pinned.
- The read-only agents (`researcher`, `reviewer` and `data-analyst`) have no edit tools and cannot spawn agents, but
  they do have `Bash`, which can write. There, "read-only" is an instruction to a model; what actually stops a command
  is your own Claude Code permissions.
- The unattended review fetches web pages and reads upstream text, and either could try to steer it. The limits above
  bound what it can read and write; they do not make its proposal trustworthy. Read it before you approve anything.
- Skills flagged with a caution in the index can write to real systems (for example Microsoft Fabric CLIs). The rules
  the router and agents carry (never write to production without explicit approval, no tenant-wide sweeps) are
  instructions to a model, not a sandbox. Use read-only credentials and read-only MCP modes wherever they exist.
- The installer cannot tell whether an MCP tool you add through `agent_tools` writes. Give read-only agents read
  tools only.
- Activating a whole domain as a plugin loads those skills permanently, including anything that runs on load.
  Read that domain's entries in `AUDIT.md` first.

## Reporting

Open an issue for anything that is not sensitive. For a vulnerability, use GitHub's private vulnerability reporting
on this repository.
