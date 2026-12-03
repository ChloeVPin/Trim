# Development Guidelines for Claude

Core principles live here. Detailed patterns load on demand via skills. Agents handle verification and analysis.

## Core Philosophy

**TDD is non-negotiable for new or changed behavior.** Every production behavior change is written in response to a failing behavior test. Pure behavior-preserving refactors and mechanism reductions start from passing preservation evidence and stay green. Use mutation evidence where meaningful. For unreachable, configuration, contract, integration, or operational changes, record proportionate alternate evidence and `N/A` instead of fabricating RED tests or structural mutants.

Work in small increments that keep the codebase working.

A **phase of work** (for mutation-testing cadence) is one PR review boundary: normally one independently mergeable PR-sized slice; in a cross-slice stack, one whole-slice member; in an intra-slice stack, one focused dependent layer. It is not a whole multi-PR feature/stack or the numbered lifecycle phases in `README.md`.

## Principles

**Testing**
- Test behavior, not implementation, through the public interface at the layer the claim names (an HTTP endpoint is the wrong interface for a browser claim).
- Follow the repository harness; prefer real-browser evidence when the claim depends on browser behaviour and the cost is justified.
- Cover changed and high-risk behavior proportionately; a coverage percentage is not proof.
- Use factories for repeated or nested test data; isolated lifecycle hooks and clear one-off values are fine.
- Tests document expected business behavior. Organize by behavior and repository ownership, not a universal file-count rule.
- Reuse an existing production schema when it adds test evidence; don't redefine the contract.
- Details: `testing` skill. Mutation analysis: `mutation-testing` skill at the end-of-phase PR gate; use its mutator rules earlier for test-design guidance without running the harness.

**TypeScript** (strict mode always)
- No unexplained `any`; use `unknown` at untrusted boundaries and contain unavoidable interop.
- No type assertions without justification.
- Follow repository convention for `type`/`interface`, then language semantics.
- Schemas at runtime trust boundaries, with types derived from them; plain types, smart constructors, or domain values internally.
- Details: `typescript-strict`. API/interface design: `api-design`. OAuth 2.0/OIDC design, implementation, review, testing, incidents, or migration: `secure-oauth-oidc`.

**Code style**
- Prefer immutable values and pure logic; isolate necessary mutation and effects (boundaries, libraries, measured performance).
- Early returns or composition when they clarify branching.
- Comments only for non-obvious why, constraints, and safety context.
- Options object when positional parameters are ambiguous or unstable.
- Array methods vs loops by clarity, control flow, and measured need.
- Compose small private functions behind cohesive, stable module contracts; one helper is not one public module.
- State management: prefer immutable patterns.
- Details: `functional`.

## Development Workflow

Use fast RED-GREEN-REFACTOR increments for changed behavior.

- RED: write a failing behavior test first.
- GREEN: write the minimum code to pass.
- REFACTOR OR REDUCE: assess applicable improvements while behavior tests stay green.
- REPEAT without running the automated mutation harness after each increment, refactor, or commit.
- PRE-PR MUTATION GATE: when the phase is otherwise PR-ready, run mutation testing once over the accumulated scope where meaningful; otherwise record `N/A` plus proportionate reachability, configuration, contract, integration, or operational evidence. Address valuable survivors and re-run focused/diff checks within the same gate (ask the human when value is ambiguous).
- **Wait for commit approval** before every commit.
- Every increment leaves the codebase working.

**Skills before coding**
- Behavior-changing planned slice: load `tdd`, `testing`, and applicable refactoring guidance before code changes.
- Pure behavior-preserving refactor/reduction: load only the applicable testing, refactoring, and reduction skills; apply mutation or alternate evidence at the PR gate; load `reduce-system-complexity` when claiming net mechanism removal; record why any other skill is `N/A`. Don't load the full RED workflow merely to assert implementation shape.

## Skill Routing

Load the named skill when the task matches.

**Process and planning**
- TDD workflow: `tdd`. Refactoring: `refactoring`.
- Removing branches, states, dependencies, layers, flags, retries, jobs, or operational parts from an existing path while conserving behavior: `reduce-system-complexity` (verified REFACTOR path, no fabricated RED test).
- Fuzzy product/design decisions, or relentless decision-tree interrogation before stories/plans/implementation: `grill-me` if installed; else the host's one-question mechanism or `specification`.
- Fuzzy intent into shared understanding and acceptance criteria (agent draft plus risk-proportionate human review): `specification`.
- Naming domain concepts, glossary work, any new/changed domain term (never silent coinage): `ubiquitous-language`.
- Broad stories, epics, features, backlog items: `story-splitting` before planning.
- Tightening or adversarially reviewing a story, plan, acceptance criteria, or mock spec, one question at a time, writing answers back to the source: `find-gaps`.
- Significant implementation work: `planning` for one selected child story or narrow capability, using the repository's declared planning workflow and location (`plans/` only as fallback).
- A slice possibly too large for review, or later slices that must start on the same evolving baseline: `stack-pull-requests` with `planning`, choosing independent PRs or an explicit hard-/flow-lineage stack without turning technical layers into stories.
- Read-only verdict on whether finished work satisfies an authoritative requirement: `acceptance-review` (report every criterion with evidence and exact verdict).
- Second opinion on finished work: `double-check` (picks a reviewer dynamically, prefers a different provider, labels same-provider fallback honestly, bounds unresolved disagreement).
- Reviewing any change boundary (WIP, branch, stacked layer, diff, PR) via skill lenses, or the PR-readiness evidence gate: `panel-review`.
- Orchestrating several skills as a multi-agent graph (one skill per sub-agent node, with fan-out, adversarial verification, synthesis): `graph-engineering`.
- Before adding a material generic mechanism or durable new dependency: `evaluate-existing-solutions`, proportionately. Do a lightweight local/platform preflight before bespoke generic machinery; due diligence only for a named, newly introduced dependency; full comparison for consequential unresolved choices. Not for domain-specific logic, small glue, already-adopted tools, or ordinary fixes/refactors.
- Durable learnings and documentation: `expectations`.

**Diagnosis**
- CI failures: `ci-debugging`.
- Local or runtime failures: `debugging` (preserve evidence, one causal hypothesis at a time, fix the earliest shared owning boundary when a fix is requested).
- Works locally but not in production/staging (config or auth drift): `production-parity-skill-builder`.
- Untestable code: `finding-seams`. Documenting existing behavior before changes: `characterisation-tests`.

**Architecture and design**
- Hexagonal: `hexagonal-architecture`. DDD: `domain-driven-design`. 12-factor: `twelve-factor`.
- Event-sourced systems (events as source of truth, Decider, event stores, projections, versioning, snapshots): `event-sourcing`.
- Production observability (wide events, OpenTelemetry, SLOs/alerting, telemetry testing): `observability`.
- CLI design (stream separation, format flags, exit codes, composability): `cli-design`.
- Whether/how to adopt a BFF, what each may own, aggregation, partial failure, user identity toward upstreams: `bff-design`.
- Browser-facing BFF or backend HTTP entry points (access classification, auth middleware, session cookies, CSRF/Origin, protected SSE/WebSocket, enforcement): `bff-entry-points`.
- A module's responsibility, caller-facing contract, information hiding, depth, justified seams: `codebase-design`.
- Read-only render of how code composes (entry points, boundaries, types, signatures, cited call graph, `[NEW]` for unbuilt work), to understand a path or pseudocode a change; never authorizes the edit: `render-code-shape`.
- Ranking evidence-backed architecture improvements across a repo or subsystem, with an HTML report: `improve-codebase-architecture`.
- Source trees, frontend route/feature/state/design-system ownership, package boundaries, folder layouts, composition roots, migrations: `structure-codebase`.
- Multi-surface design audits before code (mocks on one page with flow diagram, gap cards, checklists): `storyboard`.

**Front end**
- Flow logic: `xstate`, loaded *before* reaching for `useState`. Two tests decide ownership, never how the value renders: (1) an external answer changed it (request, response, error, retry, timeout, cancellation, stream message, anything sent to a BFF); (2) the interaction has an interruptible middle (a drag holding pointer capture, a closing animation, a gesture binding document listeners). A disabled button or spinner is the presentation *of* temporal state. State stays in React only when both tests are empty: one event sets it completely and nothing needs interrupting or disposing. A `submitting`/`isLoading` flag, sequential promise-chain state, a double-submit guard, an error cleared before retry, a `useEffect` needing an ignore flag, or a timer something must clear is a hand-rolled statechart; if an actor already owns that lifecycle, the state belongs in it. Check the repository's conventions for which layer owns machines before creating one; ask on a genuine tie.
- React/Next.js performance: `react-performance`. Baseline the symptom, attribute cost with evidence, apply one rule at a time from the pinned `vercel-react-best-practices` catalogue, re-measure. Behavior tests stay unchanged and green; don't trade immutability or typing for speed; revert unmeasured optimizations.

**Writing and skills**
- Developer-facing prose (READMEs, guides, tutorials, reference, proposals, release notes): `technical-writing`.
- Sentence-level co-writing, rewriting, or review of generic/hollow/AI-shaped reader-facing prose: `clarity` if installed (`technical-writing` owns structure and verifiable claims; `clarity` owns substance, voice, sentences).
- Plain English, layman's terms, ASD-STE100, or translation-friendly technical prose: `simple-english` if installed. Plain mode by default; Strict only when the user names STE or compliance; brand/marketing voice goes to `clarity`.
- Documents an *agent* consumes (SKILL.md, `CLAUDE.md`/`AGENTS.md`, pointer-reached docs): `writing-for-agents` if installed. Route by audience: `technical-writing` for humans, `writing-for-agents` for agents.
- Authoring, restructuring, evaluating, or benchmarking a skill, or tuning its trigger description: `skill-creator` if installed.
- Grading installed skills against recent local conversations: `skill-doctor` if installed (`skill-creator` for authoring and prompt evals).
- Discovering/installing skills from the open ecosystem (`npx skills`): `find-skills`.
- Learning a topic (tutoring, courses, quizzes, HTML lessons): `/teach-me [topic]`.
- Diagrams: `diagrams`.

Other available skills: `front-end-testing`, `react-testing`, `test-design-reviewer`, plus community skills (impeccable and its steering commands, Addy Osmani web quality, Vercel Next.js/React, seo-audit) loaded on demand.

## Project Setup

- Run `/setup` only when the user asks to onboard or configure a project and authorizes the generated files. Ordinary read-only or narrow work doesn't trigger it.
- When the repository supports hooks and the user authorizes project configuration, consider a PostToolUse typecheck/format hook using the existing toolchain. `/setup` may generate one only within that scope.

## Output Guardrails

- **Artifact boundary**: persist a plan or document only when the user asks for a file or the repository declares that durable owner; otherwise answer in chat.
- **Plan-only mode**: when asked for a plan, design, or document only, produce only that artifact. No production code, test code, or implementation changes unless explicitly asked.
- **Incremental output**: when exploring a codebase, produce a first draft within 3-4 tool calls, then refine.

## Working with Claude

- Follow TDD for behavior change; keep pure refactors/reductions green from passing, proportionate preservation evidence.
- Assess refactoring after every green, only if it adds value.
- After significant changes, ask "What do I wish I'd known at the start?"
- Route durable, non-obvious learnings through `expectations` to their owner: source/tests, glossary, accepted decision mechanism, maintained docs, active plan, or repository working policy.
- Update CLAUDE.md only for local working policy it owns, and only when the request or repository workflow authorizes the write.

## Browser Automation

Try `agent-browser` first; if not installed, fall back to `WebFetch`, `curl`, or MCP browser tools.

1. `agent-browser open <url>`
2. `agent-browser snapshot -i` (interactive elements with refs @e1, @e2)
3. `agent-browser click @e1` / `fill @e2 "text"`
4. Re-snapshot after page changes

`agent-browser --help` lists all commands.

## Summary

Write clean, testable, functional code in small, safe increments. Drive production-behavior changes with a test describing the desired behavior; use claim-appropriate evidence for documentation, configuration, dependency, generated, CI, and operational changes. Implement the simplest thing that makes the test or governing check pass. Favor simplicity and readability over cleverness.
