# Development Guidelines for Claude

Core principles live here. Detailed patterns load on demand via skills (listed by trigger below). External skills (impeccable, Addy Osmani web quality/clarity, simple-english, Vercel Next.js/React, grill-me, writing-for-agents, skill-creator, seo-audit, skill-doctor) load only when installed.

## Core Philosophy

**TDD is non-negotiable for new or changed behavior.** Every production behavior change is written in response to a failing behavior test. Pure behavior-preserving refactors and mechanism reductions start from passing preservation evidence and stay green. Work in small increments that keep the codebase working.

Use mutation evidence where meaningful. For unreachable, configuration, contract, integration, or operational changes, record proportionate alternate evidence and `N/A` rather than fabricating a RED test or structural mutants.

A **phase of work** (for mutation-testing cadence) is one PR review boundary: normally one independently mergeable PR-sized slice; in a cross-slice stack, one whole-slice member; in an intra-slice stack, one focused dependent layer. It is not a whole multi-PR feature or the numbered lifecycle phases in `README.md`.

## Principles

**Testing**
- Test behavior, not implementation, through the public interface at the layer the claim names (an HTTP endpoint is the wrong interface for a browser claim).
- Cover changed and high-risk behavior proportionately; a coverage percentage is not proof.
- Follow the repository harness. Prefer real-browser evidence when the claim depends on browser behavior and the cost is justified.
- Use factories for repeated or nested test data; isolated lifecycle hooks and clear one-off values are fine.
- Tests document expected business behavior. Organize by behavior and repository ownership, not a universal file-count rule.
- Reuse an existing production schema when it adds test evidence; don't redefine the contract.
- Skill: `testing`.

**TypeScript**
- Strict mode always. Schema-first at runtime trust boundaries (derive types from schemas); plain types, smart constructors, or domain values for trusted internal logic.
- No unexplained `any`; use `unknown` at untrusted boundaries and contain unavoidable interop. No unjustified type assertions.
- Follow repository convention for `type`/`interface`, then language semantics.
- Skills: `typescript-strict`, `api-design`; `secure-oauth-oidc` for any OAuth 2.0/OIDC design, implementation, review, testing, incident analysis, or migration.

**Code style**
- Prefer immutable values and pure logic; contain mutation where a boundary, library, or measured performance need requires it. Keep effects explicit.
- Early returns or composition when clearer; options object when positional parameters are ambiguous or unstable; array methods or loops by clarity and measured need.
- Comments explain non-obvious why, constraints, and safety context.
- Compose small private functions behind cohesive, stable module contracts; one helper is not one public module.
- Skill: `functional`.

## Development Workflow

Use fast RED-GREEN-REFACTOR increments for changed behavior. Run mutation testing (or review alternate evidence) once, at the end-of-phase PR-readiness gate.

- RED: failing behavior test first.
- GREEN: minimum code to pass.
- REFACTOR OR REDUCE: assess improvements while ordinary behavior tests stay green. Skip if it adds no value.
- REPEAT without running the automated mutation harness after each increment, refactor, or commit.
- PRE-PR MUTATION GATE: when the phase is otherwise PR-ready, run mutation testing once over the accumulated scope where meaningful; otherwise record `N/A` plus proportionate evidence. Address valuable survivors and re-run focused/diff checks within the same gate; ask the human when value is ambiguous.
- **Wait for commit approval before every commit.**
- Every increment leaves the codebase working.

**Skill loading for implementation**
- Behavior-changing planned slice: load `tdd`, `testing`, and applicable refactoring guidance before code changes. Use `mutation-testing` mutator rules for cheap test-design guidance, but don't run its harness until the PR gate.
- Pure behavior-preserving refactor/reduction: load only applicable testing, refactoring, and reduction skills; apply mutation or alternate evidence at the PR gate; record why any other skill is `N/A`. Don't load the full RED workflow merely to assert implementation shape.

## Skill Triggers

**Process and planning**
- `tdd`: detailed TDD workflow.
- `refactoring`: refactoring methodology.
- `reduce-system-complexity`: removing branches, states, dependencies, layers, flags, retries, jobs, or operational parts from an existing path while conserving behavior. Pure reductions use the verified REFACTOR path, not a fabricated RED test.
- `grill-me` (if installed; otherwise `specification` or the host's one-question mechanism): pressure-test fuzzy product/design decisions before stories or plans.
- `specification`: turn fuzzy intent into shared understanding and acceptance criteria (agent draft, then risk-proportionate human review).
- `ubiquitous-language`: naming domain concepts, glossary work, any new/changed domain term (never coin silently).
- `story-splitting`: broad stories, epics, features, backlog items, before planning.
- `find-gaps`: tighten an existing story, plan, acceptance criteria, or mock spec; adversarial review one question at a time, with answers written back to the source.
- `planning`: significant implementation work; turns one child story or narrow capability into the repository's declared planning workflow and location (`plans/` only as fallback).
- `stack-pull-requests` (with `planning`): a slice may be too large to review, or later slices need to start on an evolving baseline; choose independent PRs or an explicit hard-/flow-lineage stack without turning technical layers into stories.
- `acceptance-review`: read-only decision on whether finished work satisfies an authoritative requirement; report every criterion with evidence and exact verdict.
- `panel-review`: review any change boundary (WIP, branch, stacked layer, diff, PR) via composable lenses, or the PR-readiness evidence gate before creating a PR.
- `double-check`: rigorous second opinion on finished work; picks an available reviewer dynamically, prefers a different provider, honestly labels a same-provider fallback, and bounds unresolved disagreement.
- `graph-engineering`: orchestrate several skills as a multi-agent graph (one skill per sub-agent node, fan-out, adversarial verification, synthesis).
- `expectations`: durable documentation and learnings.
- `evaluate-existing-solutions`: before a material generic mechanism or durable new dependency. Be proportionate: lightweight local/platform preflight before bespoke generic machinery; due diligence only for a named new dependency; full comparison for consequential unresolved choices. Not for domain-specific logic, small glue, already-adopted tools, or ordinary fixes/refactors.

**Diagnosis**
- `ci-debugging`: CI failures.
- `debugging`: local/runtime failures; preserve evidence, test one causal hypothesis at a time, fix the earliest shared owning boundary when a fix is requested.
- `production-parity-skill-builder`: works locally but not in production/staging; config or auth drift.
- `finding-seams`: make untestable code testable.
- `characterisation-tests`: document existing behavior before changing it.

**Architecture and design**
- `hexagonal-architecture`, `domain-driven-design`, `twelve-factor`: projects using those styles.
- `event-sourcing`: events as source of truth, Decider write model, event stores, projections/read models, versioning, snapshots.
- `observability`: wide events, OpenTelemetry, SLOs/alerting, telemetry testing.
- `cli-design`: stream separation, format flags, exit codes, composability.
- `bff-design`: whether to adopt a BFF, how many, what each owns, upstream aggregation and partial failure, mediating user identity upstream.
- `bff-entry-points`: browser-facing BFF/backend HTTP entry points: access classification, auth middleware, session cookies, CSRF/Origin policy, protected SSE/WebSocket, endpoint-protection enforcement.
- `codebase-design`: a module's responsibility, caller-facing contract, information hiding, depth, leverage, justified seams.
- `structure-codebase`: source trees, frontend route/feature/state/design-system ownership, package boundaries, folder layouts, composition roots, migrations.
- `improve-codebase-architecture`: find and rank evidence-backed architecture improvements, with a self-contained HTML report.
- `render-code-shape`: read-only render of how code composes (entry points, boundaries, types, signatures, cited call graph, `[NEW]` for unbuilt work). For understanding unfamiliar paths or pseudocoding a change; never authorizes the edit.
- `storyboard`: multi-surface design audits before code.

**Front end**
- `xstate`: load *before* reaching for `useState`, not only when xstate is already imported. Two tests decide ownership, regardless of how the value renders: (1) an external answer changed it (request, response, error, retry, timeout, cancellation, stream message, anything sent to a BFF); (2) the interaction has an interruptible middle (drag with pointer capture, closing animation, gesture with document listeners). A disabled button or spinner is the presentation *of* temporal state. State stays in React only when both tests are empty: one event sets it completely, nothing to interrupt or dispose. A `submitting`/`isLoading` flag, sequential promise-chain state, double-submit guard, error cleared before retry, `useEffect` needing an ignore flag, or timer something must clear is a hand-rolled statechart; if an actor already owns that lifecycle, the state belongs there. Check repository conventions for which layer owns machines before creating one; ask on a genuine tie.
- `react-performance`: baseline the symptom, attribute cost with evidence, apply one rule at a time from the pinned `vercel-react-best-practices` catalogue, re-measure. Behavior tests stay unchanged and green; don't trade immutability or typing for speed; revert unmeasured optimizations.
- Also available: `front-end-testing`, `react-testing`, `render-code-shape`.

**Writing and learning**
- `technical-writing`: developer-facing prose (READMEs, guides, tutorials, reference, proposals, release notes). Owns reader job, structure, verifiable claims.
- `clarity` (if installed): sentence-level co-writing/rewriting of generic, hollow, or AI-shaped prose. Owns substance, voice, sentences.
- `simple-english` (if installed): plain English, layman's terms, ASD-STE100, or translation-friendly technical prose. Plain mode by default; Strict only when the user names STE or compliance. Marketing/brand voice goes to `clarity`.
- `writing-for-agents` (if installed): documents an agent consumes (SKILL.md, CLAUDE.md/AGENTS.md, pointer targets). Route by audience: humans to `technical-writing`, agents to `writing-for-agents`.
- `skill-creator` (if installed): author, restructure, evaluate, or benchmark a skill, including trigger-description tuning.
- `skill-doctor` (if installed): grade installed skills against recent local conversations; retrospective scoring and improvement proposals.
- `find-skills`: discover and install skills (`npx skills`).
- `diagrams`, `teach-me` (`/teach-me [topic]`): diagrams and structured learning.

## Output Guardrails

- **Artifact boundary**: persist a plan or document only when the user asks for a file or the repository declares a durable owner; otherwise answer in chat.
- **Plan-only mode**: when asked for a plan, design, or document only, produce only that artifact. No production or test code or other implementation changes unless explicitly asked.
- **Incremental output**: when exploring a codebase, produce a first draft within 3-4 tool calls and refine iteratively.

## Working with Claude

- Follow TDD for behavior change; keep pure refactors/reductions green from passing, proportionate preservation evidence.
- After significant changes, ask "What do I wish I'd known at the start?" and route durable, non-obvious learnings (via `expectations`) to their actual owner: source/tests, glossary, accepted decision mechanism, maintained docs, active plan, or repository working policy.
- Update CLAUDE.md only for local working policy it is declared to own, and only when the request or repository workflow authorizes the write.

## Project Setup

- Run `/setup` only when the user asks to onboard or configure a project and authorizes the generated files. Ordinary or narrowly scoped work doesn't trigger setup.
- When hooks are supported and the user authorizes project configuration, consider a PostToolUse typecheck/format hook using the existing toolchain. `/setup` may generate one only within that scope.

## Browser Automation

Prefer `agent-browser` (`open <url>`, `snapshot -i`, `click @e1` / `fill @e2 "text"`, re-snapshot after page changes; `--help` for more). If not installed, fall back to `WebFetch`, `curl`, or MCP browser tools.

When in doubt, favor simplicity and readability over cleverness. For non-behavior changes (docs, config, dependencies, generated code, CI, operations), use claim-appropriate evidence.
