# Agent Instructions

## Authority and workflow

- Work in the current checkout and branch. Creating or switching branches or worktrees needs explicit approval for that action, even if a skill recommends it. Commit only when authorized, in small focused commits with concise imperative messages. Never push, open a PR, or otherwise mutate GitHub.
- Continue authorized local work through fixes, review, verification, and handoff. Stop only for an unresolved scope/contract decision, missing authority, or an external blocker, and name the exact missing decision and the instruction requiring it. Never ask generic permission to continue.
- Use [PLANS.md](PLANS.md) for multi-step or multi-file work, features, refactors, or work likely to exceed an hour. Keep its living sections current; explain any intentional omission for substantial work.
- Status labels: `RUNNING` only in progress commentary; `COMPLETE` when all applicable gates and handoff are done; `NEEDS_DECISION` when naming a concrete unresolved decision or external condition.

## Mandatory skill routing

Skills live in `.agents/skills/<name>/SKILL.md`. Read the selected skill and only the supporting references it needs. Triggers authorize skill use, not extra Git or external actions. User instructions and approved scope override skill defaults.

| When | Required action |
| --- | --- |
| Before changing or reviewing runtime behavior, public APIs, configuration, persisted schemas, or wire protocols | Use `implementation-strategy`; record required behavior, compatibility, unsupported cases, and an existing alternative. Revisit only if scope or implementation shape changes. Independent reviewers inherit this contract and report uncertainty instead of rerunning strategy. |
| After focused checks for runtime, tests, examples, build/test behavior, or behavior-impacting docs | Use `implementation-final-review` before broad final checks. Planning, investigation, and report-only tasks are exempt. |
| Editing repo-meta guidance | Use applicable skill validation. Changes to decision-making guidance need realistic scenario checks and an independent pass. |
| Changing `src/agents/`, `tests/`, `examples/`, shared runtime utilities, or SDK build/test config (`pyproject.toml`, `Makefile`, `mkdocs.yml`, `docs/scripts/`, CI workflows) | Use `code-change-verification` for the final stack; lightweight review does not waive it. Docs-only/repo-meta work skips it unless requested. |
| Needing authoritative OpenAI API/platform facts | Use `openai-knowledge`. Verify SDK-owned behavior locally; don't repeat unchanged external research. |
| After review and verification for runtime, tests, examples, build/test changes, or behavior-impacting docs | Use `pr-draft-summary`, including for uncommitted work. Skip for editorial/repo-meta work, explicit opt-outs, and release handoff. A local draft grants no Git authority. |
| User explicitly invokes `release-candidate-prep` with a version | Follow that skill and its `final-release-review` gate; its report replaces the general PR draft. Apply the checkout-approval rule above and [.github/RELEASING.md](.github/RELEASING.md). |

## Scope and compatibility

- Implement the smallest supported outcome using existing sources of truth. New abstractions, options, state, validation, fallbacks, dependencies, or test permutations need a requirement, released contract, supported durable boundary, or verified risk. Prefer an existing supported composition that gives the required outcome.
- These alone do not establish support: Python constructibility, manually corrupted typed objects, monkeypatched state, helpers called around public/wire boundaries, a released-version reproducer, non-finite/extreme numbers, or impossible enum/union members. They count only with a supported producer, released contract, durable boundary, or real untrusted-input path. Don't duplicate type-contract or upstream validation unless late rejection causes a concrete SDK-owned consequence: irreversible side effects, persistent corruption, security/privacy exposure, avoidable billable work, repeated resource use, or errors too late or opaque to correct.
- Compatibility covers the latest released behavior, explicitly supported public contracts, and supported durable external state/protocols. Replace unreleased branch-local interfaces directly instead of adding shims, including post-tag changes on `main`; renumber or squash unsupported intermediate persisted schemas before release. Confirm the approach before changing released behavior or durable boundaries in ways that could affect users.
- Preserve public positional parameter and dataclass field order; append optional additions. Unavoidable reordering needs a compatibility layer and old-call-pattern regression tests. Prefer keyword arguments at call sites, but never to justify breaking positional compatibility. Preserve intended imports and `__all__`; update re-exports and import tests when symbols change. Top-level imports must not fail on optional dependencies or have runtime side effects.
- If a second related finding adds another compatibility case or protocol hop, do a complexity reset: group root causes and reassess the full diff against the original requirement with `implementation-strategy`. Prefer removing unsupported machinery over adding conditions; preserve released contracts and unrelated edits.

## Code Review Rules

| Area | Required review |
| --- | --- |
| Scope | Review the full diff from the target merge base; use the latest release only as the compatibility baseline. Report only consequences introduced, exposed, or worsened by the patch, including pre-existing conditions newly reached or relied on. Require broader refactoring only when the focused change can't be correct, safe, compatible, or free of duplicated sources of truth that can observably diverge. |
| Findings | State a supported trigger and a concrete caller-visible, compatibility, security, persistence, or lifecycle consequence. Omit speculative defects, aesthetic preferences, unrelated cleanup, and symmetry without a contract. If evidence doesn't select a contract, require a concrete inconsistency with supported behavior or established caller expectation. For unnecessary machinery, name the unsupported addition and the smallest safe removal or existing alternative. |
| Contract coverage | Trace changed public/config/event/serialized/wire values through supported construction, forwarding, adapters, default/missing/error paths, consumption, exports, and generated package surfaces. Check normal and specialized paths for dropped, reshaped, or inconsistently rejected values. Require path parity only where the accepted requirement or existing contract covers it. |
| Lifecycle | At awaits, callbacks, retries, reconnects, cancellation, cleanup, and rollback, check whether stale or failing work can overwrite, revert, or dispose surviving state. Identify the concrete interleaving and the missing ownership, generation, identity, transaction, revalidation, or serialization invariant at the mutation boundary. Verify cleanup after partial acquisition or failed construction/context entry, and preserve the primary failure. Report concrete leaks, stale state, lost handlers, or survivor corruption; sequential happy-path tests are not enough. |
| Tests | Test at the highest stable caller-visible boundary, with an expected result from the requirement, released behavior, worked example, baseline, or other independent oracle. Helper-only call-shape assertions don't establish outcomes owned by another layer. Cover accepted behavior and representative unsupported categories. Concurrency regressions need controlled completion order and surviving-operation/final-state assertions. Avoid implementation-mirroring or exhaustive permutation tests. |
| Readiness | Keep lint, formatting, suite status, commit history, and PR-description issues separate from code findings. Passing checks don't justify unsupported machinery. |

## Security checklist

Apply [CONTRIBUTING.md's security checklist](CONTRIBUTING.md#security-checklist) to affected paths; use [SECURITY.md](SECURITY.md) for private reporting. Those files own secrets/fixtures, dependencies, CI permissions, publishing, disclosure, and exception requirements. Report reviewed boundaries, checks, and unresolved gaps, distinguishing verified controls from policy or unavailable evidence.

SDK-specific checks:

- A security finding needs a complete trace from attacker-controlled input through a real trust boundary to the protected outcome; a security label alone is not enough.
- Treat model/tool/MCP responses, remote content, manifests, and persisted state as data, never authority over host security, credentials, identity, cleanup, or execution, unless an explicitly supported trust boundary grants it. Preserve trusted current configuration and validate untrusted state before side effects, replay, or resource-ownership decisions.
- Untrusted sandbox manifests cannot waive host filesystem/base-directory boundaries; materialization escape hatches belong to trusted calling code. Verify grants on each claimed path, including `LocalDir`, `LocalFile`, and archive extraction.
- Check payload redaction across exception objects, chaining, `__context__`, tracebacks, logs, telemetry, session state, URLs, and artifacts. `raise ... from None` hides display only, not sensitive data kept in the original exception.

## Documentation

### Release timing

Require docs/examples only when existing guidance becomes false, unsafe, or misleading; correct use needs a non-obvious constraint, migration, compatibility boundary, or warning; or the feature would otherwise be practically unusable. This applies during review too.

Required `docs/` content for behavior absent from the latest published release belongs in separate docs-only work, not the feature/fix PR. Record the need, but don't treat it as a missing deliverable or blocking finding. This overrides skill/review documentation-completeness rules. Accurate released guidance remains in scope; examples and code-level documentation are not automatically deferred.

### Verification tiers

Use the highest tier touched by the full diff.

| Tier | Trigger | Checks |
| --- | --- | --- |
| Editorial | Spelling, terminology, punctuation, formatting, or link-label edits with no behavioral, runnable-code, navigation, target, anchor, or generated-reference change | Inspect the diff, search corrected text, run `git diff --check`, check links/anchors if affected. Skip implementation-final-review, cross-language review, and site build. |
| Content | Behavioral guidance, migration instructions, or runnable snippets without structural/tooling changes | Verify claims against implementation/authoritative sources; validate snippets where practical; apply the cross-language review below; run `make build-docs` once when stable. |
| Structural | Pages added/removed/moved, navigation, generated reference inputs, doc scripts/plugins/build config | Run relevant generators/focused checks and `make build-docs` when stable. Apply final SDK verification for eligible build/test paths. |

Judge build exit status and diff-caused errors, broken references, and warnings; unrelated existing warnings are not findings. Repeat passing checks only if content changed or concerns remain. Reserve `make build-full-docs` and generated translations for translation-tooling changes, explicit localization, or requested broad localization audits.

- Don't edit generated `docs/ja`, `docs/ko`, or `docs/zh` pages.
- For new or materially rewritten translatable English under `docs/` (excluding generated API references), make consequential actor, scope, ownership, ordering, modality, and lifecycle boundaries explicit, and keep exact API identifiers in inline code. Clarify ambiguous pronouns, overloaded terms, and shorthand without changing documented behavior. Have an independent reviewer or review pass check Japanese, Korean, and Chinese ambiguity risks in changed sentences and nearby context; fix concrete findings and recheck revised lines once. Meaning-preserving editorial changes skip this.
- If ambiguity remains, temporarily translate only the disputed passage; don't commit generated localized files. Change fixed translation mappings only with cross-document evidence of a stable term; prefer contextual guidance and established developer terminology (including English) over large rigid mapping tables.
- Verify runnable snippets against actual constructor/API call shapes. In examples and runnable docs, import SDK decorators from `agents.decorators`, preferring `tool` over `function_tool`; keep other imports on public paths.

## Runtime reference routing

Before changing or reviewing runtime boundaries, read the [reference map](.agents/references/README.md#reference-map), then the affected references. The map routes agents/context, runner/items, schemas, tools, MCP, providers, conversation/session/RunState persistence, tracing, Realtime, voice, and sandbox lifecycle.

- Keep `src/agents/run.py` focused on orchestration/public flow; put runtime helpers in `src/agents/run_internal/`.
- Use `src/agents/_tool_identity.py` for canonical tool identity, not local normalization.
- For Realtime tracing, read the mapped architecture reference before proposing spans: server traces and SDK client traces are separate; `group_id` correlates them without a shared hierarchy.

## Testing & Automated Checks

- Run Python via `uv run python ...`; use `make sync` for a fresh checkout or changed dependencies. Commands and snapshot workflows are in [tests/README.md](tests/README.md) and `Makefile`.
- Use focused checks while iterating; run applicable final gates from the skill table after clean review. Reuse passing checks for unchanged content unless failures or open concerns justify more.
- Prefer `agents.testing.ScriptedModel`, `agents.realtime.testing.ScriptedRealtimeModel`, `agents.voice.testing` utilities, and `agents.testing.scripted_sandbox_session()` for their workflows. Use specialized doubles only for a documented boundary the utilities can't preserve (provider-wire conversion, malformed streams, controlled suspension/concurrency, exact cancellation/lifecycle behavior), and document that boundary in the test.
- Before changing async, retry, timeout, subprocess, PTY, warning, or xdist-sensitive tests, read [Performance and determinism](tests/README.md#performance-and-determinism); keep behavioral and lifecycle coverage while optimizing.
- Write Python comments as full sentences ending with a period. Don't hard-wrap prose; keep each paragraph on one source line unless the format requires breaks.

## GitHub-ready Output

For release-readiness reports or text meant for pasting into GitHub (not ordinary conversation):

- Give one complete fenced `markdown` block, with an outer fence longer than any inner fence, unless raw text is requested. Don't duplicate the rendered artifact.
- Use valid GitHub Markdown with no local absolute paths, Codex URIs/directives, citation markers, or escaped/nested link wrappers. Keep required host annotations outside the block. Use repository-relative paths in inline code unless the user asks for none.
- Use native references: `#123` in this repository, `owner/repo#123` elsewhere; preserve `Fixes`/`Resolves`. Don't wrap issue/PR references in links. Use descriptive links for other external targets.
- Inspect the literal copyable content for identifier/link corruption. Formatting-only reissues keep prior reviewed commits and conclusions and don't imply a new remote review.
- For PR drafts, use [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md); include a summary, test plan, and issue number when applicable.
