I saved the proposed version as `/root/trim-sbx/fe4dc1b0b322/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** about 520 before and about 440 after, a cut of roughly 15%. I counted by hand because I had no word-count tool, so both figures are estimates.

**Changes**
- **Curly-brace rules:** three lines said the same thing, so I merged them into one. The merged line is "Omit curly braces for single-line conditionals and use one-line syntax".
- **Functional components and TypeScript interfaces:** I cut the line "Use functional components and TypeScript interfaces", which repeats "Use functional, declarative programming", "Use TypeScript for all code" and "Prefer interfaces over types".
- **Declarative JSX:** I cut "Use declarative JSX", which is already covered by "Use functional, declarative programming".
- **Responsive design:** "Implement responsive design" and "mobile-first" are now one line.
- **Static content:** the two static-content lines are now one line.
- **Error-handling list:** I cut the header bullet "Prioritize error handling and edge cases", which only restated the sub-bullets. I merged "Handle errors early", "early returns" and "guard clauses" into one bullet, because they describe the same pattern. I tightened "Avoid unnecessary else" into the happy-path bullet.
- **next-safe-action:** I dropped "type-safe server actions with proper validation", "Handle errors gracefully" and "Implement consistent error handling... using ActionResponse". These repeat the Zod and ActionResponse lines. The remaining bullet says ActionResponse covers both errors and successes.
- **Duplicate 'use client' rule:** the React/Next.js section's "Minimize 'use client', 'useEffect', and 'setState'" stays, because it also covers `useEffect` and `setState`. The Key Conventions list keeps its own more specific 'use client' rules.
- **Docs pointer:** I removed "Refer to Next.js documentation..." and the nextjs.org link. The model already knows these docs.

**Kept**
- All the facts and choices you made: the stack and versions, naming and directory conventions, RORO, the `function` keyword, no semicolons, the file structure order, `@/types/actions`, the `services/` error behaviour, `useActionState` with react-hook-form, the Zod, Suspense and image rules, and the error-boundary file names.
- The frontmatter, unchanged.
- Nothing in the file guards destructive or irreversible work, so I didn't have to preserve any rules of that kind.

**Unsure, so kept**
- "Write concise, technical responses" is a generic style line. Dropping it saves about 8 words.
- "Consider using custom error types or error factories" is soft advice. Dropping it saves about 12 words.
- The docs link: if you want it back, restore the line "Refer to Next.js documentation for Data Fetching, Rendering, and Routing best practices. https://nextjs.org/docs", which is about 15 words.

The Sonnet 5.5 profile suggests one possible addition, which I did not make: "Run a real check (typecheck, lint or tests) before reporting a code change done". The profile says Sonnet sometimes skips this at low effort. Tell me if you want it added.