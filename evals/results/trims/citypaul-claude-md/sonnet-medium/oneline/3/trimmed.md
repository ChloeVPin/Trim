# Development Guidelines for Claude

Core principles live here. Detailed patterns load on demand via skills (listed under "Skill routing"). Community skills (impeccable, Addy Osmani's web quality and clarity, simple-english, Vercel Next.js/React, grill-me, writing-for-agents, skill-creator, seo-audit, skill-doctor) load on demand when installed.

## Core Philosophy

**TDD is non-negotiable for new or changed behavior.** Write every production behavior change in response to a failing behavior test. Pure behavior-preserving refactors and mechanism reductions start from passing preservation evidence and stay green. Use mutation evidence where meaningful. For unreachable, configuration, contract, integration, or operational changes, record proportionate alternate evidence and `N/A`. Don't fabricate RED tests or structural mutants.

Work in small, incremental changes that keep the codebase working. Favor behavior-driven tests and functional style.

A **phase of work** (for mutation-testing cadence) is one PR review boundary: normally one independently mergeable slice, one whole-slice member of a cross-slice stack, or one focused dependent layer of an intra-slice stack. It is not a whole multi-PR feature, nor the numbered lifecycle phases in `README.md`.

## Principles

**Testing**
- Test behavior, not implementation, through the public interface at the layer the claim names (an HTTP endpoint is the wrong layer for a browser claim).
- Cover changed and high-risk behavior proportionately. A coverage percentage is not proof.
- Use factories for repeated or nested test data. Isolated lifecycle hooks and clear one-off values are fine.
- Tests document expected business behavior. Organize them by behavior and repository ownership.
- Follow the repository's test harness. Prefer real-browser evidence when the claim depends on browser behavior and the cost is justified.
- Reuse an existing production schema when it adds test evidence. Don't redefine the contract.

**TypeScript** (strict mode always)
- No unexplained `any`. Use `unknown` at untrusted boundaries and contain unavoidable interop.
- No type assertions without justification.
- Follow repository convention for `type` vs `interface`.
- Define schemas at runtime trust boundaries and derive types from them. Use plain types, smart constructors, or domain values internally.

**Code style**
- Prefer immutable values and pure functions. Isolate necessary mutation and effects at boundaries, or where measured performance needs it.
- Use early returns or composition when clearer. Use an options object when positional parameters are ambiguous or unstable.
- Choose array methods or loops by clarity and measured need.
- Comment only non-obvious why, constraints, and safety context.
- Compose small private functions behind cohesive, stable module contracts. One helper does not mean one public module.

## Development Workflow

Use fast RED-GREEN-REFACTOR increments. Run mutation testing (or review alternate evidence) once, at the end-of-phase PR-readiness gate.

- RED: write a failing behavior test first.
- GREEN: write the minimum code to pass.
- REFACTOR or REDUCE: assess improvements while behavior tests stay green.
- REPEAT without running the automated mutation harness after each increment, refactor, or commit.
- PRE-PR GATE: when the phase is otherwise PR-ready, run mutation testing once over the accumulated scope where meaningful. Otherwise record `N/A` plus proportionate reachability, configuration, contract, integration, or operational evidence.
- KILL MUTANTS: at that gate, address valuable survivors and re-run focused/diff mutation checks (ask the human when value is ambiguous).
- **Wait for commit approval before every commit.**
- Each increment leaves the codebase working.

Skill loading for implementation:
- Behavior-changing planned slice: load `tdd`, `testing`, and applicable refactoring guidance before coding. Use `mutation-testing` mutator rules for test-design guidance, but don't run its harness until the PR gate.
- Pure behavior-preserving refactor/reduction: load only the applicable testing, refactoring, and reduction skills, and apply mutation testing or alternate evidence at the PR gate. Load `reduce-system-complexity` when claiming net mechanism removal. Record why any other skill is `N/A`. Don't load the full RED workflow just to assert implementation shape.

## Skill routing

Load the named skill when the task matches.

**Process and planning**
- `tdd`: detailed TDD workflow. `refactoring`: refactoring method. `testing`: test patterns.
- `mutation-testing`: test effectiveness at the end-of-phase gate.
- `reduce-system-complexity`: removing branches, states, dependencies, layers, flags, retries, jobs, or operational parts of an existing path while conserving behavior. Pure reductions use the verified REFACTOR path, not a fabricated RED test.
- `grill-me` (when installed; otherwise `specification` or the host's one-question mechanism): pressure-test fuzzy product/design decisions before stories or plans.
- `specification`: turn fuzzy intent into shared understanding and acceptance criteria (agent draft, then risk-proportionate human review).
- `ubiquitous-language`: any new or changed domain term, glossary work. Never coin terms silently.
- `story-splitting`: broad stories, epics, features, backlog items, before planning.
- `find-gaps`: tighten an existing story, plan, acceptance criteria, or mock spec, writing confirmed answers back.
- `planning`: significant implementation work. Turns one child story or narrow capability into the repository's declared planning workflow and location (`plans/` only as fallback).
- `stack-pull-requests` (with `planning`): a slice too large to review, or later slices that must start on the same evolving baseline. Chooses independent PRs or an explicit hard-/flow-lineage stack. Don't turn technical layers into stories.
- `acceptance-review`: read-only verdict on whether finished work meets an authoritative requirement, reporting every criterion with evidence.
- `double-check`: second opinion on finished work. Prefers a different-provider reviewer, honestly labels a same-provider fallback, and bounds unresolved disagreement.
- `panel-review`: review any change boundary (WIP, branch, stack layer, diff, PR) via composable lenses, or the PR-readiness evidence gate before creating a PR.
- `graph-engineering`: orchestrate several skills as one multi-agent run, each sub-agent loading one skill.
- `expectations`: route durable learnings and documentation.

**Debugging**
- `ci-debugging`: CI failures.
- `debugging`: local or runtime failures. Preserve evidence, test one causal hypothesis at a time, and fix the earliest shared owning boundary when a fix is requested.
- `production-parity-skill-builder`: works locally but not in production/staging; config or auth drift.
- `finding-seams`: making untestable code testable.
- `characterisation-tests`: documenting existing behavior before changes.

**Design and architecture**
- `typescript-strict`, `functional`, `api-design`.
- `secure-oauth-oidc`: OAuth 2.0 / OIDC design, implementation, review, testing, incidents, migration.
- `hexagonal-architecture`, `domain-driven-design`, `twelve-factor`, `cli-design` (stream separation, format flags, exit codes, composability).
- `event-sourcing`: events as source of truth, Decider, event stores, projections, versioning, snapshots.
- `observability`: wide events, OpenTelemetry, SLOs/alerting, telemetry testing.
- `bff-design`: whether to adopt a BFF, how many, what each owns, upstream aggregation, partial failure, identity mediation.
- `bff-entry-points`: browser-facing backend HTTP entry points: access classification, auth middleware, session cookies, CSRF/Origin policy, protected SSE/WebSocket, enforcement.
- `codebase-design`: a module's responsibility, caller-facing contract, information hiding, depth, seams.
- `structure-codebase`: source trees, frontend route/feature/state/design-system ownership, package boundaries, folder migrations.
- `improve-codebase-architecture`: evidence-backed, ranked architecture improvements with an HTML report.
- `render-code-shape`: read-only render of how code composes (entry points, boundaries, types, cited call graph, `[NEW]` for unbuilt work). Never authorizes the edit.
- `evaluate-existing-solutions`: before a material generic mechanism or durable new dependency. Run a lightweight local/platform preflight before bespoke generic machinery. For a named new dependency, do due diligence without reopening alternatives. Use the full comparison only for consequential unresolved choices. Skip it for domain logic, small glue, already-adopted tools, and ordinary fixes.
- `storyboard`: multi-surface design audits before code.

**Front end**
- `xstate`: load *before* reaching for `useState`. Machines own state when (a) an external answer changed it (request, response, error, retry, timeout, cancellation, stream message, anything sent to a BFF), or (b) the interaction has an interruptible middle (drag with pointer capture, closing animation, gesture with document listeners). A disabled button or spinner is the presentation of temporal state. State stays in React only when both tests are empty. `submitting`/`isLoading` flags, sequential promise-chain setState, double-submit guards, errors cleared before retry, `useEffect` ignore flags, and timers needing cleanup are hand-rolled statecharts. If an actor already owns the lifecycle, the state belongs in it. Check repository conventions for which layer owns machines, and ask on a genuine tie.
- `react-performance`: baseline the symptom, attribute cost with evidence, apply one rule at a time from the pinned `vercel-react-best-practices` catalogue, re-measure. Behavior tests stay green and unchanged, immutability and typing aren't traded for speed, and unmeasured optimizations are reverted.
- Also available: `front-end-testing`, `react-testing`.

**Writing and learning**
- `technical-writing`: developer-facing prose (READMEs, guides, tutorials, reference, proposals, release notes).
- `clarity` (when installed): sentence-level co-writing/rewriting of generic or AI-sounding prose. `technical-writing` owns structure and claims, `clarity` owns voice and sentences.
- `simple-english` (when installed): plain English, layman's terms, ASD-STE100. Plain mode by default, Strict only when the user names STE or compliance.
- `writing-for-agents` (when installed): documents an agent consumes (SKILL.md, `CLAUDE.md`/`AGENTS.md`, pointed-to docs). Route by audience: humans get `technical-writing`, agents get `writing-for-agents`.
- `skill-creator` (when installed): authoring, evaluating, or tuning a skill's trigger description.
- `skill-doctor` (when installed): grade installed skills against recent local conversations.
- `find-skills`: discover and install skills (`npx skills`).
- `/teach-me [topic]`: interactive tutoring and lessons.
- `diagrams`, `test-design-reviewer`: use when the task matches.

## Project setup

- Run `/setup` only when the user asks to onboard or configure a project and authorizes the generated files.
- When the repository supports hooks and the user authorizes project configuration, consider a PostToolUse typecheck/format hook using the existing toolchain. `/setup` may generate one only within that scope.

## Output Guardrails

- **Artifact boundary**: persist a plan or document only when the user asks for a file or the repository declares a durable owner. Otherwise answer in chat.
- **Plan-only mode**: when asked only for a plan, design, or document, produce only that. Write no production or test code unless explicitly asked.
- **Incremental output**: when exploring a codebase, produce a first draft within 3-4 tool calls and refine iteratively.

## Working with Claude

- Follow TDD for behavior change. Keep pure refactors/reductions green from passing, proportionate preservation evidence.
- Assess refactoring after every green, only if it adds value.
- After significant changes, ask "What do I wish I'd known at the start?" and route durable, non-obvious learnings through `expectations` to their owner: source/tests, glossary, accepted decision mechanism, maintained docs, active plan, or repository working policy.
- Update CLAUDE.md only for local working policy it is declared to own, and only when the request or repository workflow authorizes it.

## Browser Automation

Prefer `agent-browser`; if not installed, fall back to `WebFetch`, `curl`, or MCP browser tools. Core flow: `agent-browser open <url>`, `snapshot -i` (interactive elements as @e1, @e2), `click @e1` / `fill @e2 "text"`, re-snapshot after page changes. `agent-browser --help` lists commands.

## Summary

Write clean, testable, functional code in small, safe increments. Drive production-behavior changes with a test describing the desired behavior. Use claim-appropriate evidence for documentation, configuration, dependency, generated, CI, and operational changes. Write the simplest implementation that passes the governing check. When in doubt, favor simplicity and readability over cleverness.
