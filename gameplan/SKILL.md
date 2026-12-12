---
name: gameplan
description: "Create, lock, recall, challenge or update a durable GAMEPLAN.md. Use when asked to review a proposal against the project plan, check progress against it or implement work from it."
---

# GamePlan

"Use the plan" means read it as context. Create or edit `GAMEPLAN.md` only when the user asks to create, lock, save or update the plan itself. A request to review a proposal or implement a feature can stand on its own.

Use the path the user names, otherwise `GAMEPLAN.md` at the workspace root. Read the relevant sections. Read the whole plan when locking, materially revising or checking for contradictions. If a needed plan is missing, say so. Use available agreements for independent work and ask only for missing direction that affects the outcome.

## Answer the question asked

- **Recall** what was agreed using the plan alone. Preserve decisions, qualifications and open questions. Save build and release checks for a request about current status.
- **Check current status** against the smallest relevant set of current files, test results or release records. Distinguish the plan's claim, observed state and what remains unknown. A version in a build file alone cannot establish a release. Report discrepancies without editing the plan.
- **Challenge** assumptions, contradictions, stale facts, missing boundaries and opportunity costs. Explain what would change the decision. Leave the file intact unless an update was also requested.
- **Work from the plan** within the user's current request. For implementation, finish the work and run relevant checks. Leave the plan unchanged unless asked to record changes. Ordinary work needs no plan, approval of individual steps or automatic status update.

The user's clear new direction supersedes an earlier decision. Follow it. Ask one focused question only if a material conflict or missing boundary remains unresolved.

## Record an agreement

For a new plan, use [the template](assets/GAMEPLAN.template.md) and replace its guidance with the agreement. A request to lock or save records the decision. Start implementation only when requested.

Keep three core sections concise.

- **Outcome** describes the observable result.
- **Scope** names the products, systems or capabilities included and meaningful exclusions.
- **Guardrails** preserve only constraints and protected decisions that matter across tasks.

Resolve minor omissions reasonably and label real uncertainties. Leave out empty optional sections, placeholders, invented commitments and operational logs. Keep specifications, task tracking and detailed test evidence in their own artifacts.

For an existing plan, patch only the requested parts. Preserve the user's format, unrelated sections, history and rationale. Keep useful optional strategy, status, decisions, questions or next steps. Check the diff against the request and summarize what changed. Recording a plan confers no additional authority.
