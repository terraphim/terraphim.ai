# Handover: WASM dynamic homepage personalisation (spike)

**Date**: 2026-12-20
**Change Slug**: wasm-dynamic-homepage
**Branch**: spike/wasm-dynamic-homepage
**Session File**: `.agent/sessions/2026-12-20-wasm-dynamic-homepage.md`
**Draft PR**: https://github.com/terraphim/terraphim.ai/pull/75 (DO NOT merge — spike)
**Commits**: `675c3cb` feature + `46c70b8` verification report, both pushed.

## Progress Summary
- Completed: full v0 slice end-to-end — decision crate, data artefacts, homepage
  region, bootstrap, browser suite, budgets, draft PR.
- Working: deterministic rule-table `assemble(signals_json)` →
  `{role, score, blocks[], trace[]}`; all five roles + default; chooser
  precedence, localStorage persistence, `?for=`/utm/referrer/typed-text;
  fixed-height CLS-free stage; Tier 2 behind flag.
- Blocked: none. `gtr`/Gitea unusable on this host (no `GITEA_TOKEN`, no `op`) —
  instructed not to post on Gitea anyway.

## Artifact Index
- Spec (input): `/home/alex/worktrees/kimiko-wasm-slice-spec.md`
- Decision crate: `scripts/assemble-wasm/` (copied to core as
  `crates/terraphim_automata/wasm-assemble` by the build script)
- Build: `scripts/assemble/build-wasm.sh`, manifest `scripts/assemble/wasm-manifest.json`
- Data: `.terraphim/visitor-roles/` (thesaurus+KG, ids 200–204),
  `data/assemble/policy.json`, staged copies in `static/assemble/`
- Content: `content/roles/*.md` (`render = false`, consumed via `get_page`)
- UI: `themes/WarpDrive/templates/index.html` (assemble section),
  `static/js/assemble.js`, `js/assemble-tier2.js`, `css/warp.css` (assemble block)
- Tests: `scripts/assemble-golden.json` (39 fixtures),
  `scripts/assemble/check-goldens.js`, `scripts/check-assemble.py`,
  `scripts/test_assemble_static.py`
- Verification: `docs/verification/verification-report-wasm-dynamic-homepage.md`

## Current State
- Known-good: all budgets met (wasm 138 KB gz, data 1.1 KB, bootstrap 2.1 KB);
  decision ≤1.5 ms; CLS 0; 26/26 browser checks ×3 browsers; nav check ×3;
  12/12 cargo tests; pinned explainer/editor hashes byte-identical.
- Partially working: AC8 (Tier 2) implemented but unsampled — host browsers
  expose no `LanguageModel` → verified "nothing changes" path; N=0 outputs.
- Risky/broken: nothing in the slice. Pre-existing: 23 broken external links
  (`zola check`, posts only); `test_hooks_execution_evidence` env failure
  (needs `bun test`) — both fail identically on origin/main.

## Resume Procedure
1. `cd /home/alex/worktrees/terraphim-ai-wasm-spike && git status` (clean except
   pre-existing `.cachebro/`)
2. Rebuild WASM: `./scripts/assemble/build-wasm.sh /home/alex/worktrees/terraphim-core-wasm-spike`
3. `node scripts/assemble/check-goldens.js` — conformance + determinism
4. `/home/alex/worktrees/wasm-spike-tools/zola build --base-url http://127.0.0.1:8879`
   then serve `public/` and run `scripts/check-assemble.py --browser <b>`,
   `scripts/check-navigation.py --browser <b>` (playwright venv:
   `/home/alex/worktrees/wasm-spike-tools/venv`)

## Next Steps
1. Orchestrator collects this result; keep worktree and PR open until review.
2. If landing: extract role content to real CMS pages, widen referrer_map from
   real traffic, decide on Tier 2 flag exposure.
3. Deferred: AC8 live sampling needs a Chrome build with the Prompt API.

## Open Questions and Risks
- Role thesaurus ids (200–204) are hand-assigned; fine for the spike, needs a
  namespacing decision if the visitor KG grows.
- `scripts/assemble/wasm-node/` bundle is committed (mirrors the explainer's
  `wasm-node/` convention) for the Node golden check.

## Notes for the Next Session
- The chooser works WITHOUT the WASM (explicit pick = already a decision);
  keep that fallback if the bootstrap is refactored.
- `scrolledToStage` is a live check on purpose — an IntersectionObserver flag
  raced the delayed-WASM decision in WebKit; do not reintroduce observer state.
- assemble.js must stay root-relative (`/js/assemble.js`): `get_url` bakes the
  production host into the src and would 404 on previews/localhost.
- Session cleanup record below (session-end checklist).

## Cleanup (session-end)
- http.server 8879/8880 test servers: **killed** (cleaned).
- blaze logs >7d (`~/.local/state/session-start`): 0 old files — cleaned.
- `terraphim-build cache gc`: ran, nothing collected.
- `mbx gc`: ran — 1 stale checkout, 6 session streams, 15 source trees,
  1 target dir dropped; **~927 MiB released on disk**.
- cargo clean / blaze daemon: **skipped — no root Cargo.toml** (Zola site).
- Boss Mode target: not applicable.
- Kept (with reason): `/home/alex/worktrees/wasm-spike-tools/` (zola 0.22.1
  binary, playwright venv, baseline build — needed to resume/re-run the
  suite); this worktree + tmux session (orchestrator removes);
  `/home/alex/worktrees/terraphim-core-wasm-spike` (orchestrator's checkout,
  never committed/pushed); `public/` (gitignored build output);
  `.cachebro/` (pre-existing, not this session's).
- df `/`: 1.1T avail before and after (rounding hides the 927 MiB mbx release).

## Follow-up: webkit scroll guard (same day, second session)

- Root cause: `html { scroll-behavior: smooth }` (warp.css:43) animates
  `scrollTo`, so at decision time scrollY>10 but the stage top is still below
  the viewport — `scrolledToStage()` alone missed a scroll in flight.
- Fix: `scrolled` flag latches on first `scroll`/`wheel`/`touchmove`/
  scroll-key `keydown` (skips INPUT/TEXTAREA/SELECT); auto reveal now
  requires `!scrolled && !scrolledToStage() && <=AUTO_MS`. Explicit
  chooser/typed-text (`explicit`) still bypass the guard.
- New check-assemble.py section 6b: wheel+PageDown intent at
  DOMContentLoaded with delayed WASM — decision computed, no swap.
- Results: 28/28 chromium + firefox + webkit(3x); goldens pass; unittest
  108/109 (same pre-existing bun-env failure); bootstrap gzip 2,580 B
  (was 2,195 B, budget 3 KB); wasm/explainer/editor hashes unchanged.
- Cleanup this session: http.server 8799 (site) + 8798 (baseline) killed.
  Kept: worktree, wasm-spike-tools, public/ (as before — suite inputs).

## Round 2 session (2026-12-20 ~16:30 CET): RoleGraph + search + selector + ai-agents

- Commit `7212185` pushed to GitHub (refspec only); PR #75 body updated with a
  full Round 2 section. RESULT: /home/alex/worktrees/wasm-r2-RESULT.md.
- All four upgrades done: real terraphim_rolegraph crate (same pattern as
  explainer/rolegraph-wasm; build dest crates/terraphim_rolegraph/wasm-assemble
  in the 054de5d core clone), search popup integration via window.__terraphimAsm
  bridge, hero `.role-strip` selector (first viewport, desktop+mobile), card
  contrast fix, ai-agents role (concept 205, 9 thesaurus terms, for/utm aliases).
- Verified: 21/21 cargo tests, 47 goldens + 235/235 determinism,
  check-assemble 46/46 x3 browsers, check-navigation 90x3, unittest 111/112
  (1 pre-existing bun-env failure), zola 0.22.1 clean, CLS 0, wasm 174,949 B.
- Documented decision: typed "ai agents"/"mcp" -> 202 (builder); 205 vocabulary
  is agent-runtime terms; ?for= aliases map ai-agents at signal level.
- Kept (per task rules — orchestrator cleans up): this worktree,
  /home/alex/worktrees/wasm-spike-tools/ (zola+venv), wasm-r2-shots/,
  terraphim-core-wasm-spike clone (build-only), public/, .cachebro/,
  the python http.server on :8879 and /tmp/r2-* playwright artifacts.
- tmux sessions left alone per task instructions.

## Notes for the Next Session — session-end cleanup (Round 2)

- `python -m http.server 8879` (started by this session for Playwright): **killed**.
- `mbx gc` (1.28.0, roots checked: /home/alex/.cache/mbx -> mbx/targets): **cleaned** — evicted 11,981 objects + 2,642 action results (35.6 GiB logical), 1 target dir (1.2 GiB) released on disk.
- `terraphim-build cache gc`: ran, no reclaimable output reported.
- Blaze logs `~/.local/state/session-start/`: none older than 7d — **skipped: nothing to clean**.
- Repo build output: site repo has no root `Cargo.toml` → cargo clean **skipped: no Cargo.toml**. The mbx-symlinked `target/` under `crates/terraphim_rolegraph/wasm-assemble` in the core clone (created by my builds): symlink removed; mbx gc already reclaimed the managed target.
- Blaze daemon: **skipped** (no root Cargo.toml in site repo).
- df `/` before 1,002 GiB avail → after 1.1 TiB avail (~+100 GiB).
- Kept (per task rules, orchestrator cleans): this worktree, `wasm-spike-tools/` (zola 0.22.1 + playwright venv + downloaded browsers), `wasm-r2-shots/`, `terraphim-core-wasm-spike` clone incl. the `wasm-assemble` crate copy + `pkg-*` outputs, `public/` (suite input), `.cachebro/`, `/tmp/r2-*` playwright artifacts. tmux sessions untouched per task instruction.

## Follow-up: firefox scroll guard (2026-12-20 ~16:45 CET, commit 61a6e90)

- **Trigger**: orchestrator re-ran check-assemble.py — firefox failed 5/5 at
  section 6 ("guard: no swap after scroll"); chromium+webkit fine.
- **Root cause**: under `scroll-behavior: smooth` Firefox queues the first
  scroll event ~45 ms after `scrollTo()`; the delayed-WASM decision landed
  while scrollY was still 0 — neither the event latch nor `scrolledToStage()`
  could see the in-flight scroll.
- **Fix**: latch programmatic intent — wrap `window.scroll/scrollTo/scrollBy`,
  Element `scroll/scrollTo/scrollBy/scrollIntoView`, and the `scrollTop`
  setter (bootstrap is `defer`, in place before any load-time scroll).
  `parkedAtTop()` replaces `scrolledToStage()`: auto reveal only while
  scrollY <= 10 and within 10 px of script-start position (covers anchor nav,
  scrollTop writes between frames, anchoring nudges, pre-script restores).
  Explicit chooser/typed-text reveals still bypass the guard.
- **Layout change**: `themes/WarpDrive/static/js/assemble.js` is now GENERATED
  (bun `--minify`). Source of truth: `scripts/assemble/assemble.src.js`;
  rebuild: `./scripts/assemble/build-js.sh` (fails over the 3 KB gzip budget).
  gzip 1,936 B (was 3,049 B). AGENTS.md updated.
- **New check 6c**: scrollTop-write scroll, delayed WASM — decision computed,
  no swap. Checks now 48/browser.
- **Verified**: check-assemble 48/48 firefox x5, chromium x3, webkit x3;
  check-navigation 90 x3; goldens 235/235; cargo 21/21; unittest 111/112
  (same pre-existing bun-env failure); zola 0.22.1 clean; CLS 0; pinned
  explainer/editor hashes unchanged. RESULT: /home/alex/worktrees/wasm-r2-RESULT.md
  ("Follow-up: firefox scroll guard").
- **Resume**: `git apply` not needed; serve `public/` (zola build --base-url
  http://127.0.0.1:8879, then `cd public && python3 -m http.server 8879`) and
  run the suite per Round 2 resume procedure. When editing the bootstrap,
  edit `assemble.src.js`, run `build-js.sh`, then zola build.
- Kept (per task rules — orchestrator cleans): this worktree,
  wasm-spike-tools/, wasm-r2-shots/, terraphim-core-wasm-spike clone,
  public/, .cachebro/.

## Notes for the Next Session — session-end cleanup (firefox-guard follow-up)

- `python3 -m http.server 8879` (started by this session for Playwright): **killed** (verified: port closed).
- Scratch files: `/tmp/r2fix-*` artifacts/script/log, `/tmp/pr75-body.md`, `/tmp/wasm-r2fix-http.log` — **deleted**.
- `mbx gc` (1.28.0, roots `/home/alex/.cache/mbx -> /home/alex/.cache/mbx/targets`): **cleaned** — 34 objects, 8 session streams, 10 source trees, 1 target dir; **822.6 MiB released on disk**.
- Dangling mbx `target` symlink in the core clone's wasm-assemble crate (created by this session's `cargo test`, target already reclaimed by mbx gc): **removed**.
- `terraphim-build cache gc`: ran, no output — nothing reported.
- Blaze logs `~/.local/state/session-start/` >7d: none — **skipped: nothing to clean**.
- Blaze daemon / cargo clean on site repo: **skipped: no root Cargo.toml** (Zola site).
- Boss Mode target: not applicable.
- df `/` before 1.1T avail → after 1.1T avail (mbx release within rounding).
- Kept (per task rules — orchestrator cleans up): this worktree, `/home/alex/worktrees/wasm-spike-tools/` (zola 0.22.1 + playwright venv), `wasm-r2-shots/`, `terraphim-core-wasm-spike` clone (build-only), `public/` (suite input), `.cachebro/` (pre-existing). tmux sessions untouched per task instruction.
