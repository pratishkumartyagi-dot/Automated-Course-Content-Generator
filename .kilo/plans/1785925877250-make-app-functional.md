# Plan: Make Resilient Research App Functional

## Current State
- Repo cloned to `app-clone/`
- Dependencies installed (`npm install` succeeded)
- Build passes (`npm run build` succeeds with warnings only)
- Dev server running on port 4000, returning 200
- TypeScript compiles cleanly (`tsc --noEmit` passes)
- Page renders HTML shell; React hydration loads lazy components

## Issues Found

### 1. ESLint error (blocking quality gate)
- **File**: `src/components/tabs/EvidenceSynthesisTab.tsx:597`
- **Issue**: `setState` (`setRobAssessments`) is called synchronously inside `useEffect` via `autoAssessRob()`. React lint rule `react-hooks/set-state-in-effect` flags this as a cascading-render risk.
- **Fix**: Wrap the call in `requestAnimationFrame` or `setTimeout`, or restructure to use a ref/event-driven update.

### 2. Next.js navigation warning
- **File**: `src/app/not-found.tsx:11`
- **Issue**: Uses `<a href="/">` instead of `Link` from `next/link` for client-side navigation.
- **Fix**: Replace `<a>` with `<Link>` and import it.

### 3. Turbopack deployment warning
- **File**: `src/app/api/paper-search-mcp/route.ts:116`
- **Issue**: Dynamic `child_process.spawn` and `fs` access cause whole-project tracing.
- **Fix**: Add `/* turbopackIgnore: true */` comment to the spawn call, or scope paths statically.

### 4. Dev-server port hardcoding
- **File**: `package.json` scripts
- **Issue**: `next dev -p 4000` hardcodes port 4000, which may already be in use.
- **Fix**: Either remove `-p 4000` to use default 3000, or document that users may need to kill the existing process.

## Validation Steps
1. Run `npm run lint` — must pass with 0 errors.
2. Run `npm run typecheck` — must pass.
3. Run `npm run build` — must pass.
4. Start `npm run dev` and manually verify the home page, step navigator, and at least one tab render without console errors.

## Rollout
- No migration or data changes required.
- All fixes are front-end code quality / minor runtime correctness.
- No environment variables or secrets required.
