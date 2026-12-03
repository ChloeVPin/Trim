---
description: "Cursor rules for Next.js development with React and TypeScript integration."
globs: **/*
alwaysApply: false
---
Stack: Solidity, TypeScript, Node.js, Next.js 14 App Router, React, Vite, Viem v2, Wagmi v2, Shadcn UI, Radix UI, Tailwind Aria.

## General
- Functional, declarative code; no classes. Prefer modularization over duplication.
- Descriptive names with auxiliary verbs (isLoading). Directories lowercase-with-dashes. Named exports for components.
- Use the RORO pattern (receive an object, return an object).

## TypeScript
- TypeScript everywhere. Prefer interfaces over types; use maps, not enums.
- Use `function` for pure functions and components (not `const`). No semicolons.
- Omit braces for single-line conditionals: `if (condition) doSomething()`.
- File order: exported component, subcomponents, helpers, static content, types. Put static content in variables outside render functions.

## Error handling
- Guard clauses and early returns for errors and edge cases; happy path last; no unnecessary `else`.
- Log errors properly and show user-friendly messages. Custom error types or factories are fine for consistency.
- Code in `services/` always throws user-friendly errors that TanStack Query can catch and show.

## React / Next.js
- Style with Shadcn UI, Radix, and Tailwind Aria; responsive and mobile-first with Tailwind.
- Favor RSC. Minimize `use client`, `useEffect`, `setState`. Use `use client` only for Web API access in small components, never for data fetching or state management. Rely on the App Router for state changes.
- Wrap client components in Suspense with a fallback; dynamically load non-critical ones.
- Images: WebP, explicit size, lazy loading. Prioritize Web Vitals (LCP, CLS, FID).
- Forms: Zod validation; `useActionState` with react-hook-form.
- Expected errors in Server Actions are return values, not try/catch; surface them with `useActionState`. Unexpected errors go to `error.tsx` and `global-error.tsx` boundaries.

## Server actions
- Use `next-safe-action` (the `action` function) for all server actions, with Zod input schemas.
- Every action returns `ActionResponse` (`import type { ActionResponse } from '@/types/actions'`) for both success and error cases.

Docs: https://nextjs.org/docs
