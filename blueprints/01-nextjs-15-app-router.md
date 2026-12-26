# CLAUDE.md — Next.js 15 App Router + React 19 + TypeScript

> Copy this file to your repository root as `CLAUDE.md` (or `AGENTS.md`). Edit the command names and folder paths to match your exact repo before committing.

## Project Scope
Full-stack web apps using Next.js 15 App Router, React 19 Server Components, Server Actions, and Tailwind CSS v4.

## Core Commands
```bash
pnpm dev
pnpm typecheck   # tsc --noEmit
pnpm lint        # eslint . --max-warnings=0
pnpm test        # vitest run
pnpm build       # next build
```

## Directory Layout
```text
src/app/             # App Router segments, route handlers, metadata
src/components/ui/   # Reusable primitives (no data fetching)
src/features/<name>/ # Domain UI, actions, schemas, tests
src/lib/             # Auth helpers, DB client, env validation
src/db/              # Schema, SQL migrations, seed scripts
```

## Engineering Rules
- Treat `params`, `searchParams`, `cookies()`, and `headers()` as async Promises — always `await` them before reading properties.
- Keep pages and layouts as Server Components by default; add `'use client'` only on leaf interactive components.
- Validate every Server Action and Route Handler input with Zod on the server and derive the authenticated user ID from the verified session, never from form fields.
- Export explicit `generateMetadata()` and canonical alternates on every indexable route; never leak secret tokens into `NEXT_PUBLIC_*` variables.
- Check caching behavior explicitly: use `revalidateTag` / `revalidatePath` after mutations rather than disabling cache globally.

## Common Mistakes to Avoid
- Synchronously reading `params.slug` or `cookies().get()` fails or warns in Next.js 15.
- Passing non-serializable values (functions, Date classes, DB instances) from Server Components to Client Components breaks hydration.
- Returning raw Drizzle/Prisma error objects from Server Actions leaks SQL details to the browser.
- Using `redirect()` inside a `try/catch` block swallows Next.js's internal redirect throw unless rethrown.

## Security & Data Safety
- Verify session cookie signature and role permissions inside every mutating Server Action (UI hiding is not security).
- Reject open redirects on `callbackUrl` / `next` parameters by accepting only relative paths starting with a single `/`.
- Set `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, and `Referrer-Policy: strict-origin-when-cross-origin` in `next.config.ts`.

## Definition of Done
Run `pnpm typecheck && pnpm lint && pnpm test && pnpm build`, then check key routes at 1440×900 and 390×844 with zero console errors or hydration warnings.
- Keep diffs tightly scoped to the user's request; do not refactor unrelated files.
- Never invent test results, fake metrics, or mock data presented as live production output.
- Do not modify existing secrets, `.env` files, or unrelated lockfiles unless requested.
