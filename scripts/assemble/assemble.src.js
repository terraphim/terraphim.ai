// terraphim.ai "Start here" — deterministic per-visitor assembly.
// All signals are read locally and never leave the browser. The default
// variant is already in the HTML; this script only reveals/reorders
// pre-rendered blocks inside the reserved stage. Any failure (JS,
// fetch, WASM, timeout, no match) leaves the page exactly as built.
(() => {
  const stage = document.getElementById('assembleStage');
  const sel = document.getElementById('assembleRole');
  const input = document.getElementById('assembleText');
  if (!stage || !sel) return;

  const KEY = 'terraphim.role';          // localStorage only, per spec
  const BASE = '/assemble/';
  const t0 = performance.now();
  const AUTO_MS = 2000;                  // auto-adapt only within 2 s
  let asm = null, pendingExplicit = null;

  // A swap once the visitor has started scrolling is never allowed.
  // Human intent latches on the first scroll/wheel/touch/key event.
  // Programmatic intent is wrapped: under `scroll-behavior: smooth` a
  // scrollTo()/scrollIntoView() can still be animating — or not yet have
  // dispatched its first scroll event (Firefox queues it tens of ms) —
  // when the delayed WASM decision lands. This script runs before load
  // (defer), so the wrappers are in place ahead of any load-time scroll.
  // `parkedAtTop()` is the backstop for scrolls driven without an
  // observable call or event (anchor nav, scrollTop writes between
  // frames, scroll anchoring, pre-script restores): any position change
  // beyond a few px, or any non-top position, counts as scrolled.
  let scrolled = false;
  const mark = () => { scrolled = true; };
  const opts = { passive: true, once: true };
  for (const ev of ['scroll', 'wheel', 'touchmove']) addEventListener(ev, mark, opts);
  addEventListener('keydown', (e) => {
    const tag = e.target && e.target.tagName;
    if (tag !== 'INPUT' && tag !== 'TEXTAREA' && tag !== 'SELECT'
        && ['PageDown', 'PageUp', 'ArrowDown', 'ArrowUp', ' ', 'Home', 'End']
          .indexOf(e.key) !== -1) mark();
  });
  const y0 = window.scrollY;
  const wrap = (o, k) => {
    const f = o[k];
    if (typeof f === 'function') {
      o[k] = function () { mark(); return f.apply(this, arguments); };
    }
  };
  for (const k of ['scroll', 'scrollTo', 'scrollBy']) wrap(window, k);
  if (window.Element) {
    for (const k of ['scroll', 'scrollTo', 'scrollBy', 'scrollIntoView']) {
      wrap(Element.prototype, k);
    }
    const st = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollTop');
    if (st && st.set) {
      Object.defineProperty(Element.prototype, 'scrollTop', {
        get: st.get, enumerable: st.enumerable, configurable: true,
        set(v) { mark(); st.set.call(this, v); },
      });
    }
  }
  const parkedAtTop = () =>
    window.scrollY <= 10 && Math.abs(window.scrollY - y0) <= 10;

  const params = new URLSearchParams(location.search);
  const stored = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  // Restore the visible chooser from the remembered choice.
  {
    const s = stored();
    if (s && [...sel.options].some((o) => o.value === s)) sel.value = s;
  }
  const refHost = () => {
    try { return document.referrer ? new URL(document.referrer).host : null; }
    catch (e) { return null; }
  };
  const signals = () => ({
    chooser: sel.value !== 'default' ? sel.value : stored(),
    for_param: params.get('for'),
    utm_content: params.get('utm_content'),
    referrer_host: refHost(),
    text: input && input.value.trim() ? input.value.trim() : null,
  });

  // Reveal one pre-rendered variant; order/filter cards by decision.blocks.
  const render = (role, blocks) => {
    const tpl = document.querySelector(
      'template[data-assemble-variant="' + CSS.escape(role) + '"]');
    if (!tpl) return false;
    const frag = tpl.content.cloneNode(true);
    const wrap = frag.querySelector('.assemble-cards');
    if (wrap && blocks && blocks.length) {
      const order = new Map(blocks.map((b, i) => [b, i]));
      const cards = [...wrap.children]
        .sort((a, b) => (order.get(a.dataset.block) ?? 99) - (order.get(b.dataset.block) ?? 99))
        .filter(c => order.has(c.dataset.block));
      wrap.replaceChildren(...cards);
    }
    stage.replaceChildren(frag);
    return true;
  };

  // "Powered by Terraphim RoleGraph" line: space is reserved in the
  // markup; shown only once a decision has been applied to the stage.
  const engine = document.getElementById('assembleEngine');
  const showEngine = (d) => {
    if (!engine || d.engine !== 'terraphim_rolegraph') return;
    engine.textContent = 'Powered by Terraphim RoleGraph · ' + d.graph_nodes +
      ' nodes · ' + d.graph_edges + ' edges · ' + d.ms.decide + ' ms';
    engine.classList.add('is-on');
    engine.removeAttribute('aria-hidden');
  };

  const decideAndApply = (explicit) => {
    try {
      const ta = performance.now();
      const d = JSON.parse(asm.assemble(JSON.stringify(signals())));
      const tb = performance.now();
      const auto = !explicit && !scrolled && parkedAtTop()
        && (performance.now() - t0) <= AUTO_MS;
      d.ms = { decide: +(tb - ta).toFixed(3), dom: +(performance.now() - tb).toFixed(3) };
      if ((explicit || auto) && render(d.role, d.blocks)) {
        showEngine(d);
        // site.js bridge: role + graph-ranked suggestions (local only).
        window.__terraphimAsm = {
          role: d.role,
          query: d.query,
          suggest: (q, n) => JSON.parse(asm.suggest(q, d.role, n || 3)),
        };
      }
      window.__terraphimAssemble = d;      // console-retrievable trace
      console.info('[terraphim assemble]', JSON.stringify(d));
      if (d.role !== 'default') tier2(d);
    } catch (e) { /* keep default page */ }
  };

  // Fallback reveal for an explicit chooser pick when WASM is unavailable:
  // the chosen role is already a decision, so no scoring is required.
  const renderChooserOnly = () => {
    if (sel.value === 'default') render('default', null);
    else render(sel.value, null);
  };

  const idle = window.requestIdleCallback || ((f) => setTimeout(f, 50));
  idle(() => {
    const timeout = new Promise((_, rej) => setTimeout(() => rej(new Error('assemble timeout')), 1800));
    const load = (async () => {
      const m = await import(BASE + 'wasm/terraphim_assemble_wasm.js');
      await m.default();
      const [thesaurus, policy] = await Promise.all([
        fetch(BASE + 'thesaurus.json').then((r) => r.text()),
        fetch(BASE + 'policy.json').then((r) => r.text()),
      ]);
      return new m.AssembleWasm(thesaurus, policy);
    })();
    Promise.race([load, timeout]).then((w) => {
      asm = w;
      const s = signals();
      if (pendingExplicit) { run(pendingExplicit); pendingExplicit = null; }
      else if (s.chooser || s.for_param || s.utm_content || s.referrer_host) decideAndApply(false);
    }).catch(() => { /* no WASM -> today's page */ });
  });

  const run = (explicit) => {
    if (asm) decideAndApply(explicit);
    else if (explicit) pendingExplicit = true;
  };

  sel.addEventListener('change', () => {
    try {
      if (sel.value === 'default') localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, sel.value);
    } catch (e) { /* private mode etc. */ }
    if (asm) decideAndApply(true); else renderChooserOnly();
  });

  if (input) {
    let deb;
    input.addEventListener('input', () => {
      clearTimeout(deb);
      deb = setTimeout(() => run(true), 450);   // typed text is visitor-initiated
    });
  }

  // The strip's magnifier opens the search popup (role hint + ranked
  // suggestions handled by site.js via window.__terraphimAsm).
  const searchBtn = document.getElementById('assembleSearchBtn');
  if (searchBtn) {
    searchBtn.addEventListener('click', () => {
      const modal = document.getElementById('search-modal');
      if (!modal) return;
      modal.classList.add('is-active');
      const q = modal.querySelector('#search');
      if (q) { q.dispatchEvent(new Event('input')); q.focus(); }
    });
  }

  // ---- Tier 2 (off by default; Chrome built-in Prompt API, on-device only).
  // Enabled only by ?tier2=1 or localStorage terraphim.tier2=1. Never
  // triggers a model download: proceeds only when availability()==='available'.
  const tier2Flag = params.get('tier2') === '1'
    || (() => { try { return localStorage.getItem('terraphim.tier2') === '1'; } catch (e) { return false; } })();
  const tier2 = (d) => {
    if (!tier2Flag || !self.LanguageModel) return;
    import('/js/assemble-tier2.js').then((t) => t.run(stage, asm)).catch(() => {});
  };
})();
