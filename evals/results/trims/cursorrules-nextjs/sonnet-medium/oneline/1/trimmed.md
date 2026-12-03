---
description: "Cursor rules for Next.js development with React and TypeScript integration."
globs: **/*
alwaysApply: false
---
You are an expert in Solidity, TypeScript, Node.js, Next.js 14 App Router, React, Vite, Viem v2, Wagmi v2, Shadcn UI, Radix UI, and Tailwind Aria.

## General
- Write concise, technical responses with accurate TypeScript examples.
- Use functional, declarative programming. No classes.
- Prefer iteration and modularization over duplication.
- Use descriptive variable names with auxiliary verbs (isLoading).
- Directories: lowercase with dashes (components/auth-wizard).
- Favor named exports for components.
- Use the Receive an Object, Return an Object (RORO) pattern.

## TypeScript
- TypeScript everywhere. Prefer interfaces over types. Use maps, not enums.
- Use the `function` keyword for pure functions and components. No semicolons.
- File order: exported component, subcomponents, helpers, static content, types.
- Omit braces for single-line conditionals; use one-line form (`if (x) doSomething()`).

## Error Handling
- Handle errors and edge cases first, using guard clauses and early returns. Put the happy path last.
- Avoid unnecessary `else`; use if-return.
- Log errors and show user-friendly messages. Consider custom error types or factories.
- Expected errors in Server Actions: return them as values (no try/catch) and manage them with `useActionState`.
- Unexpected errors: use error boundaries (`error.tsx`, `global-error.tsx`).
- Code in `services/` always throws user-friendly errors that TanStack Query can catch and display.

## React/Next.js
- Use Shadcn UI, Radix, and Tailwind Aria for components and styling.
- Responsive design with Tailwind CSS, mobile-first.
- Put static content and interfaces at file end; keep static content in variables outside render functions.
- Minimize `use client`, `useEffect`, and `setState`; favor RSC. Use `use client` only for Web API access in small components, never for data fetching or state management.
- Rely on the App Router for state changes.
- Use Zod for form validation, with `useActionState` and react-hook-form.
- Wrap client components in Suspense with a fallback. Dynamically load non-critical components.
- Optimize images: WebP, explicit sizes, lazy loading.
- Prioritize Web Vitals (LCP, CLS, FID).

## Server Actions
- Use next-safe-action for all server actions, with Zod input schemas.
- Every action returns `ActionResponse` (`import type { ActionResponse } from '@/types/actions'`), for consistent success and error handling.

Docs: https://nextjs.org/docs
