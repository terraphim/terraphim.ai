# Verification report — WASM homepage personalisation spike

Branch `spike/wasm-dynamic-homepage`, commit `675c3cb`, built 2026-12-20.
Draft PR: terraphim/terraphim.ai#75. Decision crate: `scripts/assemble-wasm`
(sibling of `crates/terraphim_automata/wasm`, built from terraphim-core `054de5d`,
rustc 1.97.1, wasm-pack 0.15.0). No mocks anywhere: the browser tests drive the
real compiled bundle; the Python tests run against real zola builds.

## Budgets (measured, `gzip -9`)

| Artefact | Target | Measured | Result |
|---|---|---|---|
| `static/assemble/wasm/terraphim_assemble_wasm_bg.wasm` | ≤ 180 KB | 141,553 B (**138.3 KB**) | pass |
| `static/assemble/thesaurus.json` + `policy.json` | ≤ 5 KB | 1,135 B (**1.1 KB**) | pass |
| `themes/WarpDrive/static/js/assemble.js` | ≤ 3 KB | 2,580 B (**2.5 KB**) | pass |
| `js/assemble-tier2.js` (lazy, off by default) | — | 1,231 B | n/a |
| decision → DOM update | ≤ 50 ms | chromium ≤ **1.5 ms**, firefox ≤ 1 ms, webkit ≤ 1 ms; Node mean 0.004 ms / p95 0.006 ms (n=780) | pass |
| added CLS vs baseline (mobile 390×844) | ≤ 0.01 | **0** (both `new` and `new?for=rust` = 0, baseline = 0) | pass |
| adaptation timing | before interaction or ≤ 2 s; never after scrolling to the region | verified with delayed-WASM route (1.3 s inside the 1.8 s load budget): decision computed, no reveal once scrolled | pass |
| off-device signals | zero | Playwright request capture: only the user's own navigation URL may contain `?for=`; no subresource/XHR/beacon carries signals | pass |

## Acceptance criteria — 8/9 verified, 1 conditional

1. **JS off or WASM blocked → identical default page, variants in source — PASS.**
   `test_assemble_static` asserts all six `data-assemble-variant` templates, the
   visible default lead, `<script defer>`. Playwright no-JS and aborted-`.wasm`
   contexts keep the default stage; an explicit chooser pick still reveals the
   chosen variant without WASM (the role is already a decision).
2. **Title, meta description, canonical, `<h1>` unchanged — PASS.** Static test
   compares the built homepage against the expected head; the only added markup
   is the assemble section after the hero.
3. **WASM + data budgets — PASS** (table above).
4. **39 golden signal sets ≥ 25, deterministic — PASS.** Fixtures in
   `scripts/assemble-golden.json` verified in Chromium, Firefox, WebKit and the
   nodejs build: role, score and block order match, repeated runs byte-identical
   (twice per browser, 4× in Node).
5. **Chooser overrides inferred signals in 100% — PASS.** Structural (r1
   early-returns at weight 100) and browser-verified: `?for=rust` then
   `analyst` → analyst at 100, persisted across reload with the widget restored.
6. **CLS ≤ 0.01 mobile; no visible swap after scrolling to the region — PASS.**
   Fixed-height stage; live `scrolledToStage` check (not observer-timed, so it
   cannot race delivery) plus the 2 s window.
7. **No request leaves the browser with query text / referrer / chosen role —
   PASS.** Full-flow request capture in all three browsers; GA (`G-5KRW51RLEJ`)
   is pre-existing and carries none of the signals.
8. **Tier 2 — IMPLEMENTED, off by default; sampling not possible on this host.**
   `?tier2=1` / `localStorage terraphim.tier2=1`; proceeds only when
   `LanguageModel.availability() === 'available'` (never downloads), ≤ 60 words,
   5 s timeout, token + concept grounding against the authored blocks, authored
   line kept on any failure. Host browsers expose no `LanguageModel` → nothing
   changes (verified); N = 0 sampled outputs, grounding failures 0/0.
9. **Decision trace retrievable in console — PASS.** `window.__terraphimAssemble`
   holds `{role, score, blocks, trace[], ms}`; `console.info` logs every r1–r9
   rule that fired.

## Test runs

- `cargo test` in `crates/terraphim_automata/wasm-assemble`: **12/12 pass**
  (chooser precedence, alias maps, referrer/`www.` folding, per-concept scoring,
  accumulation, ties sorted, min_score, unknown chooser fall-through,
  determinism).
- `node scripts/assemble/check-goldens.js`: **all checks pass** — 39 fixtures ×
  (role, score, blocks, non-empty trace with verdict), 4× determinism,
  `find_matches`, p95 latency.
- `python -m unittest discover -s scripts -p 'test_*.py'` (zola 0.22.1):
  **108/109 pass**. One pre-existing failure, `test_hooks_execution_evidence`,
  fails identically on `origin/main` (needs `bun test`; environment, unrelated).
- `scripts/check-navigation.py`: **PASS** in chromium, firefox, webkit
  (90 geometry cases each — the added region caused no regressions).
- `scripts/check-assemble.py`: **28/28 checks in each of the three browsers**
  (no-JS render, WASM-blocked + chooser fallback, `?for=`/utm/referrer/typed
  text, chooser override + localStorage persistence, goldens + in-browser
  determinism, privacy network capture, scroll guard + scroll-intent guard,
  slow-WASM default, mobile CLS vs baseline, latency). Webkit re-run 3×
  after the scroll-intent latch: 28/28 each time.
- `zola build` (0.22.1): clean, 79 pages. `zola check`: 23 **pre-existing**
  broken external links, all in `content/posts/` and `content/_index.md`
  (dead `git.terraphim.cloud`/`demo.terraphim-forge.com` targets); none in
  files touched here — every new card link is internal and resolves
  (`test_internal_links` passes).
- Pinned bundles byte-identical: `sha256` verified —
  `terraphim_rolegraph_wasm_bg.wasm` `4f77e8e7…`,
  `terraphim_rolegraph_browser_bg.wasm` `7002fd7e…`,
  `terraphim_editor_bg.wasm` `f167a40f…`; `git diff` under `static/explainers`
  and `static/editor` is empty.

## Reproduce

```bash
./scripts/assemble/build-wasm.sh /path/to/terraphim-core   # web + node bundles
cargo test --manifest-path .../wasm-assemble/Cargo.toml    # rule table
node scripts/assemble/check-goldens.js                     # goldens + determinism
zola build --base-url http://127.0.0.1:8879 && python -m http.server 8879 -d public
python scripts/check-assemble.py --base-url http://127.0.0.1:8879 \
  --baseline-url <baseline-build> --browser chromium --artifacts out/
```
