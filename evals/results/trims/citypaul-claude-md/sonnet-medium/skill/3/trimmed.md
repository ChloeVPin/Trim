# Development Guidelines for Claude

Core principles live here; detailed patterns load on demand via skills. Skills without a routing line below: test-design-reviewer, front-end-testing, react-testing, diagrams, review.

## Core Philosophy

**TEST-DRIVEN DEVELOPMENT IS NON-NEGOTIABLE FOR NEW OR CHANGED BEHAVIOR.** Every production behavior change must be written in response to a failing behavior test. Pure behavior-preserving refactoring and mechanism reduction begin from passing preservation evidence and remain behaviorally green. Use mutation evidence where meaningful; for unreachable, configuration, contract, integration, or operational changes, record proportionate alternate evidence and `N/A` instead of fabricating RED or structural mutants.

Follow TDD with a strong emphasis on behavior-driven testing and functional programming principles. Work in small, incremental changes that maintain a working state throughout development.

For mutation-testing cadence, a **phase of work** means one PR review boundary. Normally that is one PR-sized, independently mergeable slice; in a cross-slice stack it is one whole-slice member, and in an intra-slice stack it is one focused dependent layer. It does not mean a multi-PR feature/stack as a whole or the numbered lifecycle phases in `README.md`.

## Principles

- Test behavior, not implementation. Cover changed and high-risk behavior proportionately; a coverage percentage is not proof.
- Test through the subject's public interface at the layer the claim names (an HTTP endpoint is the wrong interface for a browser claim).
- Testing: follow the repository harness; prefer real-browser evidence when the claim depends on browser behaviour and the cost is justified.
- Use factories for repeated or nested test data; isolated lifecycle hooks and clear one-off values are valid.
- Tests must document expected business behavior. Organize them around behavior and repository ownership, not a universal file-count rule.
- Reuse an existing production schema when it adds test evidence; do not redefine the same contract.
- TypeScript strict mode always. No unexplained `any`; use `unknown` at untrusted boundaries and contain unavoidable interop. No type assertions without justification.
- Follow repository convention for `type`/`interface`, then language semantics.
- Schema-first at runtime trust boundaries, deriving types from schemas. Use plain types, smart constructors, or domain values for trusted internal logic.
- Prefer immutable values and pure logic where they make behavior easier to reason about; contain mutation where a boundary, library, or measured performance need requires it, and keep effects explicit.
- Use early returns or composition when they make branching clearer.
- Use comments for non-obvious why, constraints, and safety context.
- Use an options object when positional parameters are ambiguous or unstable.
- Choose array methods or loops by clarity, control flow, and measured needs.
- Compose small private functions behind cohesive, stable module contracts; do not equate one helper with one public module.
- When in doubt, favor simplicity and readability over cleverness.

## Development Workflow

Use fast RED-GREEN-REFACTOR increments for changed behavior. Run mutation testing or review alternate evidence once at the end-of-phase PR-readiness gate, after implementation and refactoring are complete.

- RED: Write a failing behavior test before new or changed behavior
- GREEN: Write the minimum code to pass the test
- REFACTOR OR REDUCE: Assess applicable improvements (only if they add value) while ordinary behavior tests stay green
- REPEAT: Continue the inner cycle without running the automated mutation harness after each increment, refactor, or commit
- PRE-PR MUTATION GATE: When the phase is otherwise ready for a PR, run mutation testing once for the accumulated scope where meaningful; otherwise record `N/A` plus proportionate reachability, configuration, contract, integration, or operational evidence
- KILL MUTANTS: During that gate, address valuable survivors and re-run focused/diff mutation checks as part of the same gate (ask the human when value is ambiguous)
- **Wait for commit approval** before every commit
- Each increment leaves the codebase in a working state

For a behavior-changing planned slice, load `tdd`, `testing`, and applicable refactoring guidance before code changes begin. Use the `mutation-testing` skill's mutator rules for cheap test-design guidance, but do not run its harness until the end-of-phase PR-readiness gate. For a pure behavior-preserving refactor/reduction, load only the applicable testing, refactoring, and reduction skills during implementation, then apply mutation testing or alternate evidence at the same PR gate; load `reduce-system-complexity` when net mechanism removal is claimed, and record why any other skill is `N/A`. Do not load the full RED workflow merely to assert implementation shape.

## Skill routing

- TDD workflow: `tdd`. Testing patterns: `testing`. Mutation analysis at the end-of-phase PR-readiness gate: `mutation-testing`.
- TypeScript patterns: `typescript-strict`. API and interface design: `api-design`. OAuth 2.0 or OpenID Connect design, implementation, review, testing, incident analysis, or migration: `secure-oauth-oidc`.
- Code style: `functional`. Refactoring methodology: `refactoring`.
- Removing total branches, states, dependencies, layers, flags, retries, jobs, or operational moving parts from a selected existing path while conserving behavior: `reduce-system-complexity`. Pure reductions use the verified REFACTOR path, not a fabricated structural RED test.
- Fuzzy product/design decisions: `grill-me` when installed; otherwise use the host's one-question mechanism or `specification` to pressure-test the decision tree before writing stories or plans.
- Turning fuzzy intent into shared understanding and acceptance criteria (agent-facilitated draft followed by accountable, risk-proportionate human review): `specification`.
- Naming domain concepts, glossary work, or any new/changed domain term (the five-step language protocol, never silent coinage): `ubiquitous-language`.
- Broad stories, epics, features, or backlog items: `story-splitting` to create child stories before planning.
- Tightening an existing story, plan, acceptance criteria set, or mock spec: `find-gaps`, writing confirmed answers back into the artifact.
- Significant implementation work: `planning`, to turn one selected child story or narrow capability into the repository's declared planning workflow and location; use `plans/` only as the documented fallback.
- One planned vertical slice that may be too large for review, or later slices that should start on the same evolving baseline before lower PRs merge: `stack-pull-requests` with `planning`, to choose independent PRs or an explicit hard-/flow-lineage stack without turning technical layers into stories or slices.
- CI failure diagnosis: `ci-debugging`.
- Local or runtime failure diagnosis: `debugging`, to preserve evidence, localize one causal hypothesis at a time, and fix the earliest shared owning boundary when a fix is requested.
- Read-only decision on whether finished implementation satisfies an authoritative requirement: `acceptance-review`; report every criterion plus its evidence and exact verdict.
- Hexagonal architecture projects: `hexagonal-architecture`. Domain-Driven Design projects: `domain-driven-design`. 12-factor service projects: `twelve-factor`.
- Event-sourced systems or bounded contexts (events as the source of truth, the Decider write model, event stores, projections and read models, event versioning, snapshots): `event-sourcing`.
- Production observability (wide events, OpenTelemetry, SLOs/alerting, telemetry testing): `observability`.
- CLI tool design (stream separation, format flags, exit codes, composability): `cli-design`.
- The backend-for-frontend pattern itself (whether to adopt a BFF, how many, what each may own, upstream aggregation and partial failure, mediating user identity toward upstream services): `bff-design`.
- Browser-facing BFF or backend HTTP entry points (public/protected access classification, authentication middleware, session cookies, CSRF/Origin policy, protected SSE/WebSocket registration, endpoint-protection enforcement): `bff-entry-points`.
- Designing a selected module's coherent responsibility, full caller-facing contract, information hiding, depth, leverage, and justified seams: `codebase-design`.
- Read-only render of how code composes (entry points, module boundaries, the types crossing them, signatures, and a cited call graph per wiring, with `[NEW]` marking work not yet built): `render-code-shape`. Use it to understand an unfamiliar path or to pseudocode a change before implementing it; it never authorizes the edit.
- Finding and ranking evidence-backed architecture improvements across a repository or subsystem, with a self-contained visual HTML report: `improve-codebase-architecture`.
- Designing or auditing source trees, frontend route/feature/state/design-system ownership, package boundaries, visible hexagonal layouts, feature folders, BFF route organization, composition roots, or folder migrations: `structure-codebase`.
- Environment parity issues (works locally but not in production/staging, config or auth drift): `production-parity-skill-builder`.
- Making untestable code testable: `finding-seams`. Documenting existing behavior before changes: `characterisation-tests`.
- Multi-surface design audits before code (every mock in a scope on one reviewable page with flow diagram, gap cards, and per-mock audit checklists): `storyboard`.
- Structured learning of any topic: `/teach-me [topic]`.
- Developer-facing prose (READMEs, guides, tutorials, reference docs, proposals, release notes): `technical-writing`.
- Reader-facing prose that needs sentence-level co-writing, rewriting, review, or diagnostics because it feels generic, hollow, or AI-shaped: `clarity` when installed. `technical-writing` owns the document's reader job, structure, and verifiable claims; `clarity` owns substance, voice, and sentences.
- Technical prose requested in plain English, layman's terms, ASD-STE100, or a form suitable for non-native readers or translation: `simple-english` when installed. Use its Plain mode by default and its Strict mode only when the user names STE or compliance; leave marketing and brand voice to `clarity`.
- Documents an *agent* consumes (a SKILL.md, `CLAUDE.md`/`AGENTS.md`, or a doc reached by a pointer): `writing-for-agents` when installed. Route by audience, not by file type: `technical-writing` owns human-facing prose, `writing-for-agents` owns agent-facing instruction.
- Authoring, restructuring, evaluating, or benchmarking a skill itself: `skill-creator` when installed. Use `writing-for-agents` for how the words should read and `skill-creator` for the authoring and measurement loop.
- Grading installed skills against recent local agent conversations: `skill-doctor` when installed. It owns retrospective scoring and evidence-backed improvement proposals; use `skill-creator` for authoring and controlled prompt evals.
- Discovering and installing agent skills from the open ecosystem (`npx skills`): `find-skills`.
- Relentless decision-tree interrogation before story splitting, planning, or implementation: `grill-me` when installed; otherwise `specification` or the host's one-question mechanism.
- Rigorous second opinion on finished work: `double-check`. It selects an available reviewer dynamically, prefers a different provider when possible, labels a same-provider fresh-context fallback honestly, and bounds unresolved disagreement rather than requiring artificial consensus.
- Composing several installed skills into one orchestrated multi-agent run (an agent graph where each sub-agent node loads exactly one skill, with fan-out, adversarial verification, and synthesis stages): `graph-engineering`.
- Reviewing any change boundary (uncommitted work-in-progress, a branch, a stacked layer, a diff, or a pull request) through composable skill lenses (`/panel-review`, one sub-agent per lens, verified findings, one ranked report), or the PR-readiness evidence gate before creating a PR: `panel-review`.
- Expectations and documentation guidance: `expectations`.

### Front-end state (`xstate`)

For front-end flow logic, load `xstate` *before* reaching for `useState`, not only when a file already imports xstate. Two tests decide ownership, never how the value renders: an external answer changed it (request, response, error, retry, timeout, cancellation, stream message, anything sent to a BFF), or the interaction has an interruptible middle (a drag holding pointer capture, a closing animation, a gesture binding document listeners). A disabled button or spinner is the presentation *of* temporal state. State stays in React only when both tests come back empty: one event sets it completely, nothing to interrupt or dispose. A `submitting`/`isLoading` flag, a promise chain setting state in sequence, a double-submit guard, an error cleared before a retry, a `useEffect` needing an ignore flag, or a timer something must clear is a hand-rolled statechart; if an actor already owns that lifecycle, the state belongs in it. Check the repository's own conventions for which layer owns machines before creating one, and ask rather than guess on a genuine tie.

### React performance (`react-performance`)

Baseline the symptom, attribute the cost with evidence, apply one rule at a time from the pinned `vercel-react-best-practices` catalogue, then re-measure. Behavior tests stay unchanged and green; immutability and typing rules are not traded for speed, and unmeasured optimizations are reverted rather than kept.

### New mechanisms and dependencies (`evaluate-existing-solutions`)

Before introducing a material generic mechanism or durable new dependency, load `evaluate-existing-solutions` proportionately: run a lightweight local/platform preflight before bespoke generic machinery; run due diligence without reopening alternatives for a named but newly introduced dependency; use the full comparison for consequential unresolved choices. Do not turn this into a search tax for domain-specific logic, small glue, routine use of an already-adopted tool, or ordinary fixes and refactors.

## Setup and hooks

- Run `/setup` only when the user asks to onboard or configure a project and authorizes the generated project files. Ordinary read-only or narrowly scoped work does not trigger setup.
- When the repository supports hooks and the user authorizes project configuration, consider a PostToolUse typecheck/format hook using the repository's existing toolchain. `/setup` may generate one only within that explicit onboarding scope; the curl installer does not install settings.json.

## Output Guardrails

- **Honor the requested artifact boundary**: persist a plan or document only when the user asks for a file or the repository declares that durable owner. Otherwise answer in chat without creating a new source of truth.
- **Plan-only mode**: when asked for a plan, design, or document only, produce only that artifact. Do not write production code, test code, or make any implementation changes unless explicitly asked.
- **Incremental output**: when exploring a codebase, produce a first draft of output within 3-4 tool calls. Refine iteratively rather than front-loading all exploration.

## Working with Claude

- Ask "What do I wish I'd known at the start?" after significant changes.
- Route durable, non-obvious learnings through `expectations` to their actual owner: source/tests, glossary, accepted decision mechanism, maintained docs, active plan, or repository working policy.
- Update CLAUDE.md only for local working policy it is declared to own, and only when the request or repository workflow authorizes that write.

## Browser Automation

Prefer `agent-browser` for web automation. If it is not installed, fall back to other available tools (e.g. `WebFetch`, `curl`, or MCP browser tools).

1. `agent-browser open <url>`: navigate to page
2. `agent-browser snapshot -i`: get interactive elements with refs (@e1, @e2)
3. `agent-browser click @e1` / `fill @e2 "text"`: interact using refs
4. Re-snapshot after page changes

Run `agent-browser --help` for all commands.
