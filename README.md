# RobertOS Skills and Agents

Choose a workflow for Codex or a review role for GitHub Copilot. Each Codex
skill installs independently. Each Copilot profile runs in a repository
where you make it available.

[Install a skill](#install-a-skill) · [Browse skills](#active-skills) · [Use a Copilot agent](#github-copilot-agents) · [Run the checks](#repository-validation)

## Install a skill

Pick a package below and ask Codex to install it. For example, to check whether
a change took effect, paste this request into Codex.

```text
Use $skill-installer to install verify-outcome from https://github.com/robertbradley-oss/skills
```

For a different skill, replace `verify-outcome` with the package name shown
after `$` in its example. Codex can pick an installed skill from an ordinary
request. Name it explicitly when you want to be sure which instructions it uses.

```text
Use $verify-outcome to check whether the 7 AM digest ran on schedule. Leave the job alone.
```

Codex normally detects new skills automatically. If one is missing, restart
Codex and check the skill list. See [OpenAI's skills guide](https://developers.openai.com/codex/skills/).

## Active skills

### Project work and releases

| Skill | Use it when you want to | Example request |
| --- | --- | --- |
| [GamePlan](gameplan/) | Recall an agreement, check progress or update `GAMEPLAN.md`. | `Use $gameplan to compare this proposal with our agreed scope. Leave the plan unchanged.` |
| [Finish the List](finish-the-list/) | Track changes to a list of tasks across projects and verify each result. | `Use $finish-the-list to finish the remaining items, keeping the release on hold.` |
| [Next Best Move](next-best-move/) | Choose one priority using the latest project evidence. | `Use $next-best-move to recommend one action and tell me how to verify it.` |
| [Tunnel](tunnel/) | Check whether repeated work still serves the original goal. | `Use $tunnel to check whether another benchmark run would change our decision.` |
| [Clean Up](clean-up/) | Finish an implementation or audit workspace clutter. | `Use $clean-up to review leftover files without moving or deleting anything.` |
| [Run General QA](run-general-qa/) | Check whether a project works and identify gaps in test coverage. | `Use $run-general-qa to test this library and a sample consumer. Leave the files unchanged.` |
| [Simplify](simplify-report/) | Understand an existing report or log. | `Use $simplify-report to explain why CI failed even though the unit tests passed.` |
| [Verify Outcome](verify-outcome/) | Check what actually changed at the destination. | `Use $verify-outcome to see which build is running in production and whether export works.` |
| [Ship and Verify](ship-and-verify/) | Carry out approved release steps and confirm each result. | `Use $ship-and-verify to commit and push only the export fix. Nothing should go live.` |
| [Clean Handoff](clean-handoff/) | Preserve decisions, evidence and the next authorized step across tasks. | `Use $clean-handoff to write a brief for a new chat. Keep the work on hold.` |

**Which one should I use?** If you already have a deployment log, Simplify
can explain it. To find out what users see now, use Verify Outcome. To ship a
build, use Ship and Verify and specify the destination. A push that would
automatically deploy beyond your request should stop before it changes the remote.

### Interviews, reviews, and decisions

| Skill | Use it when you want to | Example request |
| --- | --- | --- |
| [Knowledge Interview](knowledge-interview/) | Capture the steps and exceptions an expert relies on. | `Use $knowledge-interview to interview me and write a guide for a new teammate.` |
| [Proposal Reviewer](proposal-reviewer/) | Check the claims that matter to a decision. | `Use $proposal-reviewer to find the assumptions we need to verify before signing.` |
| [Meeting Brief](meeting-brief/) | Prepare a meeting or extract decisions and owners from notes. | `Use $meeting-brief to separate commitments from suggestions in these notes.` |
| [Decision Coach](decision-coach/) | Compare options against your priorities. | `Use $decision-coach to help me weigh a cheaper plan against better support.` |
| [Reconcile Reports](reconcile-reports/) | Trace a disagreement between totals. | `Use $reconcile-reports to explain the gap between these spreadsheets and quantify what remains unresolved.` |

### Learning, evidence, and measurement

| Skill | Use it when you want to | Example request |
| --- | --- | --- |
| [Practice Coach](practice-coach/) | Learn through exercises and feedback. | `Use $practice-coach to quiz me on percentages and adapt to my mistakes.` |
| [Feedback to Findings](feedback-to-findings/) | Find themes without losing exceptions or double-counting responses. | `Use $feedback-to-findings to summarize the strongest patterns in these reviews.` |
| [Check My Analysis](check-my-analysis/) | Check calculations and the evidence for a conclusion. | `Use $check-my-analysis to see whether these numbers support our conclusion.` |
| [Measure Success](measure-success/) | Define a baseline, target and guardrails. | `Use $measure-success to define how we should evaluate onboarding.` |
| [Research Brief](research-brief/) | Write a research assignment with clear evidence requirements. | `Use $research-brief to plan a fair comparison of these options. Hold off on the research.` |

### UI implementation and robustness

| Skill | Use it when you want to | Example request |
| --- | --- | --- |
| [UI Stress Test](ui-stress-test/) | Reproduce layout problems with extreme content and narrow widths. | `Use $ui-stress-test to find clipping in this dialog with long labels.` |
| [Visual UI QA](visual-ui-qa/) | Find layout and interaction problems in a running web app. | `Use $visual-ui-qa to check that the menu opens and closes by mouse and keyboard on phone and desktop layouts.` |
| [Form Flow Fixer](form-flow-fixer/) | Repair validation, submission and recovery problems. | `Use $form-flow-fixer to preserve input after a failed submission and test keyboard retry.` |
| [UI State Completeness](ui-state-completeness/) | Check loading, empty, error and out-of-order states. | `Use $ui-state-completeness to check what happens when an older search finishes last.` |
| [Design System Fit](design-system-fit/) | Apply the product's existing components and visual conventions. | `Use $design-system-fit to build this screen with our existing controls.` |
| [Motion Resilience](motion-resilience/) | Check interrupted animations and reduced motion. | `Use $motion-resilience to test this drawer when it closes and reopens rapidly.` |

Use the UI packages' examples in an isolated environment with your project's
browser tools. Record what you actually observed in the running interface.
Keep simulated results separate from any checks against real integrations.

## Clean Handoff

A request for a brief produces copyable Markdown. It preserves the current
goal, the user's decisions, unresolved questions, source links, revision-specific
test results and the next authorized action. For research, retain the evidence
standard and any missing sources.

- To resume work here, ask `$clean-handoff` to reconcile the brief with the current workspace.
- To deliver context, identify the destination task and say when work may begin.
  A task may start as soon as it receives a message. If nothing may start and
  the host has no draft option, keep the brief in the source chat.
- To move a task with its Git state, check that the host supports migration
  and verify which files transferred. A delivered brief alone leaves file
  access and execution unconfirmed.

Reading a conversation, creating a cloud task, sending a message and receiving
an acknowledgment each depend on the available tools and permissions.

## Clean Up

[Task finishing](clean-up/TASK_FINISHING.md) covers scoped edits, organization,
reference updates and validation. For example, ask Codex to finish the feature
you started and leave unrelated work intact.

```text
Use $clean-up to finish this implementation, update affected references,
inspect leftovers and run the relevant checks.
```

A [workspace audit](clean-up/OPERATIONS.md) starts read-only. It reviews generated
files, temporary output, old releases, duplicates, file organization, Git branches,
worktrees and potentially unused code. An incomplete Git check leaves dependent
decisions unresolved. An ordinary folder can still receive a filesystem review.

| Stage | What happens |
| --- | --- |
| Triage | Reviews evidence and identifies what to keep or investigate. |
| Discover | Lists raw leads when requested. |
| Inspect | Checks exact paths or Git targets and records their current state. |
| Apply | Rechecks approved targets, rejects changed evidence and preserves recovery options. |

A suggested removal still needs approval for the specific target. Path and Git
approvals are separate. Duplicate findings, possible dead code and suggested
moves require a separate review before editing.

## GitHub Copilot agents

| Agent | What to ask |
| --- | --- |
| [Bug Reproducer](.github/agents/bug-reproducer.agent.md) | Reproduce issue 123 with a failing regression test and report the exact command. |
| [Docs Verifier](.github/agents/docs-verifier.agent.md) | Run the README quick start in a fresh environment, correct inaccuracies and retest. |
| [Skill Auditor](.github/agents/skill-auditor.agent.md) | Check these skill definitions for broken references and conflicting instructions. |
| [Release Evidence](.github/agents/release-evidence.agent.md) | Trace a change from its commit through CI, deployment and live verification. |

Open [GitHub Agents](https://github.com/copilot/agents), choose
`robertbradley-oss/skills` and select a profile. Availability depends on your
Copilot account and repository settings. In Copilot CLI, use `/agent`.

To use a profile elsewhere, copy the desired `.agent.md` file to
`.github/agents/` in that repository and commit it to the default branch.
See the [setup guide](.github/agent-support/README.md) for the optional
Python checker and [evaluation cases](.github/agent-support/EVALUATION.md)
for testing agent behavior.

## Repository validation

For a quick local check, run these commands from the repository root in a
Python 3.12 or newer virtual environment.

```sh
python -m pip install PyYAML==6.0.3
python .github/scripts/validate_skills.py
python .github/agent-support/audit_definitions.py .
```

The first script compares the catalog with the top-level packages and checks
metadata, default prompts and sample data. The second checks skill and agent
definitions, including local links. The [validation workflow](.github/workflows/validate.yml)
also runs the Python and Node.js test suites on Linux, macOS and Windows.
Use Node.js 24 and Git for the full set of checks.

When adding a skill, put `SKILL.md` and `agents/openai.yaml` in its top-level
folder. Link that folder once in the first column of a catalog table and include
an example with the exact `$skill-name`. The validator discovers the package
automatically.

To evaluate behavior, use the examples in a package's `tests/cases.json` where
available. Run the request in a fresh chat with an isolated project, then
repeat with the skill named. Keep expected results out of the prompt. Compare
the answer, tool calls and file changes with the criteria. Use simulated
destinations for releases and handoffs. The automated checks cover package
structure and code. Live model behavior requires separate evidence.
