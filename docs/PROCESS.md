---
title: Agile process reference
type: reference
status: active
updated: 2026-12-07
---

# The agile process

> **Conclusion:** When the user turns agile on, the plugin follows six steps with two approval gates. The seven-step workflow and features marked **(roadmap)** are the approved target.

[Tiếng Việt](PROCESS.vi.md)

**Contents**

1. [Available today and roadmap](#current-and-roadmap)
2. [Definitions and concepts](#concepts)
3. [Steps](#steps)
4. [Modes and commands](#commands)
5. [States and scales](#status)
6. [Roles and tiers](#roles)
7. [Gates and signers](#gates)
8. [Four stop conditions](#stop-conditions)
9. [Seven always-blocked actions](#always-blocked)
10. [Work sizes](#sizes)
11. [Document catalog](#documents)
12. [Skill structure](#skills)
13. [Governing rules and further reading](#sources)

<a name="current-and-roadmap"></a>

## 1. Available today and roadmap

| Available today | Approved target |
|---|---|
| Six steps from intake through lessons, with two approval gates | Seven-step workflow (roadmap), with Step 0 to enable agile and Step 2 for research |
| Session or repository switch, auto and manual modes | Two levels of delegation with Autopilot (roadmap) |
| Four documents from medium size upward: SPEC, PLAN, PROGRESS, REPORT, plus HANDOFF as needed | `RESEARCH.md` and `SUMMARY.html` (roadmap), plus a document name mapping for OpcOS (roadmap) |
| SPEC and PLAN review, a traceability table, and independent verification | SPEC checklist, two-way reconciliation, test lock receipts, and the convergence rule (roadmap) |
| The `worktrees` skill covers separated working trees | Sprint `isolation` option (roadmap) |
| Individual skills grouped by work type | One root skill and 12 branches (roadmap) |

The active rules live in [AGENTS.md](../AGENTS.md) and the [six-step process](../method/process.md). The roadmap sections follow the roadmap analysis approved on 7 December 2026.

<a name="concepts"></a>

<a id="concepts"></a>

## 2. Definitions and concepts

| Concept | Meaning |
|---|---|
| Agile on and off | Off by default. The user types the command to change the switch. While off, ordinary work follows the project rules. |
| Auto | The default mode when enabled. The Gate Delegate signs within the authorization, subject to the exceptions in section 7. |
| Manual | The user signs both gates, decides at stop points, and selects the version. |
| Autopilot (roadmap) | Two levels of delegation. One reserves Gate 2 for the user, and full mode delegates both gates to a Tier 4 signer. |
| Gate Delegate | A Tier 4 signer in a fresh session, separate from the implementer and the sprint's Advisor. Signs within the authorization. |
| Gate 1 and Gate 2 | Gate 1 approves the specification and plan before execution. Gate 2 accepts the result before choosing how to handle the branch within the authorization. |
| Tier | Capability level tied to a role, spanning source gathering, implementation, analysis and technical review, business review, and gate signing. |
| Hard-floor and guard files | Files that hold core rules or guard mechanisms. When PLAN names one of these files, the gates currently go to the user. |
| Five-point approval | State the change, its location, its effect, its benefit, and its risks with a rollback. The user approves in chat before a rule edit. |
| Four stop conditions | Irreversibility, security or secrets, impact outside scope, or a broken plan. See section 8 for where to stop. |
| Seven always-blocked actions | The closed list in section 9. A delegate can defer, drop, or change how the blocked action is approached. |
| Work size | Determines records, verification, and gates. Risk can only raise the size. |
| `RESEARCH.md` (roadmap) | A single evidence file before SPEC, located directly in the sprint plan directory alongside SPEC and PLAN. Each claim is observed, inferred, or unknown. |
| SPEC checklist (roadmap) | A checklist for specification review before Gate 1. |
| Reconciliation and extended reconciliation (roadmap) | Check research against SPEC and trace stories through measurable criteria in both directions. The extended pass checks rules, floor files, open work, edge cases, and rollback. |
| Test lock receipt (roadmap) | Record the command, the failing test result, the test file's SHA-256 hash, and the reviewer. Compare the hash when the test passes. |
| Convergence rule (roadmap) | A requirement without a passing verification result returns to execution. At most three repair rounds per assignment. |
| `isolation` (roadmap) | Isolate a sprint with a separate working tree, an OpcOS Git lane, or a shared working tree, subject to work size and availability. |
| Slice | One package of roadmap work. It receives a sprint identifier when opened. Slices in a wave can run in parallel when their file scopes are separate. |
| Record and item identifiers | Registers allocate stable identifiers for requests, features, and sprints. Each document has its own prefixes for items. |
| `SUMMARY.html` (roadmap) | A self-contained HTML summary for readers, generated after an authorized merge and push succeed. It draws its content and numbers from verified records. |
| Orbit Mission and Task (roadmap) | One Mission per sprint and one Task per work item, each with its own repair cycle, within the framework signed by the user. |

See [id-convention](../skills/id-convention/SKILL.md) for identifiers, short names, dropped items, and cross-references.

Sprint documents and root registers use the following **identifier prefixes**. Each prefix identifies the stated item type.

| Document or register | Prefix and item type |
|---|---|
| Root registers | `RQ-` request, `FS-` living feature specification, `SPR-` sprint. |
| SPEC | `US` user story, `FR` functional requirement, `SC` success criterion, `CQ` clarification question. |
| PLAN | `TK` task, `RK` risk, `DN` decision for the user. |
| PROGRESS | `BR` blocker. |
| REPORT | `VR` verification result, `RF` review finding, `LN` lesson, `CO` carry-over. |

<a name="steps"></a>

<a id="steps"></a>

## 3. Steps

### The six current steps

| Step | Work | Owner and result |
|---|---|---|
| 1 | Intake | The Analyst sends one message covering the goal, work size, and whether a sprint is needed, without waiting for a reply. Work that needs a record gets an entry in REQUESTS. |
| 2 | SPEC → PLAN → Gate 1 | The Analyst writes SPEC and the Architect writes PLAN. At medium size and above, a Tech Reviewer or Advisor reviews the plan. The signer approves before implementation. |
| 3 | Execution | The Implementer and QA follow PLAN and update PROGRESS. Technical adjustments within scope are logged. |
| 4 | Verification | A Business Reviewer and a Tech Reviewer verify independently as appropriate to size. Open Block or Must fix findings send the work back to Step 3 under the review-loop rules. |
| 5 | REPORT → Gate 2 | The Analyst collects evidence, findings, usage, rollback, and carry-over. The signer issues the acceptance verdict. |
| 6 | Lessons | The Analyst records the lesson, where it lives, and any proposal to change the rules. |

Steps 3–4 repeat. After three repair rounds in an assignment, a repeated error, lack of progress, or unresolved regression ends that assignment and triggers a handoff to a higher tier within the authorization. The recipient has a separate repair cycle. See [process, section 6](../method/process.md#6-bước-4--kiểm-định-bởi-agent-khác-vòng-lặp).

### Seven steps after enabling agile (roadmap)

Step 0 (roadmap) enables the process. The seven work steps are numbered 1 through 7.

| Step | Work | Owner and result |
|---|---|---|
| 0 | Enable agile and choose a mode (roadmap) | The user enables the switch and selects a mode and an `isolation` option (roadmap). |
| 1 | Intake (roadmap) | The Tier 3 Analyst sends a single intake message and adds a request to REQUESTS. |
| 2 | Research and clarify (roadmap) | The coordinator looks for `RESEARCH.md` (roadmap) in the plan directory. A Tier 1 Researcher fills gaps or carries out new research. Analyst and Architect discuss it once, twice at most. |
| 3 | SPEC → PLAN → review → Gate 1 (roadmap) | Analyst and Architect write the records. An Advisor in a fresh session reviews them with the SPEC checklist and two-way reconciliation (roadmap), then the authorized signer signs. |
| 4 | Execution (roadmap) | A Tier 2 Implementer works in the assigned working tree, updates PROGRESS, and records the test lock receipt (roadmap). |
| 5 | Verification (roadmap) | A Tier 3 Tech Reviewer and a Tier 4 Business Reviewer verify. Rule changes require two independent Tech Reviewers. The convergence rule (roadmap) returns requirements without passing evidence to Step 4. |
| 6 | REPORT → Gate 2 → branch handling (roadmap) | The signer accepts the result. A pass and authorization allow merge, push, and working-tree cleanup. The coordinator generates `SUMMARY.html` (roadmap) after the merge and push succeed. |
| 7 | Lessons (roadmap) | The Analyst records lessons and proposes rule changes when warranted. |

**Sprint isolation (roadmap).** The `isolation` option (roadmap) defaults to `worktree` at medium size or above and places the working tree outside the plugin directory. `lane` uses an OpcOS Git lane once supported. `shared` is for direct and tiny work.

**Research (roadmap).** For medium and larger sprints, maintain one `RESEARCH.md` (roadmap) directly in the plan directory, alongside SPEC and PLAN. Use a research section in `SPRINT.md` or `TASK.md` for the corresponding smaller sizes. The `evidence/` directory holds other evidence.

**Record review (roadmap).** Carry each observation into SPEC or record why it was left out. Two-way reconciliation (roadmap) connects stories, requirements, tasks, and criteria, with a measurement command for every criterion. Extended reconciliation (roadmap) checks floor files, conflicts with open work, edge cases, and rollback. Record unknowns as clarification questions or explicit assumptions.

**Test lock receipt (roadmap).** Run the test to see it fail for the intended reason, record a receipt, and verify the hash when it passes. A Tech Reviewer can unlock a technically incorrect test and log the decision in PROGRESS. A change to the expected result triggers a stop.

**Convergence rule (roadmap).** After three repair rounds in an assignment, Tier 4 decides in auto mode and the user decides in manual mode.

<a name="commands"></a>

## 4. Modes and commands

The switch table applies in Claude Code when the plugin's command hook has run.

| User types | Effect |
|---|---|
| `/agent-agile-team:agile` | Enable auto mode for the current session. |
| `/agent-agile-team:agile always` | Enable agile for every session in the repository. |
| `/agent-agile-team:agile manual` | Enable manual mode, with the user signing both gates. |
| `/agent-agile-team:agile stop` | Turn agile and secure off for this session and clear manual and always for the repository. Secure is unchanged in other sessions. |
| `/agent-agile-team:agile status` | Report state without changing it. |
| `/agent-agile-team:agile secure` or `/agent-agile-team:agile secure on` | Turn secure on for this session, independently of agile. |
| `/agent-agile-team:agile secure off` or `/agent-agile-team:agile secure stop` | Turn secure off for this session, leaving agile as it was. |
| `/agent-agile-team:agile autopilot` (roadmap) | Unavailable. Typing this command does nothing. |
| `/agent-agile-team:agile autopilot gate2` (roadmap) | Unavailable. Typing this command does nothing. |

Claude Code also recognizes the short form `/agile`. If a session has no `SessionStart` state line, check whether the plugin and hook ran. The skill reads and reports state and records one pause blocker per open sprint after an effective `stop`. See the [agile skill](../skills/agile/SKILL.md).

| Support command | Effect |
|---|---|
| `/agent-agile-team:explain` | Explain the preceding message, a quoted passage, or a named file in plain language while preserving the facts. [Explain skill](../skills/explain/SKILL.md) |
| `/agent-agile-team:progress-report` | Read registers, sprint records, and Git to report progress. It works while agile is off and accepts a sprint identifier or a path. [Progress report command](../commands/progress-report.md) |
| `/agent-agile-team:agile-goal` | Print a `/goal` block from the open or specified sprint. The user sends the block to set the goal. [Agile goal command](../commands/agile-goal.md) |

### Codex and Antigravity

| How to work | Status |
|---|---|
| Switch from a chat command | Neither host has the switch hook. Without the state line, process skills opt out and the project's written behavior rules still apply. |
| Assign work directly | Name the task and relevant skill in chat. Use `TASK.md` if you want a short record for a clearly scoped, tiny task. |
| Fallback | The user runs `python scripts/agile_state.py always --project <project-dir>` and pastes the `agile: ON …` line from `status`. The current rules mark this fallback **Not run** on both hosts. |

The fallback sets a repository flag in shared state. A Claude Code session on the same repository can report `non-hook ON`. Secure remains independent. See [rules for the three hosts](../method/agile.md#9-ba-host), the [Codex guide](../hosts/codex/README.md), and the [Antigravity guide](../hosts/antigravity/README.md).

<a name="status"></a>

## 5. States and scales

| Record | Values and meaning |
|---|---|
| Gate 1 in SPEC and PLAN | `pending` while awaiting approval. A pass is `approved` and opens execution. Revise and resubmit when changes are required. |
| Gate 2 in REPORT | Pass (`pass`), Conditional pass (`conditional_pass`), or Fail (`fail`). Use `pending` while awaiting a signer. |
| Request in REQUESTS | New · in progress · done · dropped. |
| Sprint in SPRINTS | Pass · Conditional pass · Fail · dropped. Leave the close date blank while the sprint is open. |
| Task in PROGRESS | Not run · In progress · Pass · Fail · Not applicable (give the reason) · dropped. |
| Individual check in REPORT | Pass · Fail · Not run · Not applicable. Evidence includes the command and actual outcome, or a file location. |

Not run and Not applicable never count as Pass. Keep the identifier of a dropped item and record its dropped status. See the [REQUESTS](../templates/registry/REQUESTS.md), [SPRINTS](../templates/registry/SPRINTS.md), [PROGRESS](../templates/sprint/PROGRESS.md), and [REPORT](../templates/sprint/REPORT.md) templates.

| Finding level | Action |
|---|---|
| Block | Fix in the current round before issuing a pass. |
| Must fix | Fix before Gate 2. Start another round if verification has already run. |
| Should fix | May be deferred as carry-over with an owner. |
| Note | Record the observation or suggestion for the implementer to consider. |

Gate 2 passes when no Block or Must fix findings remain open and every success criterion has a passing verification result. A conditional pass records its conditions and carry-over. A remaining Block or a mandatory criterion without a pass leads to Fail. See the [severity and verdict scales](../method/severity.md).

<a name="roles"></a>

## 6. Roles and tiers

| Role | Tier | Main responsibility |
|---|---|---|
| Researcher | Tier 1 | Gather and cite sources for a research dossier so that the analyst can draw conclusions. |
| Implementer | Tier 2 | Deliver the code, tests, or documentation assigned in the task. |
| QA | Tier 2 | Run tests, measure coverage, check the browser, and record verification results. |
| Analyst | Tier 3 | Handle intake, write SPEC, coordinate, record decisions, and write REPORT and lessons. |
| Architect | Tier 3 | Write PLAN and record architectural decisions. |
| Tech Reviewer | Tier 3 | Review code, tests, security, and data. Add specialist review for higher risk. |
| Business Reviewer | Tier 4 | Verify the stories, requirements, and success criteria. |
| Advisor | Tier 4 | Critique SPEC and PLAN before Gate 1. Drafting and signing belong to the corresponding roles. |
| Gate Delegate | Tier 4 | Signs both gates by default within the authorization. Uses a fresh session, separate from the implementer and the Advisor, at a tier at least as high as the implementer's. |
| User | Tier 5 | A tier reserved for humans. Signs or decides according to the mode and the guard rules. |

Implementers do not grade their own work. Assign by role and tier, and record the actual role, tier, model, and effort in PROGRESS. When the tier's quota runs out, stop its work and report it. See [roles and tiers](../method/agile.md#12-vai-và-tier), [role cards](../roles/README.md), and the [tier table](../tiers/README.md).

<a name="gates"></a>

<a id="gates"></a>

## 7. Gates and signers

| Decision point | Manual | Auto | Autopilot with human Gate 2 (roadmap) | Full Autopilot (roadmap) |
|---|---|---|---|---|
| Assign work and authorize merge and push | User | User | User | User |
| Five-point approval before a rule edit | User | User | User | User |
| Gate 1 | User | Gate Delegate, with the user exceptions below | Tier 4 within the authorization | Tier 4 within the authorization |
| Authorized stop decisions | User | Gate Delegate handles authorized decisions. A broken PLAN stops the sprint. | Tier 4 can submit a new plan within scope. | Tier 4 can submit a new plan within scope. |
| Gate 2 Pass | User | Gate Delegate, with the user exceptions below | User | Tier 4 within the authorization |
| Gate 2 Conditional pass | User | Stop to address conditions. Allow one repair round and another signing. Matters that need the user go into the final report. | User | Tier 4 can approve an authorized merge if every condition is in REQUESTS and none is an always-blocked action. |
| Seven always-blocked actions | Defer the action and report it | Defer the action and report it | Defer the action and report it | Defer the action and report it |

**Route gates to the user.** When PLAN lists a hard-floor or guard file, `gate-route-floor` routes the gates to the user.
Examples include [AGENTS.md](../AGENTS.md), the [process](../method/process.md), [sizing](../method/sizing.md), [agile rules](../method/agile.md), guards for [intake](../skills/intake/references/agile.md), [execution](../skills/running-sprint/references/agile.md), [closing](../skills/closing-sprint/references/agile.md), and the [hook configuration](../hooks/hooks.json).

Gates also go to the user if they sign directly or if the sprint carries `secret` or `auth` risk tags. Rule edits require five-point approval before the edit. Autopilot (roadmap) would let Tier 4 sign for an authorized rule file named in `delegation.files` after the user has granted that approval. The `secret` and `auth` guard rules still apply.

Under the current rules, push, pull request, merge to `main`, tag, and release require authorization in PLAN and a passing Gate 2. See [authorization and channels](../method/agile.md#4-lời-cấp-và-kênh), the [Git rules](../method/git-conventions.md), and the tiny-work exception in section 10.

<a name="stop-conditions"></a>

## 8. Four stop conditions

| Condition | Example |
|---|---|
| (a) Irreversible or destructive action | Delete data or rewrite Git history. |
| (b) Security or secrets | Open a file containing keys or change authentication permissions. |
| (c) Impact outside the assigned scope or working tree | Deploy a service, send a message, or edit a file outside the assignment. |
| (d) Broken PLAN | A false assumption changes the success criteria, or continuing would require guesswork. |

Record the blocker in PROGRESS, stop at the affected step, and continue independent work where possible. Conditions (a) and (b) belong to the user. The Gate Delegate can defer, drop, or change the approach. For (c), the Gate Delegate handles the matter within the authorization or records it in the final report. Condition (d) stops the entire sprint.

The two gates, the checkpoint after the third verification round, and tier quota exhaustion have their own handling. See [the four stop conditions](../method/process.md#5-bốn-điều-kiện-dừng-giữa-chừng).

<a name="always-blocked"></a>

## 9. Seven always-blocked actions

Section 5 of the agile rules defines seven **guard keys** for actions that must stop and be reported.

| Key and short name | Action |
|---|---|
| `secret` · Secrets | Read, write, or print secrets. |
| `auth` · Authentication and permissions | Change authentication or permissions. |
| `rules_unlisted` · Unlisted rule | Edit a rule file when it is absent from `delegation.files` and lacks five-point approval. |
| `user_soul` · User profile | Write USER or SOUL. |
| `license` · License | Change the license. |
| `network_fetch` · Real data download | Fetch real data from the network without permission for each URL. |
| `irreversible_delete` · Irreversible deletion | Delete data in a way that cannot be undone. |

The Gate Delegate can defer, drop, or change the approach. Record the blocked action under items that need the user in the final report and continue independent work. See [always-blocked actions](../method/agile.md#5-những-thứ-luôn-chặn).

<a name="sizes"></a>

## 10. Work sizes

| Size | When it applies | Records, verification, and gates |
|---|---|---|
| Direct work | One or two actions with a clear result, or the user explicitly says no sprint is needed. | No sprint records. Self-check using fresh evidence. Guards and prohibited actions still apply. |
| Tiny | A wording or single-location change without a change to behavior or permissions. | `TASK.md` with Plan and Result. Gate 1 is approved by the assignment, and Gate 2 is included in the final response. A Tech Reviewer signs if delegated, with no separate Gate Delegate. Record that self-checks are not independent, with a verdict of at most Conditional pass. |
| Small | One requirement and a local change to an existing flow, with no contract change. At most four top-level tasks and eight estimated agent sessions. | `SPRINT.md` combines SPEC, PLAN, PROGRESS, and REPORT. One independent reviewer covers business and technical concerns. Both gates apply. |
| Medium | A new behavior or flow, or more than one functional requirement. | Four full records. A Tech Reviewer or Advisor reviews PLAN before Gate 1, and both reviewer roles verify in Step 4. |
| Large | Multiple parts, a contract, interface or schema change, or high risk. | Four records, a contract change section, an architecture decision record (ADR), and a rollback plan. Add specialist review, rehearse applicable data migration, and check rollback at Gate 2. |
| Program | Multiple goals or slices, with one goal per sprint. | `ROADMAP.md` schedules the slices. Each sprint keeps the records and gates appropriate to its size. |

Risk raises the size. When in doubt between two sizes, select the larger one. A reduction is for the user to decide at Gate 1. See the [sizing rules](../method/sizing.md).

<a name="documents"></a>

<a id="documents"></a>

## 11. Document catalog

The file names below are for sprint records. The Step column uses the current step numbers, except in rows marked (roadmap).

| File | Step | Author | Contents | Availability | Required size |
|---|---|---|---|---|---|
| `RESEARCH.md` (roadmap) | 2 (roadmap) | Researcher and Analyst | Sources, claims with statuses, and discussion outcome. One file in the plan directory. | (roadmap) | Medium and up. Small and tiny use a research section in the combined file (roadmap). |
| [SPEC.md](../templates/sprint/SPEC.md) | 2 | Analyst | Goal, stories, requirements, measurable success criteria, exclusions, and questions. | Available | Medium and up, combined section for small. |
| [PLAN.md](../templates/sprint/PLAN.md) | 2 | Architect | Tasks, files, check commands, traceability, risks, decisions, and authorization. | Available | Medium and up, combined section for small. |
| [PROGRESS.md](../templates/sprint/PROGRESS.md) | 3–4 | Sprint coordinator | Per-task status, evidence, log, blockers, and repair rounds. | Available | Medium and up, combined section for small. |
| [REPORT.md](../templates/sprint/REPORT.md) | 5–6 | Analyst with reviewers | Verification results, findings, conditions, usage, rollback, and lessons. | Available | Medium and up, combined section for small. |
| [HANDOFF.md](../templates/sprint/HANDOFF.md) | As needed | Outgoing assignee | Status, how to resume or roll back, and open items when switching sessions. | Available | As needed when switching sessions. |
| `SUMMARY.html` (roadmap) | After merge and push (roadmap) | Tier 3 coordinator | Offline summary, usage, changes, status table, open items, lessons, and sources. | (roadmap) | Medium and up. |
| [SPRINT.md](../templates/sprint/SPRINT.md) | Across steps | Coordinator | Four sections in one file. | Available | Small. |
| [TASK.md](../templates/sprint/TASK.md) | Across steps | Assignee or coordinator | Plan and Result. | Available | Tiny. |
| `evidence/gate-1-verdict.md` and `evidence/gate-2-verdict.md` | 2 and 5 | Gate signer | Gate verdict, evidence, authorization, and choices. | Available for delegated gates | Small and up for delegated gates. |

Place `SUMMARY.html` (roadmap) alongside the sprint records. Summarize the features and how to use them, record open items, link to the source files, and use only figures recorded in REPORT.

The root registers allocate **request** (RQ) and **sprint** (SPR) identifiers and organize slices in the program roadmap.

| Register | Contents |
|---|---|
| [REQUESTS.md](../templates/registry/REQUESTS.md) | Requests, status, feature, and related sprint. Conditions and carry-over from REPORT become new requests. |
| [SPRINTS.md](../templates/registry/SPRINTS.md) | Goal, open and close dates, verdict, and sprint directory. |
| [ROADMAP.md](../templates/registry/ROADMAP.md) | Slice order, dependencies, and program progress. |

See the [record templates](../templates/README.md) and [register updates at each gate](../method/process.md#11-ghi-sổ-tại-cổng).

### OpcOS document name mapping (roadmap)

| Name in OpcOS | Proposed common name set (roadmap) |
|---|---|
| PLAN | `PLAN.md` and `SPEC.md` when the specification needs a separate file (roadmap). |
| CHANGESET | `PROGRESS.md` and the file diff (roadmap). |
| VERIFICATION | `REPORT.md`, containing the verification results (roadmap). |
| HANDOFF | `HANDOFF.md` when switching sessions (roadmap). |
| Research and summary | Add `RESEARCH.md` and `SUMMARY.html` (roadmap). |

The OpcOS name mapping (roadmap) preserves historical records. The agile extensions include the gates, identifiers, registers, and Gate Delegate.

<a name="skills"></a>

<a id="skills"></a>

## 12. Skill structure

### Current groups

| Group | Representative skills |
|---|---|
| Process | `agile`, `intake`, `shaping-spec`, `writing-plan`, `running-sprint`, and `closing-sprint`. |
| Technical | `tdd`, `debugging`, `worktrees`, Python, backend, frontend, Rust, and operations. |
| Verification | `verify-before-done`, `code-review`, `plan-review`, `security-review`, and `web-qa`. |
| Communication and efficiency | `response-style`, `explain`, `progress-report`, `id-convention`, and `token-economy`. |
| Meta | `writing-skills` and `eval-harness`. |

See the [current skills index](../skills/README.md).

### One root skill and 12 branches (roadmap)

The 13-skill set (roadmap) is scheduled for consolidation after release 0.21.0.

| Proposed skill (roadmap) | Kind | Work grouped under it | When to use it |
|---|---|---|---|
| `agile` (roadmap) | Root | Switch, modes, steps, routing, identifiers, sizing, guard rules, roles, progress reporting, goal, and Orbit workflow template. | Agile is on or the user types a command. |
| `sprint-plan` (roadmap) | Process | Intake, research, extended reconciliation, SPEC, PLAN, plan review, ADR, and Gate 1. | Steps 1–3. |
| `sprint-run` (roadmap) | Process | Execution, `isolation` (roadmap), verification loop, and session monitoring. | Steps 4–5. |
| `sprint-close` (roadmap) | Process | Preflight, Gate 2, documentation sync, release notes, lessons, and branch handling. | Steps 6–7. |
| `quality` (roadmap) | Technical | Test-first work, debugging, triage, verification, and code review. | When the work calls for it. |
| `communication` (roadmap) | Communication | Response style, explanations, and context efficiency. | When the work calls for it. |
| `backend` (roadmap) | Technical | Python, FastAPI, PostgreSQL, migrations, API design, and error handling. | When the work calls for it. |
| `frontend` (roadmap) | Technical | Frontend, React, end-to-end tests, and web checks. | When the work calls for it. |
| `rust` (roadmap) | Technical | Rust, porting, and Tauri. | When the work calls for it. |
| `security` (roadmap) | Technical | Security review, audits, and hook guardrails. | When the work calls for it. |
| `devops` (roadmap) | Technical | Deployment, Google Cloud operations, incident response, and GitHub. | When the work calls for it. |
| `ai-eval` (roadmap) | Technical | Model evaluation and document lookup by table of contents. | When the work calls for it. |
| `writing-skills` (roadmap) | Meta | Skill authoring, with conventions for the root, branches, and references. | When the work calls for it. |

The skill layout (roadmap) uses flat folders under `skills/`. Each `SKILL.md` is at most 150 lines and explains when to open each file in `references/`. Pressure tests are grouped by branch. Shared rules keep their source under `method/`.

The skill consolidation (roadmap) preserves the commands typed by users in section 4. A migration table and transitional pointers help locate the branch when an older skill name is encountered.

<a name="sources"></a>

## 13. Governing rules and further reading

- [Core rules](../AGENTS.md), [process](../method/process.md), [switch and authorization](../method/agile.md), [sizing](../method/sizing.md), [severity](../method/severity.md), and [evidence](../method/evidence.md).
- [First sprint guide](GUIDE.md), [plugin overview](OVERVIEW.md), and [glossary](GLOSSARY.md).
- [Process diagrams](process/index.html), to be added with the documentation set.
- The source for sections marked (roadmap) is the roadmap analysis approved on 7 December 2026.
