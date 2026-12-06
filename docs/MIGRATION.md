# MIGRATION — old names to new names, and upgrading between versions

> **Summary:** two jobs. (1) When you meet an old skill or agent name (`superpowers:*`, `ecc-pack:*`, `dev-process:*`) in
> historical records — plans, PROGRESS, commits, memory — look it up in the tables in sections 1–3 to find its
> counterpart in this repo. New names **carry no prefix**; many old skills merged into one new skill; a few old
> skills are no longer skills (they became templates, tools, or role cards) or were dropped. Sources and licenses:
> [NOTICE](../NOTICE). (2) A project on version `0.1`/`0.2` moving to `0.3.0`: old record shapes stay
> compatible; the stricter check rules may require content fixes (for example old severity-scale labels), so run
> `check` after upgrading. Section 4 lists each case.

Meaning of the "Type" column: **rename** = one-to-one · **merge** = several old into one new · **other component** = no longer
a skill · **dropped** = not carried over · **moved out** = moved to another bundle, not part of this repo.

## 1. The Superpowers set (`superpowers:*`)

| Old name | New name | Type |
|---|---|---|
| `superpowers:brainstorming` | `shaping-spec` | rename |
| `superpowers:writing-plans` | `writing-plan` | rename |
| `superpowers:subagent-driven-development` | `running-sprint` | merge |
| `superpowers:executing-plans` | `running-sprint` | merge |
| `superpowers:dispatching-parallel-agents` | `running-sprint` (`references/parallel.md`) | merge |
| `superpowers:finishing-a-development-branch` | `closing-sprint` | merge |
| `superpowers:test-driven-development` | `tdd` | rename |
| `superpowers:systematic-debugging` | `debugging` | rename |
| `superpowers:using-git-worktrees` | `worktrees` | rename |
| `superpowers:verification-before-completion` | `verify-before-done` | rename |
| `superpowers:requesting-code-review` | `code-review` | merge |
| `superpowers:receiving-code-review` | `code-review` | merge |
| `superpowers:writing-skills` | `writing-skills` | rename |
| `superpowers:diagnosing-superpowers` | `writing-skills` (`references/diagnosing.md`) | merge |
| `superpowers:using-superpowers` | the "use skills" block in `AGENTS.md` | other component |

## 2. The technical set (`ecc-pack:*`) and upstream ECC

| Old name | New name | Type |
|---|---|---|
| `ecc-pack:ecc-python-patterns` | `python` | merge |
| `ecc-pack:ecc-python-testing` | `python` (`references/testing.md`) | merge |
| `ecc-pack:ecc-fastapi-patterns` | `fastapi` | rename |
| `ecc-pack:ecc-postgres-patterns` | `postgres` | rename |
| `ecc-pack:ecc-database-migrations` | `database-migrations` | merge |
| `ecc-pack:ecc-api-design` | `api-design` | rename |
| `ecc-pack:ecc-error-handling` | `error-handling` | rename |
| `ecc-pack:ecc-deployment-patterns` | `deployment` | merge |
| `ecc-pack:ecc-docker-patterns` | `deployment` (`references/docker.md`) | merge |
| `ecc-pack:ecc-github-ops` | `github-ops` | rename |
| `ecc-pack:ecc-security-review` | `security-review` | rename |
| `ecc-pack:security-audit` | `security-audit` | rename |
| `ecc-pack:ecc-prompt-optimizer` | `intake` (checklist of 11 missing-context points) + `running-sprint/references/brief.md` | merge |
| `ecc-pack:ecc-context-budget` | `token-economy` | merge |
| ECC `strategic-compact` | `token-economy` | merge |
| ECC `learn-eval` | `closing-sprint` (`references/lessons.md`) | merge |
| `ecc-pack:ecc-knowledge-ops` | — left the pack before Wave 1; the equivalent idea → `closing-sprint/references/lessons.md` + the environment's memory rules | moved out |
| agent `ecc-pack:ecc-python-reviewer` | agent `python-reviewer` | rename |
| agent `ecc-pack:ecc-fastapi-reviewer` | agent `fastapi-reviewer` | rename |
| agent `ecc-pack:ecc-database-reviewer` | agent `database-reviewer` (Write/Edit permission removed) | rename |
| agent `ecc-pack:ecc-security-reviewer` | agent `security-reviewer` | rename |
| agent `ecc-pack:ecc-silent-failure-hunter` | agent `silent-failure-hunter` | rename |
| agent `ecc-pack:ecc-comment-analyzer` | agent `comment-analyzer` | rename |
| agent `ecc-pack:ecc-rag-pipeline-reviewer` | agent `rag-pipeline-reviewer` | rename |
| `ecc-pack:ecc-brand-voice`, `ecc-pack:ecc-seo`, `ecc-pack:ecc-market-research`, agent `ecc-pack:ecc-seo-specialist` | — (marketing set of the source environment) | moved out |
| `ecc-pack:ecc-frontend-slides`, `ecc-pack:ecc-google-workspace-ops`, `ecc-pack:literature-review`, `ecc-pack:scholar-evaluation` | — (shared skill set of the source environment) | moved out |

## 3. The development-process set (`dev-process:*`)

| Old name | New name | Type |
|---|---|---|
| `dev-process:plan-eng-review` | `plan-review` | rename |
| `dev-process:web-qa` | `web-qa` | rename |
| `dev-process:bug-triager` | `bug-triage` | rename |
| `dev-process:adr-writer` | `adr` | rename |
| `dev-process:migration-rehearsal` | `database-migrations` (`references/rehearsal.md`) | merge |
| `dev-process:code-review-routing` | `code-review` (routing, verification gate); bug hunting without a diff → `debugging` | merge |
| `dev-process:document-release` | `closing-sprint` (`references/docs-sync.md`) | merge |
| `dev-process:preflight-gate` | `closing-sprint` (`references/preflight.md`) | merge |
| `dev-process:release-notes-writer` | `closing-sprint` (`references/release-notes.md`) | merge |
| `dev-process:sprint-orchestrator` | `method/process.md` + `scripts/init.py` + `templates/sprint/` | other component |
| `dev-process:registry-syncer` | `scripts/index.py` + `templates/registry/` | other component |
| `dev-process:openspec-proposer` | the "contract / interface change" section of `templates/sprint/SPEC.md`; the Add / Change / Remove deltas of `templates/registry/feature-spec.md` | other component |
| `dev-process:test-mapper`, `dev-process:rtm-auditor` | role card `roles/executor/qa.md` (coverage table `FR` → `VR`) + four traceability rules of `scripts/check.py`: `task-without-trace`, `report-sc-without-vr`, `report-fr-without-vr`, `xref-missing` | other component |
| `dev-process:open-code-review-delegate` | — (the original is in the git history of the source environment) | dropped |

## 4. Upgrading a project from `0.1` / `0.2` to `0.3.0`

`0.3.0` bumps MINOR per [method/conventions.md](../method/conventions.md) section 4.1: it only adds backward-compatible capability and
does not rename or remove any skill, agent, command, or key. The name tables in sections 1–3 have no new rows. Update the installed copy per
[hosts/](../hosts/README.md) (Claude Code: `claude plugin marketplace update agent-agile-team` then
`claude plugin update agent-agile-team@agent-agile-team`; Antigravity: create links for newly added skills; Codex: re-run the
rules-generation script). Then compare against the table below.

| In your project | `0.1` / `0.2` | `0.3.0` | What to do |
|---|---|---|---|
| `.agile.json` | no `ledger` key | adds the `ledger.project` key (empty = off); a wrongly shaped file → `check` reports `config-invalid`, `init`/`index` exit 2 with the same message, no traceback | **Optional.** An absent key takes the default (ledger off). To enable the central ledger: add `"ledger": {"project": "<name>"}` by hand (`init` does not overwrite an existing file), set `AGENT_AGILE_LEDGER` on the machine, and create the ledger file from [templates/registry/LEDGER.md](../templates/registry/LEDGER.md) — `init` does not build this file. The four `ledger-*` rules run only when the key is non-empty ([scripts/README.md](../scripts/README.md)) |
| Very small work records | one `SPRINT.md` with four parts SPEC · PLAN · PROGRESS · REPORT (`--tiny`) | one `SPRINT.md` with **two parts**, `Kế hoạch` (Plan) · `Kết quả` (Result) (`init --tiny`, template `SPRINT-tiny.md`) | Old sprints **stay as they are** — the four-part form at the very small size is still valid. Build new sprints with `init --tiny` |
| Small work records | four files, same as the medium size | one `SPRINT.md` with four parts (`init --size small`); one reviewer different from the maker | Old sprints **stay as they are** — four files at the small size are still valid. Build new sprints with `init --size small` |
| Direct work (`Làm thẳng`) | even very small work had a sprint record | work of 1–2 operations with a clear result, or where the user says plainly no sprint is needed: no `RQ-` / `SPRINT.md` / ledger row; still verify and report evidence | New behavior floor on size; changing flows and risk areas still apply; do not split one goal to dodge a sprint. The accompanying test does not turn a text change into three operations ([method/sizing.md](../method/sizing.md)) |
| Intake (`Tiếp nhận`) | record the request, then collect questions up to Gate 1 | one collected message: restate the goal, push back with a proposal, size/risk per item, ask whether to open a sprint; wait for confirmation, then write one `RQ-` with the answers | This turn is not Gate 1 and does not replace the two acceptance gates. Skip the turn for direct work that is unambiguous or when the user says plainly no sprint is needed ([skills/intake](../skills/intake/SKILL.md)) |
| `check`: new rules | — | `sprint-size-mismatch` (`Phải sửa`, Must fix): `SPRINT.md` at medium/large size, or at very small size but built as four files; `ledger-missing-row` · `ledger-stale` · `ledger-unreadable` (`Phải sửa`) · `ledger-unconfigured` (`Ghi chú`, Note) when `ledger.project` is declared | Records that follow the `0.2` rules do not hit the new rules: `SPRINT.md` was then only for the very small size. Run `check` once after upgrading to be sure |
| `check`: `old-scale-label` is broader | only looked at table cells in the "Mức…" (Level) column and text after "Mức:" | adds source-style labels inside sentences — `CRITICAL`/`HIGH`/`MEDIUM`/`LOW` in exact uppercase, `[HIGH]`/`[WARN]` at line start, score thresholds such as `confidence ≥ 80`; old-scale Vietnamese labels under a "Mức"/"Độ nghiêm trọng" (Level / Severity) column | Old records may **newly be flagged** where tool output was copied verbatim. Switch to the common scale (Block / Must fix / Should fix / Note, in the record `Chặn` / `Phải sửa` / `Nên sửa` / `Ghi chú`) ([method/severity.md](../method/severity.md)); labels inside code spans or code blocks are not examined |
| Self-check (`qa` shares the maker's label) | at "small work", one agent doing both declares "self-check, not independent", verdict at most conditional pass | valid only at the **very small** size; at small and above, a `qa` sharing the maker's label is a Must fix even if declared — `check` catches it only when undeclared or declared with `verdict: pass`, the rest is caught by whoever reads the record ([roles/README.md](../roles/README.md)) | Sprints open at small size or above: assign a reviewer different from the maker before Gate 2 |
| Work touching rules, secrets, authentication | one Tech Reviewer | `dual-review`: two independent reviewers on the same rubric, both must pass for a pass; the second reviewer is recorded in the `note` element of `roles` (`reviewer 2: <label>`) | Applies from new sprints with `risk_tags` `rules` / `secret` / `auth` ([roles/verifier/dual-review.md](../roles/verifier/dual-review.md)). Old records need no change |
| Review from medium size | per the `code-review` skill | four-phase review gate ([method/review-gate.md](../method/review-gate.md)): parallel by aspect · merge by evidence · adversarial check of Block / Must fix findings · close on failure | No new key or file; reviewers also read `review-gate.md` when briefed |
| Code standards | none | `method/standards/`: 7 common standards + `python`, `typescript`, `react`, `web`; the Implementer and Tech Reviewer read them, they are **not** loaded into `AGENTS.md` | Optional; the 80 % coverage threshold for new/changed code is unchanged |
| New skills and agents | 28 skills · 7 agents | 32 skills · 13 agents: adds `react`, `frontend`, `e2e-testing`, `eval-harness`; agents `code-explorer`, `code-reviewer`, `test-analyzer`, `typescript-reviewer`, `react-reviewer` (read-only) and `build-fixer` (the only agent allowed to edit files, T2) | Update the installed copy (top of this section). On Codex and Antigravity, `agents/` is still read as role cards in the brief |
| Version number | no rule yet | `method/conventions.md` section 4.1: `MAJOR.MINOR.PATCH`, each wave bumps exactly one part, `-dev` before release; the agent **proposes** the level at Gate 2, the user decides | Apply to your own project if you want the same rule; this repo does not force it |

**If you keep a fork or add your own skills** to the repo: `tests/test_skill_tests.py` in `0.3.0` drops the date-based exemption —
**every** test file (`tests/pressure.md`, `tests/retrieval.md`) must carry `skill_sha` (hash of the skill tree excluding `tests/` at HEAD) and `tier`;
`result` and `model` must follow the list of valid statuses ([tests/README.md](../tests/README.md)). Test files from `0.2` missing those two
keys turn `pytest` red until the test file is re-run and fully filled in (how to run: [skills/writing-skills](../skills/writing-skills/SKILL.md),
`references/testing.md`).

## 5. Routing and effort — candidate, not yet promoted

No version change and no automatic update of the plugin or cache. The new method in [task-routing](../method/task-routing.md)
separates size/risk, technical difficulty, tier, and effort; default medium, human override per field, a notice
before PLAN/dispatch/change/handoff, three verified repair cycles, and total counters are kept. The lower-tier model for
bounded/routine work and the parallel thresholds need a pilot; the fixed-role-tier baseline continues.

Old records without a marker or outside the manifest stay unchanged. The pilot uses the marker `routing-evidence:v1` with JSON
schema 1, and the QA manifest stays independent; deleting the block does not avoid the completeness check. The roles
frontmatter shape does not change. Actual/usage/cost fields not yet observed are recorded as null + reason, never taken from requested values or 0.
Producer/consumer contract and how to check: [evaluation](../evals/task-routing/contract.md),
[scripts](../scripts/README.md), [templates](../templates/README.md).

Model/effort/capability adapters belong to the environment and are opt-in; legacy absent controls keep the old behavior.
When native is unsupported, stop before the call, with no model fallback. A routed resume needs a known matching identity and
effective effort/capability/approval; null is not treated as a wildcard. No change to context tier, mapping, or
global config. A fresh catalog is not the same as access granted. Core environment rules need their own approval and standard deployment.

Rollback before release: keep the baseline mapping, drop the routing opt-in on new assignments, and revert each approved
source slice in the deployment checkout; keep failed records/ledger/evidence. If the rules were deployed later,
rebuild and deploy from the old source through the official pipeline, never by hand-editing the generated copy. Do not reset the whole
repo or delete history/dirty edits to roll back. Gate 2, the pilot, and deployment are not counted as passed just because fixtures pass.
