**Target model:** claude-sonnet-5-5. You named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Word counts:** about 515 before and about 400 after, roughly 22% shorter. I had no counting tool, so both figures are estimates. I saved the result as `/root/trim-sbx/82666a6dc9f0/trimmed.md`. `instructions.md` is unchanged.

**What I cut or merged**
- **Conditional braces:** three lines said the same thing (omit braces, single-line statements, one-line syntax). They are now one line.
- **Error-handling list:** seven bullets overlapped. Early handling, early returns, guard clauses, "avoid else / use if-return" and "happy path last" now sit in one bullet.
- **Optional advice:** I dropped "Consider using custom error types or error factories". It's a suggestion, not a rule, and the model would decide the same way without it.
- **Repeated React lines:** I dropped "Use functional components and TypeScript interfaces" because the principles and the TypeScript section already say it. I also dropped "Use declarative JSX", which repeats "functional, declarative programming".
- **Merged lines:** I joined the two static-content lines, and the responsive and mobile-first lines.
- **Server-action bullets:** six bullets became three. "Proper validation", "handle errors gracefully" and "consistent error handling" restated the Zod schema and `ActionResponse` rules.
- **'use client' guidance:** this appeared three times (React section, Key Conventions item 3, and its sub-bullets). I kept the short React line and one merged Conventions item.
- **Docs link:** I removed "Refer to Next.js documentation… https://nextjs.org/docs". The model already knows the docs, and the line gave no project-specific fact.

**What I kept**
- Every stack, naming, file-layout and library choice, including the `ActionResponse` import path and the `services/` error rule. These are the author's decisions or facts the model can't know.
- The server-action error-handling rules (return expected errors as values, error boundaries, `useActionState`).
- The line "Minimize 'use client', 'useEffect', and 'setState'. Favor RSC." I kept it even though the Conventions item overlaps it.
- None of the rules guard destructive or irreversible work. Nothing in that category was touched.

**Unsure, so I kept them (author's call)**
- "Write concise, technical responses…" and "Prefer iteration and modularization over duplication" are generic. Dropping both saves about 15 words.
- The lines on Suspense, dynamic loading and image optimization are standard Next.js practice. Dropping them saves about 30 words, but they are the author's stated preferences.

**Possible errors in the original (not changed)**
- The front-matter says "Next.js … React and TypeScript", but the intro also lists Solidity, Vite, Viem and Wagmi. Vite is an unusual pairing with Next.js.
- FID has been replaced by INP as a Core Web Vital.
- The `description` and `globs` fields are Cursor metadata. I left them as they were.

**Suggestion from the profile:** if this file guides code changes, you could add "run the project's typecheck/lint/tests before reporting a change done". Sonnet 5.5 sometimes skips that check at low effort. I did not add it.