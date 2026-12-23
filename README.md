# agent-agile-team

![Agile process for AI agent teams: intake, spec and plan, execute and verify, report, lessons, with two human gates](docs/media/hero.svg)

> **Status: version `0.20.1`, private repository (`.agile.json`: `"visibility": "private"`).**
> Install: see [Install](#install).
> Installable on Claude Code, Codex and Antigravity. The plugin has yet to be published to a marketplace. Skill bodies and method documents are in Vietnamese with English frontmatter. [Vietnamese README](README.vi.md)

## Features

An agile method for AI agent teams. One person gives the request in plain words, confirms one consolidated
intake exchange (goal, size, whether to open a sprint) and answers at exactly two gates; a team of agents does
the rest and records it.

- **One process, six steps, two human gates:** intake (one consolidated exchange: restated goal, challenging
  questions, recommended size, sprint or direct action) → spec + plan (**Gate 1:** approve or adjust) →
  execute ↔ verify (loop, three rounds recommended) → report (**Gate 2:** pass / conditional pass / fail) →
  lessons. At a gate the user may ask a verifier (Tier 3–4) for a recommendation. The Gate Delegate (Tier 4) approves on the user's behalf under an
  explicit grant with a scope and an expiry.
  A one-or-two-step job with a clear result, or one the user says needs no sprint, is done directly
  with no paperwork. Agents stop to ask only in four named cases; asking anywhere else is a process error.
- **Tier by role:** Researcher at Tier 1 gathers sources. Implementer and QA are Tier 2. Analyst, Architect and Tech Reviewer are Tier 3.
  Business Reviewer, Gate Delegate and Advisor are Tier 4. Tier 5 is reserved for people.
  Effort is one 1–5 number shared by every vendor. **Verification is independent of execution.**
- **Documents an agent can search cheaply:** four sprint documents (SPEC, PLAN, PROGRESS, REPORT; a very small
  job uses one two-section `TASK.md`, a small job one four-section `SPRINT.md`) and three project registries (requests, sprints, living specs) with an
  "open now" block at the top. Every item has a two-letter code (`FR3.2`, `TK4`, `RF2`).
- **42 skills and 17 agents** for process, engineering technique, verification, communication and token
  economy. Of these, 14 support a role and 3 act as named sprint roles. `build-fixer` (Tier 2) can edit files to fix a build.
- **Three standard-library Python tools:** `init` builds the skeleton without overwriting anything,
  `check` enforces the document rules, `index` regenerates the "open now" blocks.
- **A status card at the top of PROGRESS:** five sections — goal and gates passed, decisions in force,
  decision change log, new issues (with a sub-line for conflicts awaiting a decision), next step. `check`
  flags it as must-fix when it is missing, longer than 3,396 characters, or out of step with the decisions
  in PLAN. No rule tells the agent to read the card after a context compaction any more: the 0.19.1 setup
  (card plus a core rule to read it first after compaction, no hook) raised post-compaction tokens by
  +16.1 % against 0.18.2 (Claude Code, built scenario, 10 sessions per group) and agents hardly followed
  that rule, so 0.19.2 removed it. A trial hook that loaded the card after
  compaction (Claude Code, built scenario, 5 sessions per group) cost +3.4 % tokens against the old
  version and its summaries dropped 24 of 90 checklist items against 44; it was removed. Without the
  hook loading it: +9.1 % tokens, 38 of 90 items dropped. Summaries that kept every item: 0 of 10 with the
  hook, 1 of 10 without it, 0 of 10 in the old version.

The core is neutral: it knows nothing about any machine, person or project. A host environment plugs in
through five declared points — session-start loading, `AGENT_AGILE_TIERS`, `AGENT_AGILE_DENYLIST`, lesson
storage, and a cross-vendor bridge ([`hosts/README.md`](hosts/README.md)).

Role in the multi-repo ACD system (upstream, downstream, bundles, handoff files): [ECOSYSTEM.md](ECOSYSTEM.md).

## Documentation standard — read this before opening a sprint

See the full glossary and the rules behind each row. [docs/GLOSSARY.md](docs/GLOSSARY.md) (Vietnamese)

### How big is the job, and which documents does it need

| Size | Signs | Documents | What the next agent reads first |
|---|---|---|---|
| Direct action | one or two steps with a clear result, or an explicit request to skip the sprint | reply with the command and its result | the reply |
| Very small (`tiny`) | a wording change or one change with a clear result, unchanged behaviour and permissions | `TASK.md` with plan and result | `TASK.md` |
| Small (`small`) | one existing flow, one functional requirement, at most four top-level tasks | `SPRINT.md` with all four parts | the three continuation lines in `SPRINT.md` |
| Medium (`medium`) | new behaviour or flow, more than one requirement, or beyond the small-size limits | `SPEC.md` · `PLAN.md` · `PROGRESS.md` · `REPORT.md` | the continuation block in `PROGRESS.md` |
| Large (`large`) | many parts, a changed contract, interface or schema, or high risk | the four files, a contract-change section, an architecture decision record (ADR) and a rollback plan | as for medium |
| Program | two or more sprints for one goal | `ROADMAP.md`. Each child sprint is a **slice** with its own size | the entry-point section of `ROADMAP.md` |

When unsure between two sizes, pick the heavier one. Six signals determine the add-ons. At the lightest sizes, use one sentence per signal. A handoff across sessions uses `HANDOFF.md` at the root of the sprint folder. See the glossary for file names. [Document add-ons](method/doc-addons.md) · [Evidence](method/evidence.md)
Use the standard uppercase names for new record files. Older records keep their names. [Migration](docs/MIGRATION.md)

### Concepts

| Name | Meaning |
|---|---|
| Sprint | one goal, one record folder, two gates scaled to the size |
| Gate 1 · Gate 2 | approve the plan before work · accept the result before merging |
| Signal · add-on | an observable condition, such as an executor in another session · the section or file it calls for |
| Risk (`risk_tags`) | a sensitive area, such as secret handling, permissions or rule files. A risk tag raises the job to large |
| Continuation · inheritance | where to start, current state and next task · what carries over from the previous sprint |
| Source of truth | SPEC governs scope, PLAN governs execution and PROGRESS records current status. REPORT records closure and Git records pushed or merged changes |
| Execution environment · after Gate 2 | writable folders and scope limits · actual write steps and their rollback point, when applicable |
| Tier | five levels assigned by role, from `Tier 1` to `Tier 5`. Tier 5 is reserved for people |
| Role · subagent | nine roles in execution, verification and advice · `agents/` contains 14 tools that serve roles and 3 agents that take named roles |

### Identifier codes

The tables of record codes cover **user stories, requirements, success criteria, decisions and related entries**. The same convention governs product references.

| Belongs to | Codes | Example |
|---|---|---|
| SPEC | `US` user story · `FR` functional requirement · `SC` success criterion · `CQ` clarification question | `FR3.2` |
| PLAN | `TK` task · `RK` risk · `DN` decision for the user | `TK4` |
| PROGRESS | `BR` blocker | `BR1` |
| REPORT | `VR` verification result · `RF` review finding · `LN` lesson · `CO` carry-over | `RF2` |
| Registries (hyphenated, never reused) | `RQ-` request · `SPR-` sprint · `FS-` living spec | `RQ-014` |
| Product (a project tied to one product, always hyphenated) | `MOD-` · `FE-` · `UC-` · `SCR-` · `FR-` | `FE-01` |

Use a short name with the code, as in `TK4 (the screen)`. Use the approved prefixes. A product reference such as `FR-47` links to a SPEC requirement such as `FR3` by explicit reference. [Identifier convention](skills/id-convention/SKILL.md)

### Word scales

| Scale | Values (Vietnamese labels in records) |
|---|---|
| Verdict (gates, reviews) | pass (Đạt) · conditional pass (Đạt có điều kiện: no blocker left; what stays open is accepted in writing by the user or deferred as a `CO` with an owner and a date, or self-checked at the very small size; merge and release are not allowed yet) · fail (Không đạt) |
| Result of one check | pass · fail · not run (Chưa chạy) · not applicable (Không áp dụng, with a reason). A passing result requires a run |
| Finding severity | blocker (Chặn) · must fix (Phải sửa) · should fix (Nên sửa) · note (Ghi chú) |
| Priority | must have (Bắt buộc) · should have (Nên có) · nice to have (Có thì tốt) · not this round (Không làm đợt này) |
| Registry status | new (mới) · in progress (đang làm) · done (xong) · dropped (bỏ) |

### The process in short

| Step | Who | Output |
|---|---|---|
| 1. Intake | Analyst | one exchange about goal, size and whether to open a sprint, plus an `RQ-` row for any sprint opened |
| 2. SPEC, then PLAN → **Gate 1** | Analyst and Architect, with plan review by Tech Reviewer or Advisor from medium size; the user or an authorized agent signs | `SPEC.md`, `PLAN.md` |
| 3. Execution | Implementer | commits per `TK` and updates to `PROGRESS.md` |
| 4. Verification | QA and reviewers independent of the implementer | `VR`, `RF` |
| 5. REPORT → **Gate 2** | Analyst writes the report and the user or an authorized agent signs | `REPORT.md` |
| 6. Lessons | Analyst | `LN` and `RQ-` rows for carry-overs |

The seven-step workflow (roadmap) adds a research step with one `RESEARCH.md` (roadmap) in the sprint plan directory.
Autopilot (roadmap) and the 13-skill structure (roadmap) are planned changes.
See the [process reference](docs/PROCESS.md) and [process diagrams](docs/process/index.html).

Agile is off by default. The user controls it with `/agent-agile-team:agile` on Claude Code.

**By platform.** Claude Code enables agile through the command above. On Codex and Antigravity, enabling agile requires the script path. An agent there receives work in the give part of `HANDOFF.md` and writes its result in the return part.
For a direct assignment on Codex or Antigravity without `HANDOFF.md`, do it directly or use `TASK.md` as with agile off. The script path for enabling agile on those hosts is documented as untested. [Agile, section 9](method/agile.md#9-ba-host)
See how each platform loads the core rules. [hosts/](hosts/README.md)

## Install

Paste the prompt at the end of [docs/INSTALL.md](docs/INSTALL.md) into your agent; it follows that file and asks
before touching anything. Manual steps per harness: [`hosts/`](hosts/README.md). Claude Code in short:

```bash
git clone https://github.com/OPC-VN/agent-agile-team ~/agent-agile-team            # macOS, bash
claude plugin marketplace add ~/agent-agile-team
claude plugin install agent-agile-team@agent-agile-team
```

```powershell
git clone https://github.com/OPC-VN/agent-agile-team "$HOME\agent-agile-team"      # Windows PowerShell
claude plugin marketplace add "$HOME\agent-agile-team"
claude plugin install agent-agile-team@agent-agile-team
```

then add `@~/agent-agile-team/AGENTS.md` to `~/.claude/CLAUDE.md` so the core rules load in every session.
Check: `python scripts/check.py --self` ends with `Đạt` (pass). Common problems:
[docs/troubleshooting.md](docs/troubleshooting.md).

## Data station

Sprint documents and registers stay in the adopting project. Other engineering deliverables (documentation, infrastructure, support, security, incident and report files) go to the `09_ENGINEERING` station declared in `workspace.station.json`; `--client <name>` files them under `_PROJECTS/<name>/`.

- **Inside OpcOS** (`OPCOS_ROOT` or `OPCOS_WORKSPACES` is set): from the plugin root run `python scripts/station_resolve.py slot docs`.
- **Standalone:** run `python scripts/station_resolve.py init --station "<absolute path>"`, then `slot <name>` with the same `--station`, or set `WS_AGENT_AGILE_TEAM`. A cached install with no station set reports `WS_STATION_UNSET`.

## Usage: your first sprint

[docs/GUIDE.md](docs/GUIDE.md) walks a newcomer through one sprint. Roles of the three documents: this README is the entry point (intro and install), `docs/GUIDE.md` is one first sprint step by step, `docs/OVERVIEW.md` is the overview and lookup; [`samples/order-desk/`](samples/README.md) shows
a project after four sprints. A full overview of the repository for newcomers (features, how it works, layout,
install) is [docs/OVERVIEW.md](docs/OVERVIEW.md) (Vietnamese: [docs/OVERVIEW.vi.md](docs/OVERVIEW.vi.md)), also published as a web page at
<https://github.com/OPC-VN/agent-agile-team>.

## Layout

| Path | Purpose |
|---|---|
| `AGENTS.md` | Core rules loaded at session start (budget: ≤120 lines, ≤10 KB) |
| `method/` | Process, sizing, severity scale, evidence, conventions, review gate; `standards/` holds the code standards |
| `roles/` · `tiers/` | Role cards (executors, verifiers, specialists); tier definitions and the tier-table contract |
| `skills/` · `agents/` | Skills, flat (`skills/<name>/SKILL.md`), and read-only agents. `build-fixer` (Tier 2) may edit files to fix a build |
| `templates/` | Sprint documents, project registries, project config |
| `scripts/` · `tests/` · `samples/` | `init`, `check`, `index`; tests; a sample project with expected results |
| `hosts/` | Install and loading per harness, and the host plug points |
| `docs/` | Repository overview, [glossary](docs/GLOSSARY.md), migration map, standardization record and troubleshooting |

## Skills and commands

The plugin ships 42 skills that an agent loads when the job matches: process skills (intake, writing a spec, planning, running a sprint, verifying before saying "done", closing a sprint), engineering skills (Python, Rust, React, PostgreSQL, deployment, error handling and more) and communication skills. Two slash commands are included in `commands/`: `agile-goal` and `progress-report`. Day to day you simply describe the job in plain words and the agent picks the right skill.

## Demo and samples

A complete worked example lives in [`samples/order-desk/`](samples/README.md): a small project after four sprints, with every sprint document, the three registries and the expected check results, so you can see what the records look like before you start your own. [docs/GUIDE.md](docs/GUIDE.md) walks through one sprint step by step.

## Part of OpcOS

agent-agile-team is a standalone plugin: you can install it on its own in Claude Code, Codex or Antigravity with the commands above and it needs nothing else. It is also one of the plugins of the OpcOS ecosystem, where it provides the development process; the role of this repository in that system is described in [ECOSYSTEM.md](ECOSYSTEM.md).

## Acknowledgments

Source credits, copyright notices and licences: [NOTICE](NOTICE).

## License

This repository is released under the MIT license; see [LICENSE](LICENSE) for the full text. You may use, copy, modify and redistribute it, including commercially, as long as you keep the copyright notice. Third-party content keeps its own license, listed in [NOTICE](NOTICE).

## Author

**Nguyễn Quang Đức** (Tobi) — founder and CEO of KPIM and co-founder of COMPA Class; Data/AI practitioner and instructor in Vietnam.

Website: https://opc-os.one/ · GitHub: [OPC-VN](https://github.com/OPC-VN) · Contact: ducnguyen.ams@gmail.com

Repository: <https://github.com/OPC-VN/agent-agile-team>.
