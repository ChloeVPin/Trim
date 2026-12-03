I saved the shorter version as `/root/trim-sbx/8738bab4d4f2/trimmed.md`. `instructions.md` is unchanged. I haven't tested trimmed.md against the model, so I can't say it behaves the same as the original.

It's about half the length. It's regrouped into short sections, and it keeps the frontmatter.

**What I cut or merged**
- **Duplicates:** Five rules said the same thing about using the right Next.js/React patterns, and "omit braces" appeared three times. Each is now stated once.
- **Defaults Sonnet already follows:** "Concise, technical responses," "use declarative JSX," "use functional components and TypeScript interfaces," and "handle errors properly." I also dropped "Prefer iteration over duplication," which overlapped with modularization.
- **Wording:** The server-action sub-bullets were repetitive, so I merged them into two lines.
- **Docs pointer:** The vague "refer to Next.js docs" line is now a one-line link.

**What I kept**
- **Project-specific conventions:**
  - `next-safe-action` with `ActionResponse` imported from `@/types/actions`
  - Zod, with `useActionState` and react-hook-form
  - Errors thrown from `services/` for TanStack Query
  - `error.tsx` and `global-error.tsx` boundaries
  - RORO, `function` over `const`, no semicolons, maps instead of enums
  - The file ordering rule
  - Directory naming

**Things to check**
- The frontmatter says `alwaysApply: false` with `globs: **/*`, and the description mentions only Next.js, React and TypeScript. The body also covers Solidity, Viem and Wagmi. I left both as they were.
- The original listed Vite in the stack, and I kept it. The rules never mention it, so you may want to remove it.