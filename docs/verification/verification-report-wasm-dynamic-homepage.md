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

---

# Round 2 — real `terraphim_rolegraph`, search integration, prominent selector, `ai-agents` role

Branch `spike/wasm-dynamic-homepage` (Round 2), built 2026-12-20 on bigbox.
Decision crate: `scripts/assemble-wasm` — now a `RoleGraph` wrapper in the
pattern of `scripts/explainer/rolegraph-wasm/` (deps `terraphim_rolegraph`,
`terraphim_automata`, `terraphim_types`; built inside terraphim-core `054de5d`
at `crates/terraphim_rolegraph/wasm-assemble`, rustc 1.97.1, wasm-pack 0.15.0).

## How the graph is used

- `AssembleWasm::new` builds `RoleGraph::new_sync` from the visitor-roles
  thesaurus, then `index_corpus` inserts one `block:<id>` document per card
  (title + unioned text + href + `role_query` terms of every role listing it)
  and one `role:<slug>` document per role description (`block_docs` /
  `role_meta` generated by `scripts/assemble/sync_policy.py` from
  `content/roles/*.md`).
- Role selection keeps the v0 precedence table (chooser 100 > `?for=` 10 >
  utm 8 > referrer 4 > typed text 3). The **block order is a real
  `query_graph` call**: typed text when present, else the decided role's
  `role_query`; authored lists are candidates + tiebreak priors only.
- Decision JSON: `engine:"terraphim_rolegraph"`, `graph_nodes`, `graph_edges`,
  `graph_docs`, `block_ranks{}`, `matched_concepts[]`, `query`, `trace[]`
  (rule lines + `g1:`/`g2:` graph lines). Exported to
  `window.__terraphimAssemble` and console.
- Extra exports: `suggest(query, role, limit)` (search popup suggestions),
  `stats()`, unchanged `find_matches` for the Tier-2 grounding check.
- Visible proof: "Powered by Terraphim RoleGraph · N nodes · M edges · X ms"
  in the Start here region — space reserved (`visibility:hidden` → `.is-on`),
  no CLS; shown only after a decision is actually applied.

## Term-resolution decision (thesaurus ambiguity)

The patch maps `?for=ai-agents|ai-agent|agent|bot|mcp` to the `ai-agents`
role while thesaurus terms "ai agent(s)", "agents", "mcp",
"model context protocol" resolve to concept 202 (ai-agent-builder).
**Kept as authored**: typed text distinguishes a *human building agents*
(202 vocabulary: ai agent, mcp, llm, agents) from an *agent runtime*
(205 vocabulary: agent runtime, autonomous agent, tool calling,
function calling, mcp client, llms.txt, subagent). `?for=`/utm/chooser
map to `ai-agents` explicitly via `for_map`/`utm_map` — signal-level
aliases are independent of thesaurus term ids.

## Budgets (measured, `gzip -9`)

| Artefact | Target | Measured | Result |
|---|---|---|---|
| `static/assemble/wasm/terraphim_assemble_wasm_bg.wasm` | ≤ 180 KB | **174,949 B (170.8 KB)** | pass |
| `static/assemble/thesaurus.json` + `policy.json` | ≤ 5 KB | 676 B + 2,531 B = **3,207 B** | pass |
| `themes/WarpDrive/static/js/assemble.js` | ≤ 3 KB | **3,049 B** | pass |
| decision → DOM update | ≤ 50 ms | chromium ≤ 1.6 ms, firefox ≤ 1 ms, webkit ≤ 1 ms; Node mean 0.019 ms / p95 0.028 ms (n=940) | pass |
| added CLS (mobile 390×844, role strip + indicator) | ≤ 0.01 | **0** (server-rendered strip; indicator space reserved) | pass |
| off-device signals | zero | Playwright request capture: no subresource/XHR/beacon carries signals (unchanged v0 guarantee) | pass |

## Pinned bundles

`static/explainers/graph-embeddings/wasm` 4f77e8e7…, `static/editor/rolegraph/`
7002fd7e…, `static/editor` f167a40f… — sha256 verified unchanged; no diff
under `static/explainers` or `static/editor`.

## Tests

| Suite | Result |
|---|---|
| `cargo test` (wasm-assemble, host target) | **21 passed** — incl. `graph_ordering_overturns_authored_order` (installation promoted from authored index 3 into top 3), `graph_ranks_discriminate_between_candidates`, `graph_is_populated_with_nodes_edges_and_docs`, `decision_carries_real_graph_evidence`, suggest scoping |
| `node scripts/assemble/check-goldens.js` | 47 fixtures all pass; **235/235 byte-identical** determinism; engine/graph evidence asserted per fixture; suggest + stats checked; p95 0.028 ms |
| `python -m unittest discover -s scripts` | 112 tests: 111 pass, **1 pre-existing environment failure** — `test_hooks_execution_evidence.test_extracted_example_and_regressions` fails because `node` resolves to Bun (`node --test` unsupported); fails identically with all changes stashed |
| `scripts/check-assemble.py` | **46/46 checks × chromium, firefox, webkit** — incl. RoleGraph evidence, indicator visible, selector in first viewport (desktop+mobile), `?for=ai-agents`/`?for=mcp`, search popup hint+suggestions+Esc+elasticlunr intact |
| `scripts/check-navigation.py` | 90 geometry cases × 3 browsers, all pass |
| `zola 0.22.1 build` | clean, 80 pages; all ai-agents hrefs exist in built site |

## What changed vs v0 ordering

`expect.blocks` goldens regenerated: the graph order replaces authored
order wherever ranks differ — e.g. rust-engineer `installation`
(authored idx 3) is promoted to #1 (654 rank), platform-cto surfaces
`community`/`releases` ahead of authored `capabilities`/`comparison`,
system-operator puts `quickstart` first. Multi-role documents
(quickstart: 6 role tags) rank highest — authentic graph centrality,
not a lookup table.
