# agent-agile-team

![Agile process for AI agent teams: intake, spec and plan, execute and verify, report, lessons, with two human gates](docs/media/hero.svg)

> **Status: version `0.13.1`, private repository (`.agile.json`: `"visibility": "private"`).** Installable on
> Claude Code, Codex and Antigravity; not published to any plugin marketplace. Vietnamese version: [README.vi.md](README.vi.md). Skill bodies and method documents are written
> in Vietnamese; frontmatter is English.

## Features

An agile method for AI agent teams. One person gives the request in plain words, confirms one consolidated
intake exchange (goal, size, whether to open a sprint) and answers at exactly two gates; a team of agents does
the rest and records it.

- **One process, six steps, two human gates:** intake (one consolidated exchange: restated goal, challenging
  questions, recommended size, sprint or direct action) → spec + plan (**Gate 1:** approve or adjust) →
  execute ↔ verify (loop, three rounds recommended) → report (**Gate 2:** pass / conditional pass / fail) →
  lessons. At a gate the user may ask T1 for a recommendation; T1 approves in the user's place only under an
  explicit grant with a scope and an expiry (off by default).
  A one-or-two-step job with a clear result, or one the user says needs no sprint, is done directly
  with no paperwork. Agents stop to ask only in four named cases; asking anywhere else is a process error.
- **Roles by tier, not by model name:** Analyst, Architect, Implementer, QA, Researcher (T3, finds and reads,
  draws no conclusions), Business Reviewer, Tech Reviewer, Gate Delegate, Advisor (nine roles in three groups: execution, verification, advice); tiers `T1` thinking · `T2` execution · `T3` chores
  and test runs; effort is one 1–5 number shared by every vendor. **Whoever does the work never grades it.**
- **Documents an agent can search cheaply:** four sprint documents (SPEC, PLAN, PROGRESS, REPORT; a very small
  job uses one two-section `SPRINT.md`, a small job one four-section `SPRINT.md`) and three project registries (requests, sprints, living specs) with an
  "open now" block at the top. Every item has a two-letter code (`FR3.2`, `TK4`, `RF2`).
- **42 skills and 17 agents** for process, engineering technique, verification, communication and token
  economy; the agents only read, except `build-fixer`, which may edit files (T2).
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

## Usage: your first sprint

[docs/GUIDE.md](docs/GUIDE.md) walks a newcomer through one sprint. Roles of the three documents: this README is the entry point (intro and install), `docs/GUIDE.md` is one first sprint step by step, `docs/OVERVIEW.md` is the overview and lookup; [`samples/order-desk/`](samples/README.md) shows
a project after four sprints. A full overview of the repository for newcomers (features, how it works, layout,
install) is [docs/OVERVIEW.md](docs/OVERVIEW.md) (Vietnamese), also published as a web page at
<https://github.com/OPC-VN/agent-agile-team>.

## Layout

| Path | Purpose |
|---|---|
| `AGENTS.md` | Core rules loaded at session start (budget: ≤120 lines, ≤10 KB) |
| `method/` | Process, sizing, severity scale, evidence, conventions, review gate; `standards/` holds the code standards |
| `roles/` · `tiers/` | Role cards (executors, verifiers, specialists); tier definitions and the tier-table contract |
| `skills/` · `agents/` | Skills, flat (`skills/<name>/SKILL.md`); agents (read-only, plus `build-fixer`, which may edit — T2) |
| `templates/` | Sprint documents, project registries, project config |
| `scripts/` · `tests/` · `samples/` | `init`, `check`, `index`; tests; a sample project with expected results |
| `hosts/` | Install and loading per harness, and the host plug points |
| `docs/` | Repository overview; migration map from older skill names; standardization record; troubleshooting |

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
