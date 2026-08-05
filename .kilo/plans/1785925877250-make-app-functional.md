# Plan: Make Resilient Research App Standalone & Fully Functional

## Current State
- Repo cloned to `app-clone/`, dependencies installed
- `npm run build` passes, `tsc --noEmit` passes
- Dev server running on port 4000, returns 200, HTML shell renders
- All source files present; imports resolve correctly

## Key Finding: App Already Has Standalone Architecture
The app is designed with graceful degradation:
- **No API keys** → steps/tabs call `callDeepSeek()` (local in-browser LLM)
- **Local LLM fails** → components fall back to `generateMock*()` data
- **Search APIs fail** → falls back to arXiv, then mock papers

Evidence from code:
- `ResilientChatTab.tsx:148-181` — tries Gemini, then Groq, then `callDeepSeek`
- `Step5Themes.tsx:104-110` — same cascade pattern with mock fallback
- `Step6ResearchQuestions.tsx`, `Step7ResearchTitles.tsx` — identical pattern

## Concrete Issues to Fix

### 1. ESLint error (blocking quality gate)
- **File**: `src/components/tabs/EvidenceSynthesisTab.tsx:597`
- **Issue**: `setRobAssessments()` called synchronously inside `useEffect` via `autoAssessRob()`
- **Fix**: Wrap in `requestAnimationFrame` or restructure to avoid cascading renders

### 2. Next.js navigation warning
- **File**: `src/app/not-found.tsx:11`
- **Issue**: `<a href="/">` instead of `Link` from `next/link`
- **Fix**: Replace with `<Link href="/">`

### 3. Turbopack deployment warning
- **File**: `src/app/api/paper-search-mcp/route.ts:116`
- **Issue**: Dynamic `child_process.spawn` causes whole-project tracing
- **Fix**: Add `/* turbopackIgnore: true */` comment to spawn call

### 4. Local LLM UX gap (critical for "standalone" perception)
- **Current state**: `callDeepSeek()` is a silent fallback when no API keys are set
- **Problem**: Users don't know local LLM is available; Settings only shows Gemini/Groq fields
- **Proposed fix**: Add provider selector in SettingsModal with explicit "Local LLM (Qwen2.5 0.5B)" option; update AI call sites to use selected provider

## Validation Plan
1. `npm run lint` — 0 errors
2. `npm run typecheck` — 0 errors
3. `npm run build` — succeeds
4. Manual verification: all 9 tabs and 11 steps render and function with no API keys configured

## Open Question
"Standalone" interpretation needs clarification before finalizing:

**Question**: Which of these best matches your intent for "standalone"?
- **A (Recommended)**: No API keys required — local LLM is a visible, selectable provider in Settings
- **B**: Offline-first — works without internet after first model download
- **C**: Self-contained binary — everything bundled, no external downloads at all

My recommendation is **A**, because the local LLM already exists and works; it just needs to be surfaced in the UI. Option B is already largely true (model caches in browser IndexedDB after first download). Option C would require bundling the ~350MB ONNX model into the app, which is impractical for a web deployment.
