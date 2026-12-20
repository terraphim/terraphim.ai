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
