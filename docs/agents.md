# agents/

Topic-specific agents, one `<name>.md` file per agent. The agents are **read-only** (they do not edit code or run write commands; a "clean" working tree = empty `git status --short`, and when running
checks they use no-cache-write flags where available, such as `-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`), except
`build-fixer`, which may edit files (only exactly where the build error requires, and only used while the build is red). Reviewers, analyzers and
`code-explorer` are agents **other than** the one who did the work, pulled in by the Tech Reviewer (or by the Analyst or Architect for `code-explorer`)
through triggers (skill `code-review`, the cards in `roles/verifier/`). The frontmatter has no `model:`; the actual model is decided by the environment's tier table. Sources and licenses: see `NOTICE`.

## Index — 17 agents

| Agent | Pulled when |
|---|---|
| [python-reviewer](../agents/python-reviewer.md) | Python code changed: security, error handling, type hints, idioms, concurrency |
| [rust-reviewer](../agents/rust-reviewer.md) | Rust code changed: check/clippy/fmt/test, `unsafe` and FFI, errors, async, Windows paths and processes, exit/stdout contracts; read-only, but `cargo check` still runs `build.rs` and writes `target` |
| [fastapi-reviewer](../agents/fastapi-reviewer.md) | a FastAPI application changed: routes, schemas, dependencies, async, auth, CORS, OpenAPI — checks readiness for real use |
| [database-reviewer](../agents/database-reviewer.md) | SQL, migrations, schema, indexes, RLS or database performance changed (PostgreSQL first); has no Write/Edit |
| [security-reviewer](../agents/security-reviewer.md) | a diff touches user input, authentication/authorization, endpoints, secrets, external integrations — the target of security escalation |
| [silent-failure-hunter](../agents/silent-failure-hunter.md) | code that catches, wraps, retries or falls back on errors — hunts swallowed errors, wrong fallbacks, lost error context |
| [comment-analyzer](../agents/comment-analyzer.md) | code adds/edits comments, docstrings, API documentation — checks they match the code, are complete, and will not go stale |
| [rag-pipeline-reviewer](../agents/rag-pipeline-reviewer.md) | a RAG pipeline changed: vector store, chunking, embedding, rerank, citations, evaluation set |
| [code-explorer](../agents/code-explorer.md) | you need to understand an existing feature before changing it: traces entry points, execution flow, layers, dependencies into a `file:line` map; read-only |
| [code-reviewer](../agents/code-reviewer.md) | general independent review of a diff before merge (security, correctness, quality, tests), filtered by certainty, allowed to return 0 findings |
| [test-analyzer](../agents/test-analyzer.md) | a change adds/edits behavior: checks whether tests really cover it — untested branches and error paths, assertions that catch no regression, flaky patterns; does not write tests |
| [typescript-reviewer](../agents/typescript-reviewer.md) | TypeScript/JavaScript changed: type safety, async correctness, error handling, Node security, idioms |
| [react-reviewer](../agents/react-reviewer.md) | React/Next.js components changed (`.tsx`/`.jsx`): hooks, state, server/client boundary, a11y, render performance, React security; runs beside `typescript-reviewer` |
| [build-fixer](../agents/build-fixer.md) | build, compile, import or type-check is red and needs the smallest fix to turn green — **the only agent allowed to edit files**; does not swallow errors, skip/delete tests, or loosen config; stops after 3 failed fixes |

## Three decision-role agents (only when agile is ON)

| Agent | Role card | What it does |
|---|---|---|
| [business-reviewer](../agents/business-reviewer.md) | [roles/verifier/business-reviewer.md](../roles/verifier/business-reviewer.md) | reads the product as a user would, reports `RF` findings against `US`/`FR`/`SC` before Gate 2 |
| [gate-delegate](../agents/gate-delegate.md) | [roles/verifier/gate-delegate.md](../roles/verifier/gate-delegate.md) | records the Gate 1/2 conclusion on the user's behalf when a delegation sentence exists; is not the one who did the work |
| [advisor](../agents/advisor.md) | [roles/advisor/advisor.md](../roles/advisor/advisor.md) | challenges SPEC/PLAN before Gate 1; recommendations only |

These three agents are read-only, thin, and only point back to the role card. The remaining core roles (researcher, qa, implementer…) have no agent file of their own,
so when agile is ON, delegating through a generic subagent (`general-purpose`, `claude`, `Plan`, `Explore` or left blank) must open the brief with the tag
`[AAT role=<role>]` (the role is a name in `tiers/role-catalog.json`); `tier_hook` reads the first tag and forces the model by role, just as when delegating by agent name.
`[AAT role=direct]` is for direct work and does not force a model. A missing tag is blocked with `role_tag_required`, an unknown role with `unknown_role`;
ways out: add the tag, use `role=direct`, or `/agent-agile-team:agile stop`. Agents named in the catalog and agents from other plugins are left unchanged.
