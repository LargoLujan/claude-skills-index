---
name: project-kickoff
description: Start or onboard a project using the local skills index at {{ROOT}}. Analyze the repo or the idea; choose the stack, the index skills, the worker agents, and the MCP servers and plugins to use; then write .claude/PROJECT_KIT.md as a proposal the user approves. Use when the user starts a new project, opens an unfamiliar repo, or asks which skills or tools to use for a project.
---

# Project kickoff

Goal: every project starts from an explicit decision about which skills, agents and tools to use, saved in
`.claude/PROJECT_KIT.md`, which the orchestrator then uses.

## Steps

1. **Existing rules first.** Read the repo's `CLAUDE.md`, its skills (`.claude/skills/`), its `.mcp.json` and any
   relevant memory. If the repo ships its own skills or a deployment protocol, those override the index.
2. **What the project is.**
   - Existing repo: detect the stack (package.json, pyproject, *.csproj, notebooks, *.SemanticModel, pipelines…),
     the structure, and how it is tested and deployed.
   - New project: if information is missing, ask the minimum (goal, intended stack, where it deploys) in a single
     round of questions.
3. **Choose from the index.** Read `{{ROOT}}/INDEX.md` and the indexes of the domains that apply. Pick only what
   will be used (usually 4 to 10 skills). Respect each skill's caution.
4. **Team.** Say which agents fit (`researcher`, `implementer`, `reviewer`, `data-analyst`, `documenter`) and
   whether any typical task in the project needs a different model.
5. **Tools.** From `{{ROOT}}/MCP_CATALOG.md`: which MCP servers already installed are useful and which recommended
   ones would be worth adding **at project scope**, and whether to activate an index domain as a project plugin.
6. **Write the proposal.** Fill in `{{ROOT}}/orchestrator/templates/PROJECT_KIT.template.md` and save it as
   `.claude/PROJECT_KIT.md`. If it already exists, do not overwrite it: write `.claude/PROJECT_KIT.proposal.md` and
   explain the differences.
7. **Ask for approval.** Summarize the proposal for the user. Do not install MCP servers or plugins or touch
   `CLAUDE.md` without their approval. With approval, you may add one line to the repo's `CLAUDE.md` pointing to
   `.claude/PROJECT_KIT.md`.
