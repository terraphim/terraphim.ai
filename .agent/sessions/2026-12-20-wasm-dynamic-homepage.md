# Session Start: wasm-dynamic-homepage

**Date**: 2026-12-20
**UTC Start**: 00:05:57 UTC
**Change Slug**: wasm-dynamic-homepage
**Branch**: spike/wasm-dynamic-homepage
**Scope**: v0 implementation spike of dynamic WASM homepage personalisation on terraphim.ai (per-visitor role assembly), tracking Gitea private/cto-executive-system#376. Spec: /home/alex/worktrees/kimiko-wasm-slice-spec.md
**Linked Issue**: private/cto-executive-system#376 (Gitea; GitHub repo terraphim/terraphim.ai)

## Repository Context
- Current branch: spike/wasm-dynamic-homepage (from origin/main ef9f619)
- Recent commits: ef9f619 docs: publish Desktop scrollbar film and examples (Refs #228) (#73); e98b788 fix: make the onboarding checklist save in Desktop Document view (Refs #221) (#72); bc10f34 docs: publish the Desktop onboarding workbook and captioned walkthrough (#71)
- Working tree status: clean except untracked .cachebro/
- Relevant existing artefacts: scripts/explainer/ (RoleGraph WASM wrapper + conformance harness), themes/WarpDrive/templates/index.html, .terraphim/thesaurus.json

## Inbox and Last Handoff
- Unacknowledged items read: 0 — `gtr inbox` unavailable (GITEA_TOKEN required; `op` CLI not usable in this environment). Task rules also prohibit posting to Gitea, so `gtr session-start` is intentionally skipped.
- Last handoff: none
- Acknowledged this session: none

## Build Tooling
- Not a Cargo workspace at repo root (no root Cargo.toml); assemble WASM crate lives under scripts/assemble-wasm/ and builds inside a terraphim-core checkout (rustc 1.97.1, wasm-pack 0.15.0, wasm32-unknown-unknown).
- terraphim-build / mbx: not applicable (no root Cargo.toml); skipped per session-start step 2b condition.

## Planned Artifact Chain
- Research/spec: /home/alex/worktrees/kimiko-wasm-slice-spec.md (Kimiko, already filed)
- Design: folded into this record + PR description
- Spec: docs/specs/product/ not planned (external spec file is authoritative)
- Decisions / ADRs: none planned
- Contracts: scripts/assemble-golden.json (signal->decision fixtures), scripts/assemble/wasm-manifest.json
- Verification: docs/verification/verification-report-wasm-dynamic-homepage.md
- Validation: Playwright spike tests (scripts/check-assemble.py), python unittest scripts/test_assemble_static.py
- Handover: .agent/handoffs/2026-12-20-wasm-dynamic-homepage.md

## Subtasks
1. [L] Sibling assemble WASM crate (scripts/assemble-wasm/) with rule-table assemble(signals_json) export + build script + manifest
2. [M] Data artefacts: .terraphim/visitor-roles/{thesaurus.json,kg/*.md}, data/assemble/policy.json, scripts/assemble-golden.json (>=25 sets)
3. [L] Templates + content: content/roles/*.md, index.html reserved region/chooser/variants, assemble.js bootstrap, warp.css additions
4. [L] Verification: cargo test, node goldens + determinism, gzip budgets, zola build/check 0.22.1, python unittests, Playwright suite (SEO, no-JS, WASM blocked, chooser, signals, determinism, privacy, CLS, latency)
5. [M] Commit, push explicit refspec, draft PR, verification report, RESULT.md

## Risks and Blockers
- gtr unavailable (no GITEA_TOKEN) — Gitea session tracking skipped per task rules (no Gitea posting allowed anyway)
- WASM size: rolegraph dep adds ~155KB gzip; +decision ~12KB => ~170KB vs 180KB budget — tight but probe-proven
- assemble.js must stay <=3KB gzip including Tier 2 code path
- Zola page rendering for content/roles/*.md must not break zola check links

## Notes
- terraphim-core clone at /home/alex/worktrees/terraphim-core-wasm-spike (main 054de5d) is temporary; build against it but never commit/push to it
- Pinned hashes to preserve: explainer wasm 4f77e8e7..., editor rolegraph 7002fd7e..., editor 2f167a40... (verify no diff under static/explainers or static/editor at end)
- Tooling scratch dir: /home/alex/worktrees/wasm-spike-tools/ (zola 0.22.1, playwright venv) — outside repo

## Follow-up session (2026-12-20 ~00:36 UTC): webkit scroll guard

- **Scope**: fix product guard so auto-adapt never applies once the visitor has started scrolling toward the region; root cause = smooth-scroll animation (`scroll-behavior: smooth`, warp.css:43) means `scrolledToStage()` is false while scroll is still animating toward the stage when the delayed-WASM decision lands.
- **Fix**: latch `scrolled` on first scroll/wheel/touchmove/scroll-keydown before the decision; skip auto reveal when latched; explicit chooser/typed-text still apply. Keep bootstrap <= 3 KB gzip.
- **Added test**: scroll intent before WASM ready in all three browsers (check-assemble.py).
- **Re-verify**: zola 0.22.1 build, check-assemble x3 browsers (webkit x3), check-goldens.js, unittest discover, gzip sizes; commit + push refspec only; update PR #75 body if numbers change.
- gtr/Gitea still unusable (no token); work tracked on GitHub PR 75.

## Round 2 session (2026-12-20 ~15:00 UTC): RoleGraph + search + selector styling + ai-agents

- **Scope**: implement Alexander's four Round 2 upgrades on draft PR #75: (0) preserve his uncommitted Mac preview edits (`/home/alex/worktrees/wasm-r2-mac/preview-local.patch` + `ai-agents.md`), (1) replace terraphim_automata-only assemble WASM with real `terraphim_rolegraph` RoleGraph ranking + visible "Powered by Terraphim RoleGraph" indicator, (2) integrate active role/RoleGraph with the existing search popup, (3) prominent styled role selector in first viewport + card contrast fix + `ai-agents` role.
- **Step 0**: `git apply` the Mac patch, copy `content/roles/ai-agents.md`, sync `.terraphim/visitor-roles/thesaurus.json`, add `.terraphim/visitor-roles/kg/ai agents.md`.
- **Upstream**: terraphim-core clone at /home/alex/worktrees/terraphim-core-wasm-spike (054de5d, temporary — build only, never commit/push).
- **Verification**: docs/verification/verification-report-wasm-dynamic-homepage.md (Round 2 section); wasm gzip <= 180 KB; Rust unit tests proving graph-ranked ordering; node goldens + 100x determinism; zola 0.22.1 build; unittest discover; check-assemble.py + check-navigation.py on chromium/firefox/webkit; CLS + latency; screenshots to /home/alex/worktrees/wasm-r2-shots/; RESULT at /home/alex/worktrees/wasm-r2-RESULT.md.
- gtr/Gitea still unusable (no GITEA_TOKEN); tracked on GitHub PR 75 + Gitea issue #376 by orchestrator.

### Round 2 implementation notes (2026-12-20 ~16:20 CET)

- Crate: `scripts/assemble-wasm/` now wraps a real `terraphim_rolegraph::RoleGraph` (deps: `terraphim_rolegraph`, `terraphim_automata`, `terraphim_types` — same pattern as `scripts/explainer/rolegraph-wasm/`). Build dest moved to `crates/terraphim_rolegraph/wasm-assemble` in the core clone.
- `index_corpus` indexes `block:<id>` (title+text+href+role tags) and `role:<slug>` docs; `decide()` keeps the v0 rule table for role selection, then `query_graph` re-orders the authored candidates (rank desc, authored index as tiebreak). Exports: `assemble`, `suggest`, `stats`, `find_matches`, `version`.
- Policy v2: `role_query` per role authored so each resolves to its own concept id (e.g. "agent runtime" -> 205; literal "ai agents" resolves to 202 by design — typed text disambiguates builder vs runtime vocabulary). `block_docs`/`role_meta` generated by `scripts/assemble/sync_policy.py` from `content/roles/*.md`.
- Frontend: role strip moved into the hero (prominent bordered/glowing bar, `.role-strip`), engine indicator `#assembleEngine` (space reserved, `visibility:hidden` until applied), `#assembleSearchBtn` opens the popup; `window.__terraphimAsm` bridge (role/query/suggest) read by site.js which renders `#search-role-hint` + `#search-role-suggest` inside `#search-modal`.
- Tests: 21 cargo tests (incl. `graph_ordering_overturns_authored_order`), check-goldens.js extended (engine/graph evidence per fixture, 235/235 determinism, suggest scoping), goldens regenerated for graph order + 8 new ai-agents fixtures, check-assemble.py +13 new checks, test_assemble_static.py +3 tests.
- Pre-existing failure (environment): `test_hooks_execution_evidence.test_extracted_example_and_regressions` fails — `node` resolves to Bun which cannot run `node --test`; fails identically with all changes stashed.

### Follow-up session (2026-12-20 ~16:30 CET): firefox scroll guard

- **Scope**: orchestrator re-run showed check-assemble.py section 6 failing on firefox 5/5 ("guard: no swap after scroll"). Root cause: under `scroll-behavior: smooth` Firefox dispatches the first scroll event ~45 ms after `scrollTo()` — the delayed-WASM decision (load+23 ms) landed while scrollY was still 0 and before any scroll event, so neither the event latch nor `scrolledToStage()` saw the in-flight scroll.
- **Fix** (assemble.js): latch programmatic scroll *intent* — wrap `window.scroll/scrollTo/scrollBy`, `Element.prototype.scroll/scrollTo/scrollBy/scrollIntoView` and the `scrollTop` setter to call `mark()` (runs `defer`, so in place before any load-time scroll). Backstop `parkedAtTop()` replaces `scrolledToStage()`: auto reveal only when `scrollY <= 10` and within 10 px of the position at script start — covers anchor nav, scrollTop writes between frames, scroll anchoring and pre-script restores. Auto condition: `!explicit && !scrolled && parkedAtTop() && <=AUTO_MS`.
- **Layout**: bootstrap now generated — readable source `scripts/assemble/assemble.src.js`, `./scripts/assemble/build-js.sh` (bun --minify) writes `themes/WarpDrive/static/js/assemble.js`; gzip 1,936 B (budget 3 KB). New check 6c exercises the scrollTop-setter path; checks now 48.
- gtr/Gitea still unusable (no GITEA_TOKEN); tracked on GitHub PR 75.
