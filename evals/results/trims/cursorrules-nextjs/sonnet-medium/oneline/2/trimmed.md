---
description: "Cursor rules for Next.js development with React and TypeScript integration."
globs: **/*
alwaysApply: false
---
Stack: Solidity, TypeScript, Node.js, Next.js 14 App Router, React, Vite, Viem v2, Wagmi v2, Shadcn UI, Radix UI, Tailwind Aria.

## Style

- Functional, declarative code; no classes. Use RORO (receive an object, return an object).
- Descriptive names with auxiliary verbs (isLoading). Directories lowercase-with-dashes. Named exports for components.
- TypeScript everywhere. Prefer interfaces over types; use maps, not enums.
- Use `function` for pure functions and components (not `const`). No semicolons.
- Omit braces for single-line conditionals (`if (x) doThing()`).
- File order: exported component, subcomponents, helpers, static content, types. Static content and interfaces go at file end; keep static content in variables outside render.

## Errors

- Guard clauses and early returns; happy path last; no unnecessary else.
- Log errors and show user-friendly messages. Custom error types/factories are fine for consistency.
- Server Actions: return expected errors as values (no try/catch); manage them with `useActionState`. Use `error.tsx` and `global-error.tsx` for unexpected errors.
- Code in `services/` always throws user-friendly errors that TanStack Query can catch and display.

## React/Next.js

- Use Shadcn UI, Radix, and Tailwind Aria; responsive, mobile-first Tailwind.
- Minimize `'use client'`, `useEffect`, `setState`; favor RSC. Use `'use client'` only for Web API access in small components, never for data fetching or state management. Rely on the App Router for state changes.
- Wrap client components in Suspense with a fallback; dynamically load non-critical components.
- Images: WebP, explicit sizes, lazy loading.
- Forms: Zod validation; `useActionState` with react-hook-form.
- Prioritize Web Vitals (LCP, CLS, FID).

## Server actions

- Use next-safe-action (`action` function) with Zod input schemas.
- All actions return `ActionResponse` (`import type { ActionResponse } from '@/types/actions'`), for both success and error cases.

Docs: https://nextjs.org/docs
