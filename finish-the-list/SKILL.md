---
name: finish-the-list
description: "Keep separate deliverables straight when a user accepts or revises a list of tasks, especially across projects. Use for 'all except...', 'finish the rest' and 'what's left from our original list?'. A single task with several steps or a request to choose one priority rarely needs this."
---

# Finish the List

Keep the user's list intact even when the conversation spends most of its time on one item.

## Recover the agreement

- Start from the list the user accepted. Resolve "all" against that specific offer, including its verbs. "Ship A, try B locally, audit C" gives three different stopping points. Count an accepted bonus even if it appeared outside the numbered list.
- Apply later decisions to the affected items in order. Distinguish removed, paused until a condition, reopened and newly added work. A side question, suggestion or worker's plan does not expand scope. On a restart from scratch, distinguish the original inputs from superseded drafts and results.
- Use the current conversation first. If the list is missing, retrieve only the relevant turns of the identified thread if available. Check both earlier proposals and later corrections. Ask only if a remaining ambiguity affects what can safely proceed.

## Check each item at its own stopping point

Keep a small working list in context. For each item track the requested result, strongest direct observation, and any gap or next authorized action. No new project file is needed.

- For a status question, inspect and report only. For execution, carry each active item through its authorized checks. A blocker on one item leaves the others in play. Resume a paused item only when the user's condition is met.
- Compare worker summaries and older reports with evidence for the right revision, environment and user path. When the user widens a symptom or changes a target, retain valid narrower evidence and reopen only the uncovered part.
- A failed check can finish a diagnostic assignment. A working monitor alone cannot finish a repair. A local package may satisfy a preview request while a release still needs destination evidence. Say which is true before deciding to act.
- When the conversation pivots or workers return, check the original list again. Look for the item absent from all reports, the late addition, the paused task accidentally restarted, and the claim supported only by a different item.

## If several Git checkouts could be confused

For trusted local repositories, the optional [checkout helper](scripts/checkouts.py) compares several named worktrees in one call. Pass only relevant roots. In PowerShell, for a default installation, run

```powershell
python "$HOME/.codex/skills/finish-the-list/scripts/checkouts.py" "path to first root" "path to second root"
```

Match each deliverable to its actual path and HEAD. Check edits even when commits match. Staged and unstaged counts can overlap. A missing or shallow comparison is unknown. Errors on one root leave the other results available. The helper reads local Git state only. A cached default branch can be stale, and a commit on it says nothing about a running release. Check the intended destination separately when it matters.

## Close out

Lead with what is still actionable. Account briefly for each agreed result, including specific limits and where the user can try it. Keep paused work separate from things to do now. Mention exclusions only if they clarify scope. If giving a total, distinguish completed assignments from passing checks. If every requested outcome is verified, say so and stop.
