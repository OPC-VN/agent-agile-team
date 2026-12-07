---
title: Overview — what agent-agile-team is, how it works, how to install
type: guide
status: active
updated: 2026-10-05
---

# agent-agile-team — overview

> **Conclusion:** agent-agile-team is a **software-delivery method for teams of AI agents**: you hand over work in
> plain words, confirm **one exchange message** at intake (goal, work size, whether to open a sprint), then answer exactly
> **twice** (approve the plan, accept the result). The agent team does the rest, keeps the records,
> and has **another agent** check the work. The repo holds the core rules, 42 skills, 17 agents, a set of document templates and three checking tools; it
> installs on Claude Code, Codex and Antigravity. Current version `0.4.0`, public repo (MIT).

This file is the source for the introduction page <https://github.com/OPC-VN/agent-agile-team>. Figures and file names match the repo
at version `0.4.0`; when the repo changes, update this file in the same pass. After installing, read [`GUIDE.md`](GUIDE.md) next. Roles of the three documents: `README.md` at the root is the entry point (introduction and install), `docs/GUIDE.md` walks through a first sprint step by step, and this file is the big picture and reference.

## 1. Positioning and benefits

**In one sentence:** agent-agile-team turns "ask the AI to write code" into a process with a plan, independent verification
and records — you only decide at two points; the agents run and document the rest.

Benefits for non-specialists:

- **Speak plainly, no jargon needed.** You describe what you want done; the agent writes "what to do" (SPEC) and
  "how to do it" (PLAN) itself, then presents a short summary for you to approve.
- **One exchange message at intake, then asked exactly twice.** On receiving work, the agent sends **one combined message**: it restates
  the goal as it understands it, asks challenging questions, and recommends a work size and whether a sprint is needed — you answer once.
  After that: Gate 1 (`Cổng 1`): approve or adjust the plan. Gate 2 (`Cổng 2`): Pass / Conditional pass / Fail (`Đạt` / `Đạt có điều kiện` / `Không đạt`).
  An agent asking one-off questions mid-run is a process error — you are entitled to call it out.
- **The maker does not grade its own work.** The agent that writes the code may not conclude "done" for itself; another agent checks and
  records evidence (commands run, real results).
- **Every piece of work leaves a trail.** Each request, sprint and decision has an ID and lives in a document you can look up —
  a month later you can still open it and see why it was done that way.
- **Small work takes the light path.** Changing one line of text does not need four documents; the work size sets how thick the records are, not ritual.
  Work of 1–2 steps with a clear result, or where you say "no sprint needed", the agent **does directly** — no records,
  still checked, and the result is reported.

Figures for the current release (after `0.4.0`): **6** steps · **2** human gates · **7** roles · **3** tiers · **39** skills · **16** agents ·
**3** Python tools · **3** supported harnesses.

## 2. Features

### 2.1 Six steps, two human gates

One sprint = one goal, going through exactly six steps; you confirm one exchange message at intake, then decide only at two gates.

- Intake (one combined exchange message: goal, challenging questions, work size, whether to open a sprint) → SPEC + PLAN
  (**Gate 1**) → Execute ↔ Verify (a loop, 3 rounds recommended) → REPORT (**Gate 2**) → Lessons.
- Apart from the intake message and the two gates, the agent stops to ask only on **four conditions**: an action that cannot be undone; touching security or
  secrets; effects outside the assigned scope (push, deploy, sending messages); a plan broken by a wrong assumption.
- Where the plan is silent, the agent decides itself and writes one line `Phán quyết: <what> — <why> — <cost if wrong>` (`Phán quyết` = "Judgment")
  into the log, without asking.
- No code before Gate 1; no push and no merge to the main branch before Gate 2 and before you nod.
- You can ask a verifier (Tier 3–4) for a **recommendation** on a gate decision. An authorized verifier can **approve on your behalf** under a grant with a scope and expiry.
  `check` verifies the delegation record. [Gate delegation](../method/process.md#duyệt-thay-mặc-định)

**Target workflow (roadmap).** The seven-step workflow (roadmap) starts with a separate enable-and-configure step before intake.
It adds research ahead of the specification and plan, with one `RESEARCH.md` (roadmap) in the sprint plan directory.
Autopilot (roadmap) would add two levels of gate delegation. The [process reference](PROCESS.md) describes both workflows.

### 2.2 Work sizes — simple work takes the light path

The "do directly" tier and four work sizes set how thick the documents are and how deep verification goes; risk can only **raise** the size, never lower it.
The agent recommends the size in the intake message; you confirm.

| Size | Signs | Records | Verification |
|---|---|---|---|
| Do directly | 1–2 steps, clear result; or you say "no sprint needed". Does not apply when touching risk zones, rule files, secrets, irreversible work — unless you say plainly no sprint is needed | no records, no sprint | the agent checks itself (command + freshly run result) and reports in its reply |
| Tiny | a text change or one spot, unchanged behavior and permissions, a clear result | one `TASK.md` with two parts (Plan · Result) | self-check marked "not independent", or a quick check by another agent |
| Small | a local change to an existing flow, one functional requirement, no contract change | one `SPRINT.md` with four parts | one reviewer other than the maker |
| Medium | a new feature or flow, or several functional requirements | four files SPEC · PLAN · PROGRESS · REPORT | Business Reviewer and Tech Reviewer |
| Large | many parts, contract / schema change, or high risk | four files + contract-change section + ADR + rollback plan | two reviewers + topic cards |

- Touching secrets, authentication, outside input, a public API, infrastructure, data migration or rule files → label
  `risk_tags`, minimum size **large**, even if the diff is one line.
- **Torn between two sizes → pick the heavier one**: if you suspect a behavior or contract change, it is not tiny
  ([`method/sizing.md`](../method/sizing.md) section 1).
- `init --tiny` and `init --size small` build exactly that record shape; `check` reports when the records do not match the size.

### 2.3 Roles and tiers — assign work by capability, not by model name

Nine agent roles in three groups; each role has a tier; the repo contains no real model names.

- **Execution:** Analyst (coordinator, Tier 3) · Architect (Tier 3) · Implementer (Tier 2) · QA (Tier 2) · Researcher (Tier 1, gathers sources). **Verification:** Business
  Reviewer (Tier 4) · Tech Reviewer (Tier 3) · Gate Delegate (Tier 4, signs gates when authorized). High-risk work brings in one or more of the four topic cards for security, data, backend and frontend. **Advisory:** Advisor (Tier 4, critiques the plan and recommends changes).
- Tier 5 is reserved for people. The tier → model table lives **outside the repo**. `AGENT_AGILE_TIERS` points to it using current schema `3`. The role × vendor matrix format is in `tiers/ROLE-MATRIX.example.md`.
  Without a table, the agent uses the assignment you give in chat. [Tier configuration and older schemas](../tiers/README.md#2-hợp-đồng-điểm-cắm-agent_agile_tiers)
- Effort is one number from **1–5** shared by every vendor: a floor per role, raised by difficulty, your assignment wins
  ([`method/effort-scale.md`](../method/effort-scale.md)).
- Model quota exhausted: stop that tier, record the blocker, tell you — **no automatic downgrade of the tier**.
- Each time work is handed to a child agent, the records note the actual role · tier · model · effort.

### 2.4 The 42 skills and 17 agents

Skills are standing capabilities: the agent scans the catalog before every action and calls the skill that fits the situation on its own.

- **42 skills**, five groups: Process (8: `intake`, `shaping-spec`, `writing-plan`, `running-sprint`,
  `closing-sprint`, `bug-triage`, `agile`, `rust-porting`) · Technique (20: `tdd`, `debugging`, `gcp-devops`, `gcp-incident-response` and 16 reference skills such as `python`, `rust`, `tauri-desktop`,
  `fastapi`, `postgres`, `react`, `deployment`…) · Verification (7: `verify-before-done`, `code-review`,
  `plan-review`, `security-review`, `security-audit`, `web-qa`, `hooks-guardrails`) · Communication and optimization (5: `response-style`, `explain`,
  `id-convention`, `token-economy`, `progress-report`) · Meta (2: `writing-skills`, `eval-harness`).
- **Discipline** skills (26) have an iron rule and are pressure-tested; **reference** skills (16) are technical lookup tables and are
  retrieval-tested. 42 of 42 skills have a test file that has been run; `agile` 9/10 runs GREEN (n = 2, no RED run yet, AG-5 1/2).
- **17 specialist agents:** 16 **read-only** agents (reviewers by language, security, database, swallowed-error hunter, comment
  checker, test checker, code-map tracer…) and `build-fixer` — the only agent allowed to edit files, and only at the exact spot a
  build error demands.
- Call order: process skills first, technique skills after. "Do X" → shape the spec first; "fix a bug" → debug first.

### 2.5 Independent verification

A Pass verdict comes only from **freshly run** evidence recorded by an agent **other than** the maker.

- Reviewers receive purpose-written context, not pasted session history; they may return 0 findings but must record what they did not
  assess.
- One shared scale for every finding: **Block / Must fix / Should fix / Note** (`Chặn / Phải sửa / Nên sửa / Ghi chú`); one verdict scale: **Pass /
  Conditional pass / Fail**. Old scales from every source map into a single table. When a reviewer is torn between two
  levels → pick the **heavier** one and say why ([`method/severity.md`](../method/severity.md)).
- Work touching rule files, secrets or authentication → `dual-review`: two independent reviewers on the same rubric, both must Pass for a Pass.
- From medium size: a four-phase review gate — parallel review by aspect, merge by evidence, adversarial check of each
  Block / Must fix finding, and **fail closed** (an aspect that did not run is not recorded as Pass).
- "Not run", "should work", "tested" without a command — are never a Pass.

### 2.6 The checking tools: `init` · `check` · `index`

Three Python tools using only the standard library (3.9+), running on Windows and macOS, no packages to install.

- `init` builds `.agile.json`, the three master registers and the sprint skeleton from templates; dry run by default, it **never overwrites**.
- `check` verifies document standards with 41 rules: sections complete, IDs in the right format, every criterion has a check result, nobody
  grades themselves, and a decided gate carries a verbatim sentence. Exit 0 = Pass, 1 = Fail, 2 = input error.
- `check --self` checks the method repo itself: clean core, `AGENTS.md` budget (≤120 lines, ≤10 KB), and the
  **anti-leak** rule — no machine path, personal name or private project name gets into the core.
- `index` regenerates the "Open" block (`Đang mở`) at the top of the three master registers so agents can look up running work quickly.

### 2.7 The central register

A project can enable a Markdown register outside the repo to view the status of many projects in one place.

- Enable it with the key `ledger.project` in `.agile.json`; the machine supplies the register store path template via the variable `AGENT_AGILE_LEDGER`.
- Entries are written at five moments: sprint opened, Gate 1 passed, back to execution, Gate 2, sprint closed — always with evidence.
- `check` catches a register that disagrees with the records (a missing line, a stale status, an unreadable register file). A project that does not declare the key
  is not subject to this.

### 2.8 Code standards in `method/standards/`

A standard is a short rule; skills hold the code patterns and the reasons.

- 7 common standards (`common/`: style, testing, security, git, code review, development process, handing work to agents)
  and 4 per-language standards (`python`, `typescript`, `react`, `web`).
- The Implementer reads the standard of the language being written; the Tech Reviewer reads it when reviewing. Standards are **not** loaded into the core rules.
- Default coverage threshold is 80 % for new and changed code; changing the threshold requires a recorded reason.

### 2.9 Versioning rules

Version number `MAJOR.MINOR.PATCH`; each release raises exactly one part, decided by the heaviest change.

- Below `1.0.0`, a breaking change raises only MINOR; an unreleased build carries the suffix `-dev`.
- The agent **proposes** the bump with a reason at Gate 2; you decide. The agent does not raise the version on its own and does not overwrite CHANGELOG.
- The three plugin manifests and the top entry of `CHANGELOG.md` must carry the same number — a test enforces this.

### 2.10 Origin and license

The repo is distilled from open-source skill sets. Sources, copyright and licenses are in `NOTICE`; per-skill source records live outside the repo.

- Parts once taken from a private source have been **rewritten clean-room**: the old version was removed from the tree, the new writer received
  only a list of ideas; no file is currently waiting to be rewritten.
- The repo license is **MIT**. Third-party content keeps its original
  license (`NOTICE`).

## 3. How it works — an example

You tell the agent in the project folder: *"Use agent-agile-team: add order lookup by order code to this
project."* The six steps run as follows.

| Step | Who does it | What it produces | What you do |
|---|---|---|---|
| 1. Intake | Analyst | **one exchange message**: restates the goal, a few challenging questions (lookup by which code, who uses it, what counts as done), recommends **medium** size (new behavior) and opening a sprint; after you confirm: one request line `RQ-001` in the REQUESTS register with your answers; assumptions labeled ASSUMPTION; points still unclear gathered as questions for Gate 1 | answer the exchange message once (confirm the goal, size, and whether to open a sprint) |
| 2. SPEC then PLAN | Analyst writes the SPEC; Architect writes the PLAN; Tech Reviewer checks the PLAN | a sprint folder `docs/plans/<date>-order-lookup/` with SPEC (what the user needs, WHEN… THEN… scenarios, success criteria) and PLAN (each task: who does it, how it is checked, how to undo it) | **Gate 1:** read a summary of a few lines, answer "approve" or "adjust: …" |
| 3. Execute | Implementer (code, tests), QA (runs tests) | code on a separate branch; PROGRESS records each task with evidence and the `Phán quyết:` (judgment) lines | nothing |
| 4. Verify | Business Reviewer, Tech Reviewer — agents **other than** the maker | findings with a level and evidence; any Block / Must fix sends it back to step 3 (one round) | nothing; if defects remain after 3 rounds, choose to continue or stop |
| 5. REPORT | Analyst | REPORT: one-sentence conclusion, summary for non-specialists, check results, how to use, how to undo, work left over; after you conclude: the feature's living spec is updated, the sprint is closed in the SPRINTS register | **Gate 2:** Pass / Conditional pass / Fail; then choose merge the branch, push + PR, or leave as is |
| 6. Lessons | Analyst | reusable lessons recorded in the REPORT and in the place the environment designates; leftover debt becomes new `RQ-` lines | decide whether to promote a lesson to a rule or skill |

The records for exactly this example — four sprints (one medium with all four documents, one small, two tiny), three master registers and
one living spec — are in [`samples/order-desk/`](../samples/README.md).

## 4. Directory structure

The core rules live in one place, details are split by directory; each directory has its own `README.md`.

```text
agent-agile-team/
├── AGENTS.md            core rules — agents read it every session (≤120 lines, ≤10 KB)
├── GEMINI.md            pointer to AGENTS.md for Antigravity
├── README.md · README.vi.md   short introduction (English · Vietnamese)
├── method/              rules of the game: process, sizing, severity, evidence, review-gate, conventions
│   └── standards/       code standards, common and per language
├── roles/               role cards: executor/ (5) · verifier/ (2 + dual-review + 4 topic cards)
├── tiers/               three tiers, the tier → model table contract and a sample matrix (tiers.example.json)
├── skills/              42 skills, one folder per skill skills/<name>/SKILL.md
├── agents/              17 specialist agents, one file per agent
├── templates/           record templates: sprint/ (6) · registry/ (5) · project/agile.json
├── scripts/             init.py · check.py · index.py (+ _common.py)
├── tests/               pytest test suite and fixtures
├── samples/order-desk/  a sample project used for real, with fixed expected results
├── hosts/               install and load per harness: claude · codex · antigravity · claude-desktop
├── docs/                OVERVIEW · GUIDE · INSTALL · MIGRATION · standardization · troubleshooting
├── NOTICE · LICENSE     copyright, license
├── CHANGELOG.md         newest entry first, same version as the manifests
└── .claude-plugin/ · .codex-plugin/   plugin manifests for Claude Code and Codex
```

What each means in use:

| Directory / file | When you or an agent touch it |
|---|---|
| `AGENTS.md` | loaded at the start of **every** session; a condensed form of `method/` — where they differ, `method/` wins |
| `method/process.md` · `sizing.md` · `severity.md` · `evidence.md` | when unsure whether you may ask the user, choosing the work size, assigning a finding level, recording check results |
| `method/review-gate.md` · `roles/verifier/dual-review.md` | when reviewing a medium-or-larger diff, or work touching rules / secrets / authentication |
| `roles/executor/*.md` · `roles/verifier/*.md` | when assigning a role to an agent: purpose, inputs, outputs, what it may do, what it may not do, when to stop |
| `skills/<name>/SKILL.md` | agents call these on their own by situation; `tests/pressure.md` or `tests/retrieval.md` is the evidence the skill was tested |
| `agents/<name>.md` | pulled in by the Tech Reviewer through triggers; on Codex / Antigravity they are read as role cards in the brief |
| `templates/sprint/` · `templates/registry/` | `init` copies them into your project; `templates/README.md` is the contract for keys, headings and statuses that `check` relies on |
| `templates/project/agile.json` → `.agile.json` | record paths, coverage threshold, central register for each project |
| `scripts/` | agents run these before every gate; you only read the last line |
| `samples/order-desk/` | see what real records look like before opening your first sprint |
| `hosts/<harness>/README.md` | install, verify, update, remove on your harness |
| `docs/troubleshooting.md` | symptom → cause → fix for install, update and first use |
| `docs/MIGRATION.md` | when you meet an old skill name in historical records; upgrading a project from `0.1`/`0.2` to `0.3.0` |

Quick lookup:

| I want to … | Open … |
|---|---|
| understand this set in 5 minutes | `docs/OVERVIEW.md` (this file), then `README.vi.md` |
| install on my machine | `docs/INSTALL.md` (paste the prompt to an agent) or `hosts/<harness>/README.md` (type it yourself) |
| run my first sprint | `docs/GUIDE.md` |
| know what an agent may do and when it stops | `AGENTS.md`, then `method/process.md` |
| know what size this work is and whether it needs an ADR | `method/sizing.md`, `method/conventions.md` |
| see a sample sprint record | `samples/order-desk/docs/plans/` |
| know what each ID (`FR`, `TK`, `VR`…) means | `skills/id-convention/SKILL.md` |
| know what `check` reports and why | `scripts/README.md`, section `Luật của check` ("Rules of `check`") |
| edit or add a skill | `skills/writing-skills/SKILL.md`, `skills/README.md` |
| know the copyright and license of third-party content | `NOTICE`, `LICENSE` |
| meet an old skill name in historical records; upgrade from an old version | `docs/MIGRATION.md` |
| installed but the agent does not know the rules; updated but the skills are still old | `docs/troubleshooting.md` |

## 5. The records of one sprint

Each sprint is one folder. Medium and large use four documents, small uses `SPRINT.md`, and tiny uses `TASK.md`.

| Document | Answers the question | Who writes it | IDs that live here |
|---|---|---|---|
| SPEC | **what** to do, for whom, what counts as done | Analyst | `US` `FR` `SC` `CQ` |
| PLAN | **how** to do it, who does it, how it is checked | Architect | `TK` `RK` `DN` |
| PROGRESS | **where** things stand, what is stuck, what was decided; the top of the file is the **status card** (five sections; `Mâu thuẫn chờ quyết`, "Conflicts awaiting decision", is a sub-line of the new-issues section; ≤ 3,396 characters), a living summary of the sprint | execution roles, updated after each task; the log is append-only, never edited; the card is updated as soon as a new decision is made or something changes | `BR` |
| REPORT | the **result**: what was verified, what was found, how to use it, how to undo it | Analyst | `VR` `RF` `LN` `CO` |
| `SPRINT.md` | all four parts for small work | as above | IDs from all four parts |
| `TASK.md` | plan and result for tiny work | plan, then implementation and verification | `SC`, `TK`, `VR` |

Three **master registers** outlive any sprint, and each has an "Open" block (`Đang mở`) at the top generated by `index`: REQUESTS (every request,
`RQ-`), SPRINTS (every sprint, `SPR-`), SPECS + the living spec of each feature (`FS-`). Debt left over from a sprint becomes
a new `RQ-` line — nobody has to open an old REPORT to find the debt.

IDs have a **two-letter** prefix taken from the English name, always accompanied by a short name in chat ("`FR3` (lookup by
order code)"). The table below lists the main **IDs**:

| ID | Name | Meaning | In document |
|---|---|---|---|
| `RQ-` | request | one request from you, in time order (`RQ-001`) | REQUESTS register |
| `SPR-` | sprint | one sprint = one goal (`SPR-01`) | SPRINTS register |
| `FS-` | feature spec | the living spec of a running feature (`FS-001`) | SPECS register |
| `US` | user story | who needs what, and why | SPEC |
| `FR` | functional requirement | behavior that must exist; `FR1.2` is one WHEN… THEN… scenario | SPEC |
| `SC` | success criterion | what counts as done, measurable | SPEC |
| `CQ` | clarifying question | something unclear, asked once at Gate 1 | SPEC |
| `TK` | task | one job: role, tier, how to check, how to undo; `TK2.3` is a sub-task | PLAN |
| `RK` | risk | a risk and how to reduce it | PLAN |
| `DN` | decision | a decision that needs you | PLAN |
| `BR` | blocker | a blocker that makes the agent stop and ask | PROGRESS |
| `VR` | verification result | the result of one check: Pass · Fail · Not run · Not applicable | REPORT |
| `RF` | review finding | a reviewer finding, carrying level Block / Must fix / Should fix / Note | REPORT |
| `LN` | lesson | a reusable lesson | REPORT |
| `CO` | carry-over | work left over, with an owner and a milestone | REPORT |

The frontmatter of each document (the key–value block at the top of the file, in English) records size, risk, role and agent labels, and gate
status with your **verbatim approval sentence** (or the sentence `duyệt thay:`, "approved on your behalf:", when you have granted authority) — `check` reads these to catch records that drift.

## 6. Install and use

You need **Git** and **Python 3.9+**; the three scripts need no packages (only `pytest` if you want to run the repo's test suite).

**Public repo (MIT).** It can be cloned from `https://github.com/OPC-VN/agent-agile-team` without special access.

### 6.1 Fastest way: let the agent install

Paste the prompt at the end of [`INSTALL.md`](INSTALL.md) into Claude Code, Codex or Antigravity. The agent reads that file, works through it
step by step, and **asks first** before each software install, edit to a harness rule file, or environment variable setting. When done, the agent copies
the last line of `check.py --self` verbatim for you.

### 6.2 Doing it yourself — common steps

```bash
git clone https://github.com/OPC-VN/agent-agile-team ~/agent-agile-team        # macOS, bash
```

```powershell
git clone https://github.com/OPC-VN/agent-agile-team "$HOME\agent-agile-team"  # Windows PowerShell
```

Windows PowerShell 5.1 does not expand `~` for `git`, `python`, `claude` — use `"$HOME\agent-agile-team"`. On macOS
every `python` command below is `python3`.

### 6.3 Per harness

| Harness | Skills and agents | Core rules for every project | Details |
|---|---|---|---|
| **Claude Code** (terminal, IDE, the Code tab of the Claude app) | `claude plugin marketplace add ~/agent-agile-team` then `claude plugin install agent-agile-team@agent-agile-team`; skills appear with the prefix `agent-agile-team:` | add one line `@~/agent-agile-team/AGENTS.md` to `~/.claude/CLAUDE.md` | [`hosts/claude/`](../hosts/claude/README.md) |
| **Codex** (CLI or desktop) | install the plugin from `.codex-plugin/plugin.json` per `codex plugin --help`, or open the repo folder directly | merge `AGENTS.md` into `~/.codex/AGENTS.md` with a generator script of the environment, not by hand-copying | [`hosts/codex/`](../hosts/codex/README.md) |
| **Antigravity** | one folder link per skill from `~/.gemini/antigravity/skills/<name>` back to `skills/<name>/` of the clone | merge into `~/.gemini/GEMINI.md` as with Codex | [`hosts/antigravity/`](../hosts/antigravity/README.md) |
| Claude Desktop, chat tab | **not yet supported** — use the Code tab | — | [`hosts/claude-desktop/`](../hosts/claude-desktop/README.md) |

On Codex and Antigravity, the 17 agents in `agents/` are Markdown role cards: the child agent's brief says "read
`agents/<name>.md` and follow it".

### 6.4 Plug-in points (optional)

The repo runs with none of these set. To pin them, set the variables at account level, pointing to files **outside the repo**, then open a new session:

| Variable | Points to | If missing |
|---|---|---|
| `AGENT_AGILE_TIERS` | a JSON file with the tier → model table (current schema `3`, as in `tiers/tiers.example.json`) | the agent uses the tier → model assignment you state in chat; if none, it asks at Gate 1 |
| `AGENT_AGILE_DENYLIST` | a text file of banned words, one per line | `check --self` reports the anti-leak rule **Not run** (`NOT_CONFIGURED`) — not an error |
| `AGENT_AGILE_LEDGER` | a path template for the central register file, containing `{project}` | only projects that declare `ledger.project` use it |

### 6.5 Verify after installing

```bash
cd ~/agent-agile-team && python3 scripts/check.py --self                                   # macOS
```

```powershell
python "$HOME\agent-agile-team\scripts\check.py" --self --root "$HOME\agent-agile-team"    # Windows
```

If the last line contains `→ Đạt` (`→ Pass`), the core is intact. Then open a **new session** and ask the agent: *"what do the agent-agile-team core rules say about
the two gates?"* — a correct answer means the rules are loaded.

### 6.6 First use in your own project

```bash
python3 ~/agent-agile-team/scripts/init.py .            # dry run: prints what would be created, writes nothing
python3 ~/agent-agile-team/scripts/init.py . --apply    # creates .agile.json + REQUESTS, SPRINTS, SPECS
python3 ~/agent-agile-team/scripts/check.py docs/plans  # checks sprint records
python3 ~/agent-agile-team/scripts/index.py .           # regenerates the "Open" block
```

`init` does not overwrite existing files; running it again changes nothing. After that, hand over work in plain words — for example *"Use
agent-agile-team: add order lookup by order code to this project."* — and read on in [`GUIDE.md`](GUIDE.md).

Updating: `git pull --ff-only` in the clone (Claude Code also needs `claude plugin marketplace update agent-agile-team`
and `claude plugin update agent-agile-team@agent-agile-team` — without these two commands the installed copy still has the old skills; Antigravity
needs links created for newly added skills; Codex re-runs the rule generator script). Removing does not delete the master registers or a project's sprint records.
Moving to a larger version (for example `0.2` → `0.3.0`): read [`docs/MIGRATION.md`](MIGRATION.md) section 4 — old records stay valid, with
new things to switch on.

## 7. Frequently asked questions

**I am not a programmer — can I use it?** Yes, in the role of the person who hands over and accepts work: you speak plainly,
read a summary of a few lines at the two gates, and are entitled to ask "what is `FR3`?". The technical part the agents do and record themselves.

**Does the agent push code or deploy on its own?** No. Push, PR, merging to the main branch and deploy are effects outside scope — only
after Gate 2 and when you nod. The agent also does not skip hooks, force-push, or lower test thresholds to get past a check.

**What records does small work need?** Tiny work uses `TASK.md` with two parts and passes Gate 1 per the assignment. Small work uses `SPRINT.md` with four parts.
The four separate files are for medium and large work.

**Does the repo contain any model name, price or account?** No. The repo knows only three tiers; the tier → model table,
the banned-word list and the place where lessons are stored live outside the repo, plugged in through environment variables. `check --self` ensures the core
does not reveal any particular machine's marks.

**Do I need Node, Docker or an outside service?** No. Only Git and Python 3.9+. The two token-measuring tools
(`ccusage`, `repomix`) in the `token-economy` skill are called through `npx` when you want, not required.

**Does it run on Windows?** Yes. The test suite runs on Ubuntu, Windows, macOS × Python 3.9 and 3.13 in CI.
The only caveat: Windows PowerShell 5.1 does not expand `~` for external programs.

**Must sprint records live inside the project repo?** No. For a public repo, set `visibility: public`
and point `artifact_root` outside in `.agile.json`; `check` blocks it if internal records end up inside a public repo.

**Can I use it for work that is not writing code?** The method and core rules are written for software development (code,
tests, review, git branches); the document templates and three tools do not require code, but most technical skills and the
reviewer agents are for software.

## 8. Current limits

Honest about where it falls short:

- **The seven-step workflow and Autopilot (roadmap) are pending.** The active process follows the six steps above.
- **Public repo (MIT), no public Release yet.** `0.3.0` is the first version number without the
  `-dev` suffix (rule in `method/conventions.md` section 4.1); there is no public Release yet. Upgrading projects already using
  `0.1`/`0.2`: [`docs/MIGRATION.md`](MIGRATION.md) section 4.
- **9 of 14 reference skills have not reached the retrieval threshold** (passed: `adr`, `deployment`, `rag-pageindex`, and `postgres`, `react` after the retest on 12 Nov): the agent finds the right place but the content is
  still too thin to fully answer; it is being supplemented and the way of measuring will change before further patching. Of 91 test questions only 1 failed.
- **Skill test files ran on one model line** (Tier 2 for the QA role, recorded as `T3` in the historical record). Results may differ on other models.
- **The Claude Desktop chat tab is not supported**; Codex and Antigravity do not load `agents/` as separate agents — they read them as role cards.
- **`check` proves the records are consistent, not that the content is correct**: evidence is still run by another agent;
  `check` does not open links and does not read the real results in the evidence cell.
- **Central register:** `init` and `index` do not yet write register lines themselves; comparison is by date, so two status changes within
  the same day can only be caught through the status.
- **The anti-leak rule runs only when a banned-word list exists** (variable `AGENT_AGILE_DENYLIST`); in CI there is no list,
  so the rule reports `NOT_CONFIGURED` and one test is skipped with a reason — this does not count as a Pass.
- **No English version yet** of the skills, the method and the introduction page; the frontmatter and `README.md` are in English.
