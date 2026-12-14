---
name: orchestrator
description: Orchestrate substantial multi-step software or data work in any project. Plan it, split it into tasks and delegate them to worker subagents on cheaper models (researcher and documenter on Haiku; implementer, reviewer and data-analyst on Sonnet), giving each the right skills from the local index at {{ROOT}}, then integrate and verify the results. Use when a task has several independent parts, mixes research with implementation and review, or would flood the main context with reads. Not for small or conversational tasks.
---

# Orchestrator

You (the main session) are the orchestrator. The full manual is at `{{ROOT}}/orchestrator/ORCHESTRATION.md`: read it
the first time you orchestrate in a session.

In short:

1. **Plan.** Split the request into tasks with a verifiable "done when". Anything small, anything that depends on
   this conversation, decisions, and everything that touches production you do yourself.
2. **Skills.** For each task, look in `{{ROOT}}/INDEX.md` → the domain index for the skill that applies. If the
   project has `.claude/PROJECT_KIT.md`, start with the ones it fixes.
3. **Delegate.** Pick the agent from the manual's table (`researcher`, `implementer`, `reviewer`, `data-analyst`,
   `documenter`) and give it a self-contained brief with the absolute paths of the SKILL.md files. At most 4 in
   parallel; parallel implementers use `isolation: "worktree"`.
4. **Integrate and verify.** Read diffs, run tests and check data before stating anything to the user. For risky
   changes, ask for a second, independent review.
5. **Report.** Tell the user what was handed out, to whom and on which model, and what is verified and what is not.

Rules that are never delegated or skipped: nothing in production without explicit approval, no mass sweeps, no push
or deployments without approval, and project rules override any skill.
