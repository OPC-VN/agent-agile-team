# User guide — your first sprint

> **Conclusion:** in Claude Code, type `/agent-agile-team:agile` for auto mode. A Gate Delegate signs both gates within
> your authorization (except sprints touching hard-floor files, fence files or `secret`/`auth` risk: those gates come to you), and you read the final report and its "Needs a person" section. To sign the gates yourself, type
> `/agent-agile-team:agile manual` and answer "approve" at Gate 1 and "Pass / Conditional pass / Fail" at Gate 2.
> The agent does and records the work, and has **another agent** check it. For work of 1–2 clear operations, or when
> you say "no sprint needed", the agent **does it directly**, with no records. This file walks you through one real
> sprint from start to finish.

Not installed yet: see [`INSTALL.md`](INSTALL.md). The roles of the three documents: `README.md` at the root is the
entry point (introduction and install), this file walks through a first sprint step by step, and `OVERVIEW.md` is the
big picture and reference. Full rules: [`method/process.md`](../method/process.md). If you want the big picture before
going through a sprint — what this kit does, what it contains, how it is structured: [`docs/OVERVIEW.md`](OVERVIEW.md),
or the web version <https://github.com/OPC-VN/agent-agile-team>.

## 1. Three concepts to know

- **Sprint** = one goal (one feature, one bug fix, one round of adjustments), as long or short as the work needs, not
  measured in weeks. Each sprint has one folder with four documents: SPEC (what to do), PLAN (how), PROGRESS (where
  things stand), REPORT (the result). **Very small** work needs only a single two-part `TASK.md` (`Kế hoạch` = Plan,
  `Kết quả` = Result); **small** work uses a single `SPRINT.md` with all four parts; the four documents are used only
  from medium size up.
- **Root registers** — three long-lived files of the project: REQUESTS (every request over time, codes `RQ-001`…),
  SPRINTS (every sprint, codes `SPR-01`…), SPECS (every running feature, codes `FS-001`…). At the top of each register
  is an "Open" block (`Đang mở`) so the agent can look things up quickly.
- **Roles and tiers** — agents take roles (Analyst coordinates, Architect, Implementer, QA, Researcher who reads
  without drawing conclusions, Business Reviewer, Tech Reviewer, Gate Delegate, Advisor — nine roles in three groups:
  execution, verification, advisory). A role determines the tier used to choose a model. See the [role-based tier table](../tiers/README.md#1-quy-đổi-tier-theo-vai).
  Verification is independent of execution.

## 2. Set up the frame for a project (once)

In your project folder (not this repo's folder), ask the agent to run this — or run it yourself:

```bash
python3 ~/agent-agile-team/scripts/init.py .            # macOS: dry run — prints what would be created, writes nothing
python3 ~/agent-agile-team/scripts/init.py . --apply    # creates .agile.json + REQUESTS, SPRINTS, SPECS
```

```powershell
python "$HOME\agent-agile-team\scripts\init.py" .            # Windows PowerShell: dry run
python "$HOME\agent-agile-team\scripts\init.py" . --apply
```

`init` never overwrites an existing file; running it again changes nothing. The default paths (`docs/plans/`,
`docs/specs/`) can be changed in `.agile.json`. To preview a project that has been used for real:
[`samples/order-desk/`](../samples/README.md).

## 3. The six steps — what you do, what the agent does

| Step | You | Agent |
|---|---|---|
| 1. Intake | State the request in plain words. You can correct the goal, size, or decision to open a sprint in the agent's **one message** | Sends **one consolidated message** with the goal, questions, recommended size and whether to open a sprint. It proceeds with the recommendation unless you correct it, and records the request in REQUESTS when opening a sprint. For **direct** work (1–2 clear operations, or you say "no sprint needed"), it does the work at once, checks it and reports in the reply without opening a record |
| 2. SPEC then PLAN | **Gate 1** in manual mode: read the summary and answer "approve" or "adjust: …". In auto, the Gate Delegate signs within your authorization | Opens the sprint with `init --sprint`, writes SPEC + PLAN; from medium size up it asks a reviewer to check the PLAN before presenting it. Until approved it **writes no code** |
| 3. Execution | Nothing to do | Does each task per the PLAN, updates PROGRESS with evidence; where the PLAN is silent it decides and records one `Phán quyết:` (Verdict) line |
| 4. Verification | In manual mode, decide whether to continue or stop if blocking or must-fix findings remain after three review rounds | An independent agent checks the work. Blocking or must-fix findings send it back to step 3. If they remain after three review rounds, the Gate Delegate decides in auto mode within your authorization |
| 5. REPORT | **Gate 2** in manual mode: sign Pass / Conditional pass / Fail. In auto, the Gate Delegate signs within your authorization and you read the final report | Writes the REPORT (conclusion first, how to use, how to roll back, what is left behind), and turns remaining debt into new `RQ-` lines |
| 6. Lessons | Decide whether to promote a lesson into a rule | Records lessons where the environment says to; important lessons are only **proposed** for promotion |

At each gate you can ask a verifier (Tier 3–4) for a **recommendation** covering the choice, reasons and cost if wrong.
In auto mode the Gate Delegate **approves on your behalf** under the standing grant recorded in the PLAN `delegation` block; you do not need to repeat it, and you can state scope or deadline limits when you assign the work. Saying "Revoke delegation for SPR-NN."
(`Thu hồi duyệt thay SPR-NN.`) stops it immediately. [Gate delegation](../method/process.md#duyệt-thay-mặc-định)

In Claude Code, type `/agent-agile-team:agile` or `/agent-agile-team:agile manual`, then describe the goal in plain words. For example, *"Add an order lookup by code to this project."*

Use the six steps above for a sprint today. The seven-step workflow (roadmap) plans a research step before SPEC and PLAN, and Autopilot (roadmap) adds levels of gate delegation.
See the [process reference](PROCESS.md) for the available commands and the planned workflow.

## 4. When the agent stops and who decides

The agent records a blocker when it encounters (a) an **irreversible action**, (b) **security or secrets**, (c) an
action **outside the assigned scope**, or (d) a **PLAN invalidated by a wrong assumption**. In auto mode, the agent stops
the affected step for (a), (b), or any of the [always-blocked items](PROCESS.md#always-blocked) and lists it under "Needs a person"
in the final report. For (c), the agent stops the affected step. The Gate Delegate decides within your authorization
or leaves the decision in the final report. A broken PLAN (d) stops the sprint. In manual mode, you decide at the stops and sign the gates.
If a tier runs out of model quota, the agent stops the affected work and records the blocker in the final report.

## 5. Three tools that keep the records

```bash
python3 ~/agent-agile-team/scripts/check.py docs/plans      # macOS: checks documents — all parts present, codes in the standard form, no self-grading
python3 ~/agent-agile-team/scripts/index.py .               # regenerates the "Open" block at the top of the three root registers
python3 ~/agent-agile-team/scripts/check.py --self --root ~/agent-agile-team   # checks the methodology repo itself
```

```powershell
python "$HOME\agent-agile-team\scripts\check.py" docs\plans      # Windows PowerShell
python "$HOME\agent-agile-team\scripts\index.py" .
python "$HOME\agent-agile-team\scripts\check.py" --self --root "$HOME\agent-agile-team"
```

`check` exits 0 = Pass, 1 = Fail (prints each finding with file and line), 2 = input error. The agent runs them
before each gate; you only need to read the last line. Windows PowerShell 5.1 does not understand `~` in `python`/`git`
commands — use `"$HOME\…"` as in the block above. For warnings or lost Vietnamese diacritics:
[`docs/troubleshooting.md`](troubleshooting.md).

## 6. Reading sprint documents quickly

- The **first sentence** of every document and every presentation is the conclusion — reading the first sentence is
  enough to decide most cases.
- Codes always come with a short name, for example "`FR3` (lookup by order code)"; if you meet an unfamiliar code,
  ask "what is `FR3`?".
- To find out "where is feature X, which sprint is open": ask the agent — it looks at the "Open" block (`Đang mở`) of the three root registers
  instead of opening each old sprint.
- If you meet an old skill name in historical records: [`docs/MIGRATION.md`](MIGRATION.md).
