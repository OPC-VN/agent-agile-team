# Standard structure of the agent-agile-team repo

> **Conclusion:** the repo root contains only what the table in section 1 lists; each folder has one role, the twelve paths in section 2 are **hard**
> (tools and documents point at them, so do not move or rename them without changing the contract), and an untracked file at the root that is not ignored is **junk**:
> `python scripts/check.py --self` reports it at the `Phải sửa` (Must fix) level. The skeleton for a new workshop repo: `templates/repo-skeleton/`.

## 1. Repo root

| Item | Role |
|---|---|
| `AGENTS.md` | core rules, read by the agent every session (≤120 lines, ≤10 240 bytes) |
| `GEMINI.md` | pointer to `AGENTS.md` for Antigravity (holds no rules of its own) |
| `README.md`, `README.vi.md` | entry points: introduction and install (English · Vietnamese) |
| `CHANGELOG.md` | newest entry first; the first entry matches the manifest version |
| `NOTICE`, `LICENSE`, `LICENSES/` | copyright and licenses (distillation sources are **not** recorded in the repo; they live in the Workshop) |
| `REVIEW.md`, `ECOSYSTEM.md` | the repo's review rules; the repo's place in the ecosystem of repos by the same author |
| `INSTALL.md`, `GUIDE.md` | **short pointers** to `docs/INSTALL.md`, `docs/GUIDE.md` (kept so external links do not break) |
| `pyproject.toml`, `.gitattributes`, `.gitignore`, `.mcp.json`, `.agile.json` | tool configuration; LF for every text file |
| `.claude-plugin/`, `.codex-plugin/`, `.github/` | plugin manifests, CI (`verify.yml`) |
| `.claude/` | **untracked**: holds only machine-specific configuration and worktrees created by the app (`.claude/worktrees/`), ignored |
| `method/`, `roles/`, `tiers/`, `templates/` | the rules of play, role cards, tier tables, record templates |
| `skills/`, `agents/`, `hooks/` | 42 skills, 17 agents, the plugin's hooks |
| `scripts/`, `tests/`, `evals/` | the `init`/`check`/`index` tools, the pytest suite, the eval suite |
| `samples/`, `hosts/`, `docs/` | sample project, per-harness guides, reader-facing documents |

## 2. Hard paths (do not move or rename)

`skills/` · `hooks/hooks.json` · `scripts/` · `.claude-plugin/` · `.codex-plugin/` · `AGENTS.md` · `GEMINI.md` · `method/` · `roles/` ·
`tiers/` · `templates/` · `tests/`. Reason: the manifests, hooks, tests and harness documents point straight at them; changing one path changes the
contract, so every place that points to it must be fixed in the same pass and recorded in the CHANGELOG.

## 3. Junk at the root

- **Junk** = a file or folder at the repo root that is **untracked and not ignored** (measured with `git status --porcelain --ignored=no`).
- **Not junk:** ignored caches (`.venv/`, `.tmp/`, `.worktrees/`, `.claude/worktrees/`, `.coverage`, `.pytest_cache/`, `__pycache__/`) and untracked files
  under tracked folders.
- Enforced by the `root-junk` rule of `check.py --self` (level `Phải sửa`, Must fix); add it to `.gitignore` or delete it.
- A sprint's scratch folder is `.tmp/<SPR-NN>/`, cleaned up when the sprint closes on every branch of the menu (skill `closing-sprint` section 6);
  the agile on/off state is not in the repo (it is in the platform's state folder, written by `scripts/agile_state.py`), so cleaning `.tmp/` does not touch it.

## 4. The two order-desk sample projects: keep both

| Path | Role |
|---|---|
| `samples/order-desk/` | sample project for readers (the first sprint and later ones, with fixed expected results); `check.py samples templates` runs on it |
| `tests/fixtures/ledger/order-desk{,.md}` | fixture for the central register store tests; the content is entirely different, so do **not** merge them |

## 5. Plan records and the workshop repo skeleton

- This repo's sprint records are not in the repo (`/docs/plans/` is ignored); they live in the Workshop (`workshop-records/agent-agile-team/`).
- The skeleton for a new workshop repo (same structure: `docs/`, `hosts/`, optional `scripts/`, ignore file, `.gitattributes`, minimal `NOTICE`):
  `templates/repo-skeleton/`; see the `README.md` there.
