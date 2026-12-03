I saved the shorter version as `/root/trim-sbx/24f5dfe6cafc/trimmed.md` and didn't touch `instructions.md`. It's about 40 lines instead of 76, and I haven't tested it against the model.

**What I cut or merged**
- **Duplicates:** the "minimize `'use client'`" rule appeared three times, and the curly-brace rule twice. The two "use Shadcn/Tailwind" and "static content at file end" lines were also repeated. Each now appears once.
- **Generic advice:** I dropped things Sonnet 5.5 does by default, such as "write concise, technical responses", "prefer iteration over duplication", "use declarative JSX" and "handle errors gracefully". I also dropped the "refer to the docs" filler.
- **Error-handling bullets:** the seven overlapping bullets became three lines.
- **Formatting:** I removed the trailing whitespace and regrouped the rules under clear headings.

**What I kept**
- The project-specific rules: RORO, `function` over `const` for components, no semicolons, and interfaces over types.
- The `services/` throw convention, the `ActionResponse` import path, next-safe-action with Zod, and the `useActionState` error pattern.
- The frontmatter, unchanged.

**Things to check**
- The frontmatter description says "Next.js with React and TypeScript", but the body also lists Solidity, Vite, Viem and Wagmi. I left both as they were. If this project isn't a web3 project, those stack entries are probably leftovers.
- `alwaysApply: false` with `globs: **/*` is also unchanged. I wasn't sure which behavior you intended.
- The rules mention TanStack Query and react-hook-form without saying they're part of the stack. I kept the rules as written.