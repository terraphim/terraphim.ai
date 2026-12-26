#!/usr/bin/env python3
"""Browser checks for the assemble region on the built homepage.

Covers the spike acceptance criteria: no-JS/WASM-blocked default render,
chooser override + persistence, ?for=/utm/referrer/typed-text signals,
golden-set determinism in the real browser WASM build, signal privacy
(no request carries signals), CLS on mobile emulation, and decision
latency. Usage mirrors scripts/check-navigation.py.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright


REPO = Path(__file__).resolve().parent.parent
GOLDENS = json.loads((REPO / "scripts" / "assemble-golden.json").read_text())["fixtures"]
DEFAULT_LEAD = "The fastest way in: run the quickstart"
LEADS = {
    "rust-engineer": "Written in Rust and shipped as WASM",
    "platform-cto": "Local-first by construction",
    "ai-agent-builder": "grounded memory",
    "ai-agents": "Structured, deterministic entry points for AI agents",
    "system-operator": "Sub-millisecond search over runbooks",
    "analyst": "Connect the notes you already have",
}
# RoleGraph-ranked orders (authored lists are candidates; the graph decides).
EXPECTED_BLOCKS = {
    "rust-engineer": ["installation", "quickstart", "explainer"],
    "platform-cto": ["community", "quickstart", "releases"],
    "ai-agent-builder": ["quickstart", "editor", "explainer"],
    "ai-agents": ["quickstart", "capabilities", "mcp-server"],
    "system-operator": ["quickstart", "capabilities", "community"],
    "analyst": ["quickstart", "community", "capabilities"],
    "default": ["quickstart", "capabilities", "editor"],
}

GOLDEN_EVAL = """async (goldens) => {
  const m = await import('/assemble/wasm/terraphim_assemble_wasm.js');
  await m.default();
  const [th, pol] = await Promise.all([
    fetch('/assemble/thesaurus.json').then(r => r.text()),
    fetch('/assemble/policy.json').then(r => r.text()),
  ]);
  const e = new m.AssembleWasm(th, pol);
  return goldens.map(g => JSON.parse(e.assemble(JSON.stringify(g.signals))));
}"""

LATENCY_EVAL = """async (arg) => {
  const m = await import('/assemble/wasm/terraphim_assemble_wasm.js');
  await m.default();
  const [th, pol] = await Promise.all([
    fetch('/assemble/thesaurus.json').then(r => r.text()),
    fetch('/assemble/policy.json').then(r => r.text()),
  ]);
  const e = new m.AssembleWasm(th, pol);
  const t = [];
  for (let i = 0; i < 100; i++) {
    const t0 = performance.now();
    e.assemble(arg);
    t.push(performance.now() - t0);
  }
  t.sort((a, b) => a - b);
  return { mean: t.reduce((s, x) => s + x, 0) / t.length, p95: t[94], max: t[99] };
}"""

CLS_INIT = """
window.__cls = 0;
new PerformanceObserver(list => {
  for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value;
}).observe({type: 'layout-shift', buffered: true});
"""


def lead_of(page):
    el = page.query_selector("#assembleStage .assemble-lead")
    return el.text_content().strip() if el else None


def blocks_of(page):
    return page.eval_on_selector_all(
        "#assembleStage .assemble-card", "els => els.map(e => e.dataset.block)")


def wait_variant(page, marker, timeout=8000):
    page.wait_for_function(
        "m => { const el = document.querySelector('#assembleStage .assemble-lead');"
        " return el && el.textContent.includes(m); }",
        arg=marker, timeout=timeout)


def run(args):
    report = {"checkedAt": datetime.now(timezone.utc).isoformat(),
              "baseUrl": args.base_url, "browser": args.browser,
              "checks": [], "errors": []}
    check = lambda name, ok, detail="": report["checks"].append(
        {"name": name, "ok": bool(ok), "detail": str(detail)}) or (
        None if ok else report["errors"].append(f"{name}: {detail}"))

    with sync_playwright() as pw:
        browser = getattr(pw, args.browser).launch()
        report["browserVersion"] = browser.version
        base = args.base_url.rstrip("/")

        # ---- 1. No JavaScript: default page, all variants in source ----
        ctx = browser.new_context(java_script_enabled=False)
        page = ctx.new_page()
        page.goto(base + "/", wait_until="load")
        html = page.content()
        check("no-js: default lead visible", DEFAULT_LEAD in (lead_of(page) or ""))
        variants = ["default", "rust-engineer", "platform-cto",
                    "ai-agent-builder", "ai-agents", "system-operator", "analyst"]
        check("no-js: all variants in HTML",
              all(f'data-assemble-variant="{v}"' in html for v in variants))
        ctx.close()

        # ---- 2. WASM blocked: exactly today's page ----
        ctx = browser.new_context()
        page = ctx.new_page()
        page_errors = []
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.route("**/assemble/wasm/*.wasm", lambda r: r.abort())
        page.goto(base + "/?for=rust", wait_until="load")
        time.sleep(2.5)
        check("wasm-blocked: default lead remains", DEFAULT_LEAD in (lead_of(page) or ""))
        check("wasm-blocked: no page errors", not page_errors, page_errors[:3])
        # Chooser still applies an explicit pick without WASM.
        page.select_option("#assembleRole", "rust-engineer")
        wait_variant(page, LEADS["rust-engineer"], timeout=3000)
        check("wasm-blocked: chooser still reveals variant",
              LEADS["rust-engineer"] in (lead_of(page) or ""))
        page.select_option("#assembleRole", "default")
        page.wait_for_function(
            "el => document.querySelector('#assembleStage .assemble-lead')"
            f".textContent.includes({json.dumps(DEFAULT_LEAD)})", timeout=3000)
        ctx.close()

        # ---- 3. ?for= signal ----
        ctx = browser.new_context()
        page = ctx.new_page()
        requests = []
        page.on("request", lambda r: requests.append(
            {"url": r.url, "method": r.method, "type": r.resource_type, "post": r.post_data}))
        console_errors = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console_errors.append(str(e)))
        page.goto(base + "/?for=rust", wait_until="load")
        wait_variant(page, LEADS["rust-engineer"])
        d = page.evaluate("() => window.__terraphimAssemble")
        check("for-param: role", d["role"] == "rust-engineer", d)
        check("for-param: trace present", any(t.startswith("r2:") for t in d["trace"]), d["trace"])
        check("for-param: block order", blocks_of(page) == EXPECTED_BLOCKS["rust-engineer"],
              blocks_of(page))
        # Round 2: the decision must carry real RoleGraph evidence.
        check("rolegraph: engine id", d.get("engine") == "terraphim_rolegraph", d.get("engine"))
        check("rolegraph: populated graph",
              d.get("graph_nodes", 0) > 0 and d.get("graph_edges", 0) > 0
              and d.get("graph_docs", 0) > 0,
              {k: d.get(k) for k in ("graph_nodes", "graph_edges", "graph_docs")})
        check("rolegraph: non-zero block ranks",
              any(v > 0 for v in (d.get("block_ranks") or {}).values()), d.get("block_ranks"))
        check("rolegraph: matched concepts",
              len(d.get("matched_concepts") or []) > 0, d.get("matched_concepts"))
        check("rolegraph: graph trace lines",
              any(t.startswith("g1:") for t in d["trace"])
              and any(t.startswith("g2:") for t in d["trace"]), d["trace"])
        # The indicator must be visible inside the Start here region.
        ind = page.query_selector("#assembleEngine")
        ind_txt = (ind.text_content() or "") if ind else ""
        check("indicator: visible after decision",
              ind is not None and "Powered by Terraphim RoleGraph" in ind_txt
              and "nodes" in ind_txt and "edges" in ind_txt and ind.is_visible(),
              ind_txt)
        # The styled selector must be inside the first viewport.
        box = page.eval_on_selector(".role-strip",
            "el => { const r = el.getBoundingClientRect(); return {top: r.top, h: r.height, vis: getComputedStyle(el).visibility}; }")
        check("selector: in first viewport (desktop)",
              box["top"] >= -1 and box["top"] + box["h"] <= page.viewport_size["height"],
              box)
        latency_for = d["ms"]["decide"] + d["ms"]["dom"]
        # Chooser beats inferred signals, in 100% of cases (single-shot per browser here,
        # 100% guarantee is structural: r1 early-returns before scoring).
        page.select_option("#assembleRole", "analyst")
        wait_variant(page, LEADS["analyst"])
        d = page.evaluate("() => window.__terraphimAssemble")
        check("chooser overrides ?for=", d["role"] == "analyst" and d["score"] == 100, d)
        check("chooser override: lead swapped", LEADS["analyst"] in (lead_of(page) or ""))
        # Persistence: reload bare / -> stored choice restores widget and applies.
        page.goto(base + "/", wait_until="load")
        wait_variant(page, LEADS["analyst"])
        check("persistence: role applied after reload",
              LEADS["analyst"] in (lead_of(page) or ""))
        check("persistence: chooser widget restored",
              page.eval_on_selector("#assembleRole", "el => el.value") == "analyst")
        # Typed text (visitor-initiated).
        page.select_option("#assembleRole", "default")
        page.fill("#assembleText", "kubernetes runbook")
        wait_variant(page, LEADS["system-operator"], timeout=6000)
        d = page.evaluate("() => window.__terraphimAssemble")
        check("typed text: role", d["role"] == "system-operator", d)
        check("typed text: r5 trace", any(t.startswith("r5:") for t in d["trace"]), d["trace"])
        # Privacy: nothing carrying signals may leave the browser.
        secrets = ["kubernetes", "runbook", "analyst", "system-operator", "rust-engineer"]
        leaks = [r for r in requests
                 if any(s in (r["url"] + (r["post"] or "")) for s in secrets)
                 and r["type"] != "document"]
        check("privacy: no off-page request carries signals", not leaks,
              [r["url"] for r in leaks][:5])
        check("console: no errors", not console_errors, console_errors[:5])
        ctx.close()

        # ---- 4. utm_content + referrer host ----
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(base + "/?utm_content=exec", wait_until="load")
        wait_variant(page, LEADS["platform-cto"])
        d = page.evaluate("() => window.__terraphimAssemble")
        check("utm: role+trace", d["role"] == "platform-cto"
              and any(t.startswith("r3:") for t in d["trace"]), d["trace"])
        page.goto(base + "/", referer="https://github.com/terraphim/terraphim-ai", wait_until="load")
        wait_variant(page, LEADS["rust-engineer"])
        d = page.evaluate("() => window.__terraphimAssemble")
        check("referrer host: role+trace", d["role"] == "rust-engineer"
              and any(t.startswith("r4:") for t in d["trace"]), d["trace"])
        ctx.close()

        # ---- 4b. ai-agents role via ?for= aliases + role-scoped search popup ----
        ctx = browser.new_context()
        page = ctx.new_page()
        for param in ("ai-agents", "mcp"):
            page.goto(base + f"/?for={param}", wait_until="load")
            wait_variant(page, LEADS["ai-agents"])
            d = page.evaluate("() => window.__terraphimAssemble")
            check(f"for={param}: role ai-agents", d["role"] == "ai-agents", d)
            check(f"for={param}: block order",
                  blocks_of(page) == EXPECTED_BLOCKS["ai-agents"], blocks_of(page))
        # Search popup integration: role hint + RoleGraph-ranked suggestions.
        page.keyboard.press("Control+k")
        page.wait_for_selector("#search-modal.is-active", timeout=3000)
        hint = page.query_selector("#search-role-hint")
        check("search: role hint visible",
              hint is not None and hint.is_visible()
              and "ai agents" in (hint.text_content() or "").lower(),
              hint.text_content() if hint else None)
        sugg = page.eval_on_selector_all(
            "#search-role-suggest .search-role-suggest-link",
            "els => els.map(e => ({href: e.getAttribute('href'), text: e.textContent}))")
        check("search: role suggestions present",
              len(sugg) >= 1 and all(x["href"] for x in sugg), sugg)
        # Typing feeds the popup; existing elasticlunr results still render
        # and the thesaurus term keeps RoleGraph suggestions populated.
        page.fill("#search", "mcp")
        page.wait_for_selector(".search-results__items .search-result", timeout=5000)
        check("search: elasticlunr results still work", True)
        sugg2 = page.eval_on_selector_all(
            "#search-role-suggest .search-role-suggest-link", "els => els.length")
        check("search: suggestions update while typing", sugg2 >= 1, sugg2)
        page.keyboard.press("Escape")
        check("search: Escape closes popup",
              page.eval_on_selector("#search-modal",
                  "el => !el.classList.contains('is-active')"))
        # The role strip's magnifier opens the same popup.
        page.click("#assembleSearchBtn")
        page.wait_for_selector("#search-modal.is-active", timeout=3000)
        check("search: role-strip button opens popup", True)
        page.keyboard.press("Escape")
        ctx.close()

        # ---- 4c. Selector visible in the first viewport on mobile ----
        ctx = browser.new_context(viewport={"width": 390, "height": 844},
                                  is_mobile=True, has_touch=True)
        page = ctx.new_page()
        page.goto(base + "/", wait_until="load")
        box = page.eval_on_selector(".role-strip",
            "el => { const r = el.getBoundingClientRect(); return {top: r.top, h: r.height}; }")
        check("selector: in first viewport (mobile)",
              box["top"] >= -1 and box["top"] + box["h"] <= 844, box)
        ctx.close()

        # ---- 5. Golden-set conformance + determinism in-browser ----
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(base + "/", wait_until="load")
        out1 = page.evaluate(GOLDEN_EVAL, GOLDENS)
        out2 = page.evaluate(GOLDEN_EVAL, GOLDENS)
        mism = [(f["name"], o, f["expect"]) for f, o in zip(GOLDENS, out1)
                if o["role"] != f["expect"]["role"] or o["blocks"] != f["expect"]["blocks"]
                or o["score"] != f["expect"]["score"]]
        check(f"goldens: {len(GOLDENS)} fixtures match", not mism, mism[:3])
        check("goldens: repeated run byte-identical", out1 == out2)
        latency = page.evaluate(LATENCY_EVAL, json.dumps(GOLDENS[0]["signals"]))
        check("decision latency p95 < 50ms (browser)", latency["p95"] < 50, latency)
        report["latency"] = {"inWasmDecide": latency,
                             "wasmReadyToDom_ms": latency_for}
        ctx.close()

        # ---- 6. No swap once the visitor scrolled to the region ----
        # WASM arrives inside its 1.8s load budget but after a scroll:
        # the decision is computed (trace available) yet never revealed.
        ctx = browser.new_context()
        page = ctx.new_page()
        def slow_wasm(route):
            time.sleep(1.3)
            route.continue_()
        page.route("**/assemble/wasm/terraphim_assemble_wasm.js", slow_wasm)
        # Scroll at the load event inside the browser — independent of the
        # route-handler sleep blocking this driver thread.
        ctx.add_init_script("""
          window.addEventListener('load', () => {
            const el = document.getElementById('assembleStage');
            if (el) window.scrollTo(0, el.offsetTop + 20);
          });""")
        page.goto(base + "/?for=rust", wait_until="load")
        page.wait_for_timeout(3000)
        d = page.evaluate("() => window.__terraphimAssemble")
        check("guard: decision computed", d and d["role"] == "rust-engineer", d)
        check("guard: no swap after scroll", DEFAULT_LEAD in (lead_of(page) or ""))
        ctx.close()

        # ---- 6b. Scroll intent before the decision also suppresses swap ----
        # A wheel/keyboard scroll that starts while WASM is still loading
        # (scroll position not yet near the stage) must suppress the auto
        # reveal — the guard latches on intent, not only on position.
        ctx = browser.new_context()
        page = ctx.new_page()
        page.route("**/assemble/wasm/terraphim_assemble_wasm.js", slow_wasm)
        ctx.add_init_script("""
          window.addEventListener('DOMContentLoaded', () => {
            window.dispatchEvent(new WheelEvent('wheel', {deltaY: 480}));
            window.dispatchEvent(new KeyboardEvent('keydown', {key: 'PageDown'}));
          });""")
        page.goto(base + "/?for=rust", wait_until="load")
        page.wait_for_timeout(3000)
        d = page.evaluate("() => window.__terraphimAssemble")
        check("guard: decision computed (scroll intent)",
              d and d["role"] == "rust-engineer", d)
        check("guard: no swap after scroll intent",
              DEFAULT_LEAD in (lead_of(page) or ""))
        ctx.close()

        # ---- 6c. scrollTop-write scroll also suppresses the swap ----
        # A programmatic scroll via the scrollTop setter (no scrollTo call)
        # is caught by the setter wrap / position-delta backstop.
        ctx = browser.new_context()
        page = ctx.new_page()
        page.route("**/assemble/wasm/terraphim_assemble_wasm.js", slow_wasm)
        ctx.add_init_script("""
          window.addEventListener('load', () => {
            const el = document.getElementById('assembleStage');
            if (el) document.scrollingElement.scrollTop = el.offsetTop + 20;
          });""")
        page.goto(base + "/?for=rust", wait_until="load")
        page.wait_for_timeout(3000)
        d = page.evaluate("() => window.__terraphimAssemble")
        check("guard: decision computed (scrollTop write)",
              d and d["role"] == "rust-engineer", d)
        check("guard: no swap after scrollTop write",
              DEFAULT_LEAD in (lead_of(page) or ""))
        ctx.close()

        # ---- 6d. WASM slower than its load budget: pure default page ----
        ctx = browser.new_context()
        page = ctx.new_page()
        def very_slow_wasm(route):
            time.sleep(3.0)
            route.continue_()
        page.route("**/assemble/wasm/terraphim_assemble_wasm.js", very_slow_wasm)
        page.goto(base + "/?for=rust", wait_until="load")
        page.wait_for_timeout(4500)
        d = page.evaluate("() => window.__terraphimAssemble")
        check("slow-wasm: no decision (load timeout)", d is None, d)
        check("slow-wasm: default lead remains", DEFAULT_LEAD in (lead_of(page) or ""))
        ctx.close()

        # ---- 7. CLS on mobile emulation ----
        for label, url in (("new", base + "/"), ("new-for", base + "/?for=rust")):
            ctx = browser.new_context(viewport={"width": 390, "height": 844},
                                      is_mobile=True, has_touch=True)
            ctx.add_init_script(CLS_INIT)
            page = ctx.new_page()
            page.goto(url, wait_until="load")
            page.wait_for_timeout(3500)
            report.setdefault("cls", {})[label] = page.evaluate("() => window.__cls")
            ctx.close()
        if args.baseline_url:
            ctx = browser.new_context(viewport={"width": 390, "height": 844},
                                      is_mobile=True, has_touch=True)
            ctx.add_init_script(CLS_INIT)
            page = ctx.new_page()
            page.goto(args.baseline_url.rstrip("/") + "/", wait_until="load")
            page.wait_for_timeout(3500)
            report["cls"]["baseline"] = page.evaluate("() => window.__cls")
            ctx.close()
            delta = report["cls"]["new-for"] - report["cls"]["baseline"]
            check("CLS added <= 0.01 vs baseline", delta <= 0.01,
                  {"delta": delta, **report["cls"]})
        else:
            check("CLS on / with adaptation <= 0.01", report["cls"]["new-for"] <= 0.01,
                  report["cls"])

        browser.close()

    report["passed"] = not report["errors"]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--baseline-url", default=None,
                        help="optional baseline build URL for CLS comparison")
    parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"), required=True)
    parser.add_argument("--artifacts", type=Path, required=True)
    args = parser.parse_args()
    args.artifacts.mkdir(parents=True, exist_ok=True)
    report = run(args)
    (args.artifacts / f"assemble-{args.browser}.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps({"browser": args.browser, "passed": report["passed"],
                      "checks": len(report["checks"]), "errors": report["errors"][:10],
                      "latency": report.get("latency"), "cls": report.get("cls")}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
