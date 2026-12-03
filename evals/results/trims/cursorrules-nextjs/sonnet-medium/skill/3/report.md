I saved the proposed version as `/root/trim-sbx/fc0254124715/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** about 520 before and about 400 after, a cut of roughly 23%. I had no word-count tool, so both figures are estimates.

**What I cut or merged, and why**
- **Curly-brace rules:** three lines said nearly the same thing (omit braces, single-line statements, one-line syntax). They are now one line.
- **`'use client'` guidance:** it appeared three times (React section and Key Conventions). I kept the specific rule once in Key Conventions and kept the general "Minimize" line in React/Next.js.
- **Error-handling sub-bullets:** early handling, early returns, guard clauses, happy path last and avoiding `else` overlapped. They are now one line with the same instructions.
- **Generic lines the model does without:**
  - "Prefer iteration and modularization over duplication"
  - "Use declarative JSX"
  - "Use functional components and TypeScript interfaces" (already covered by the principles and TypeScript lines)
  - "Handle errors gracefully"
  - "Proper validation" in the `next-safe-action` block
  - "Refer to Next.js documentation" and the URL
- **Mobile-first line:** merged into the responsive-design line.
- **`next-safe-action` sub-bullets:** four restated the same thing (use the action function, return `ActionResponse`, consistent handling). They are now three lines.

**What I kept**
- **Project-specific choices:** the stack list, RORO, `function` for components, no semicolons, interfaces over types, maps instead of enums, the file structure order, directory naming, Zod, `useActionState`, `next-safe-action`, and the `ActionResponse` import path. The model can't guess these.
- **Services rule:** the `services/` rule on user-friendly errors for tanStackQuery.
- **Image rules:** WebP, size data and lazy loading.
- **Error boundary files:** `error.tsx` and `global-error.tsx`.
- **Frontmatter:** unchanged.
- **Safety rules:** this file has no rules about deleting, sending, publishing or similar. So nothing in the protected category was touched.

**Flagged, your call**
- **Unused stack entries:** Solidity, Vite, Viem v2 and Wagmi v2 are in the expert line, but no rule uses them. If they're unused, dropping them saves about 8 words. I left them because they may be intentional context.
- **Frontmatter mismatch:** the description says "Next.js with React and TypeScript", while the body mentions Solidity. This looks like a leftover from copying.
- **"Consider using custom error types…":** this is soft advice and I kept it. Dropping it saves about 12 words.
- **Web Vitals:** "Prioritize Web Vitals (LCP, CLS, FID)" is probably what the model does anyway. Dropping it saves about 6 words. FID is also deprecated in favor of INP.

**Suggested addition (not applied):** Sonnet 5.5 sometimes skips verification at low effort. If you use this for code changes, consider adding "Run the type checker and tests before reporting a change done."