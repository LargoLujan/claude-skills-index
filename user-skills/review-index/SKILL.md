---
name: review-index
description: Review or apply changes to the local skills index at {{ROOT}}. Check pinned skills for upstream updates, archived or deleted sources, license changes and usage; research new candidates; write a proposal under reviews/; or apply an approved proposal. Use when the user asks to review, refresh or update the skills index, or to look at or apply a pending index proposal.
---

# Review the skills index

Root: `{{ROOT}}`. The automatic review is `tools/refresh.ps1` or `tools/refresh.sh`, if the user scheduled it (see the
README). This skill is for running it by hand, reviewing a proposal and applying it.

## A. Generate a proposal (by hand)

Follow `{{ROOT}}/orchestrator/REFRESH_PROMPT.md` exactly. Write only under `reviews/`.

## B. Review a pending proposal

Read the `reviews/proposal-*.md` with `Status: pending`, summarize it for the user and ask which items they approve.

## C. Apply what was approved (only with the user's approval)

1. Edit `catalog.json`: add, remove or change entries (`mode` vendor/link, `summary`, `caution`). To move a skill
   to the upstream version: `python tools/sync_skills.py --update --only <name>`. If its domain is not active on this
   machine, add `--all`; the audit does not cover that domain, so read what changed yourself, scripts first, and then
   delete the download. To leave a skill at its pin, add `"hold": {"seen": "<last upstream sha you read>", "reason":
   "..."}` to its entry: it is reported again only when its path changes after that commit.
2. `python tools/sync_skills.py`, and delete the folder of any removed skill under `domains/<domain>/skills/`.
3. `python tools/audit_skills.py`: read new or changed scripts and record the review in the catalog's `review`
   field. If something looks suspicious, leave it out and tell the user.
4. `python skills_index.py build` and `python skills_index.py install` (regenerates the indexes and reinstalls).
5. `python skills_index.py doctor` and show the user the result.
6. Change the proposal header to `Status: applied on <date>` (or `discarded`) and append what was done.

Proposed MCP servers and plugins are never installed from here without a separate, explicit approval.
