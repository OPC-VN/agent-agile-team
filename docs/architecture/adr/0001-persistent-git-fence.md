# 0001. Put a persistent git fence on protected repositories, with two independent layers

Status: superseded (SPR-20, 13/11/2026: git-fence and the shim removed entirely; safety rests on git for rollback and on GitHub rulesets; see the SPR-20 plan, version 2) · Sprint: SPR-16 (programme SPR-15) · Related: `method/git-permissions.md` (removed), `method/autopilot.md` section 5, the Architecture section of the SPR-16 PLAN

## Context

The autopilot fence only switched on when the command `Bật autopilot …` ("enable autopilot") was given and the marker file `.tmp/autopilot.json` existed; with no marker file, `git push origin HEAD:main`
went straight through. Programme SPR-15 wanted agents to put nothing on the main branch or outside the machine without the user saying so, **even when autopilot is off**.
The real constraints: a hook only sees shell commands and file-writing tools through registered matchers; Codex and Antigravity have no "ask" layer yet; Codex hooks must be trusted
by the user; some repositories are worked on directly on `main` (the root repo of a workspace) and would be blocked even from writing records if the full table applied; the guard runs
within the hook's `timeout: 10` seconds on Windows. Who is affected: the user (more questions), every session with the plugin enabled in a repo that has `.agile.json`.

## Options

| Approach | Trade-off | When it fits |
|---|---|---|
| Only extend the autopilot fence (unchanged: needs the marker file) | no change to daily behaviour; but outside autopilot nothing guards, which is exactly the existing gap | when relying on instructions is acceptable |
| **Persistent fence inside the guard (`git_fence.py`) + a second independent layer (GitHub ruleset or `pre-push`)** | asks/blocks in repos showing protection signs, may block a valid command by mistake and adds hook latency; layer (b) does not go through the agent, so it also blocks scripts | when a machine block at the hook layer is needed **and** a route is needed for what the hook cannot see |
| Only ruleset/`pre-push` (drop the hook) | fully independent of the agent but cannot "ask"; it only refuses after the command has reached the remote; not every GitHub plan has rulesets | when the hook is not trusted on any host |

## Decision

Chose the **persistent fence in the guard plus a second independent layer**, because the constraint "put nothing outside without the user saying so, even when autopilot is off"
needs both a layer that blocks before the command runs (the hook) and a layer that does not depend on the agent (ruleset/`pre-push`). The fence lives in the module `scripts/git_fence.py`, called by
`autopilot_guard.py` so there is **one** process per hook run. Repos worked on directly on `main` use the `push-only` level, set by the user in a list kept outside the repo.

## Consequences

- Easier: sending work outside always goes through a person; the flag `+đẩy-nhánh` ("push branch") allows pushing a sprint branch to its contracted target without opening the main branch.
- Harder: more questions in protected repos; each contract change must change the rules, the check tool, the templates and the tests together; the guard adds a few read-only `git` calls (total ≤ 4 seconds).
- Fixed: `method/git-permissions.md` (removed) and the files in `FENCE_FILES` are a hard floor that a delegated-approval sprint cannot edit; the protection list lives outside the repo.
- Rolling back: disable the plugin or `git revert` the TK7–TK9 commits of SPR-16; real hooks written into the user's configuration are restored from the record. What remains is a behavioural fence
  (scripts, MCP/terminal tools, `gh` aimed at another repo), stated plainly in `method/git-permissions.md` (removed) section 8 — this ADR does not promise to block them.
