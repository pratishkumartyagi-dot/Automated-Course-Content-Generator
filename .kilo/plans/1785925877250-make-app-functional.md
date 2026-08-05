# Plan: Make Resilient Research App Standalone (Option A)

## Goal
Surface the local in-browser LLM as a first-class provider so the app works without any API keys.

## Current State
- Build passes, typecheck passes, dev server runs
- Local LLM (`Qwen2.5-0.5B-Instruct` via Transformers.js) exists as silent fallback
- All steps/tabs cascade: Gemini → Groq → local LLM → mock data

## Changes Required

### 1. Add provider selector to SettingsModal
- **File**: `src/components/SettingsModal.tsx`
- Add radio group: `Gemini`, `Groq`, `Local LLM (Qwen2.5-0.5B)`
- Persist selection in `localStorage` and AppContext
- Show local model download progress/status inline
- Test button for local model calls `loadModel()` + `generateLocal("OK")`

### 2. Update AI call sites to respect selected provider
- **Files**: `src/lib/ai.ts`, all step/tab components using `callGemini`/`callGroq`/`callDeepSeek`
- Add `getSelectedProvider()` helper that reads from context/storage
- Route calls: if provider is `local`, call `callDeepSeek()` directly
- Keep existing cascade as fallback when no provider is selected

### 3. Fix lint/runtime issues
- **File**: `src/components/tabs/EvidenceSynthesisTab.tsx:597`
  Wrap `autoAssessRob()` in `requestAnimationFrame` inside `useEffect`
- **File**: `src/app/not-found.tsx:11`
  Replace `<a href="/">` with `<Link href="/">` from `next/link`
- **File**: `src/app/api/paper-search-mcp/route.ts:116`
  Add `/* turbopackIgnore: true */` to `spawn()` call

## Validation
1. `npm run lint` → 0 errors
2. `npm run typecheck` → 0 errors
3. `npm run build` → succeeds
4. Manual: open Settings, select "Local LLM", verify download bar appears, verify chat/step generation works without API keys

## Rollout
- No database migration needed
- No env vars required
- Existing localStorage keys backward-compatible
