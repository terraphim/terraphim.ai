#!/usr/bin/env node
/* Conformance + determinism check for the assemble WASM bundle.
 * Runs the real compiled crate (nodejs target, no mocks) against the
 * golden signal sets in scripts/assemble-golden.json, then proves
 * byte-identical decisions across repeated runs, then reports latency.
 * Usage: node scripts/assemble/check-goldens.js
 */
"use strict";

const fs = require("fs");
const path = require("path");
const { performance } = require("perf_hooks");

const root = path.join(__dirname, "..", "..");
const wasm = require(path.join(__dirname, "wasm-node", "terraphim_assemble_wasm.js"));
const thesaurus = fs.readFileSync(path.join(root, "static", "assemble", "thesaurus.json"), "utf8");
const policy = fs.readFileSync(path.join(root, "static", "assemble", "policy.json"), "utf8");
const goldens = JSON.parse(
  fs.readFileSync(path.join(root, "scripts", "assemble-golden.json"), "utf8")
);

let failures = 0;
function eq(name, actual, expected) {
  const a = JSON.stringify(actual);
  const e = JSON.stringify(expected);
  if (a === e) {
    console.log(`  ok   ${name}`);
  } else {
    failures += 1;
    console.log(`  FAIL ${name}\n       expected ${e}\n       actual   ${a}`);
  }
}

function main() {
  const engine = new wasm.AssembleWasm(thesaurus, policy);

  // 0. the bundle must be the real terraphim_rolegraph build
  {
    const stats = JSON.parse(engine.stats());
    eq("stats: graph documents indexed", stats.documents >= 12, true);
    eq("stats: graph nodes", stats.nodes > 0, true);
    eq("stats: graph edges", stats.edges > 0, true);
  }

  // 1. golden conformance: role, score, blocks, non-empty trace
  for (const f of goldens.fixtures) {
    const d = JSON.parse(engine.assemble(JSON.stringify(f.signals)));
    eq(`${f.name}: role`, d.role, f.expect.role);
    eq(`${f.name}: score`, d.score, f.expect.score);
    eq(`${f.name}: blocks`, d.blocks, f.expect.blocks);
    if (!Array.isArray(d.trace) || d.trace.length === 0) {
      failures += 1;
      console.log(`  FAIL ${f.name}: empty trace`);
    }
    if (!d.trace.some((t) => t.startsWith("win:") || t.startsWith("r9:"))) {
      failures += 1;
      console.log(`  FAIL ${f.name}: trace missing verdict`);
    }
    // RoleGraph evidence in every decision
    eq(`${f.name}: engine`, d.engine, "terraphim_rolegraph");
    if (d.graph_nodes <= 0 || d.graph_edges <= 0) {
      failures += 1;
      console.log(`  FAIL ${f.name}: graph not populated (${d.graph_nodes} nodes, ${d.graph_edges} edges)`);
    }
    if (f.expect.role !== "default") {
      // A role decision must carry graph-ranked evidence for its blocks
      if (!d.block_ranks || Object.keys(d.block_ranks).length === 0) {
        failures += 1;
        console.log(`  FAIL ${f.name}: no block_ranks`);
      }
      if (!Object.values(d.block_ranks || {}).some((r) => r > 0)) {
        failures += 1;
        console.log(`  FAIL ${f.name}: all-zero block_ranks`);
      }
      if (!d.trace.some((t) => t.startsWith("g1:"))) {
        failures += 1;
        console.log(`  FAIL ${f.name}: trace missing rolegraph query line`);
      }
      // every decided block must be a candidate of the decided role
      const authored = JSON.parse(policy).blocks[f.expect.role] || [];
      if (!d.blocks.every((b) => authored.includes(b))) {
        failures += 1;
        console.log(`  FAIL ${f.name}: block outside role candidates ${JSON.stringify(d.blocks)}`);
      }
      // and the decided order must follow block_ranks desc
      const sorted = [...d.blocks].every((b, i, a) =>
        i === 0 || (d.block_ranks[a[i - 1]] || 0) >= (d.block_ranks[b] || 0) ||
        (d.block_ranks[a[i - 1]] || 0) === (d.block_ranks[b] || 0));
      if (!sorted) {
        failures += 1;
        console.log(`  FAIL ${f.name}: order violates graph ranks`);
      }
    }
  }

  // 2. determinism: the full fixture suite replayed to 100+ decisions,
  // byte-identical JSON (role, blocks, ranks, trace included)
  {
    let identical = true;
    const baseline = goldens.fixtures.map((f) =>
      engine.assemble(JSON.stringify(f.signals)));
    const ROUNDS = Math.ceil(100 / goldens.fixtures.length) + 1;
    for (let r = 0; r < ROUNDS; r++) {
      goldens.fixtures.forEach((f, i) => {
        if (engine.assemble(JSON.stringify(f.signals)) !== baseline[i]) identical = false;
      });
    }
    const n = baseline.length * (ROUNDS + 1);
    eq(`determinism: ${n}/${n} identical across all fixtures`, identical, true);
  }

  // 3. find_matches export used by the Tier-2 grounding check
  {
    const m = JSON.parse(engine.find_matches("kubernetes runbook"));
    eq("find_matches returns concept ids", m.map((x) => x.id), [203, 203]);
  }

  // 4. suggest export: role-scoped, graph-ranked block suggestions
  {
    const s = JSON.parse(engine.suggest("mcp", "ai-agents", 3));
    eq("suggest returns items", s.length > 0, true);
    eq("suggest items have metadata", s.every((x) => x.title && x.href && x.graph_rank >= 0), true);
    const aia = JSON.parse(policy).blocks["ai-agents"];
    eq("suggest scopes role-authored blocks first",
      aia.includes(s[0].block), true);
    const none = JSON.parse(engine.suggest("zzz no thesaurus term zzz", null, 3));
    eq("suggest empty for unmatched text", none.length, 0);
  }

  // 4. decision latency (Node) — report mean/p95 over the full fixture set
  {
    const ROUNDS = 20;
    const times = [];
    for (let r = 0; r < ROUNDS; r++) {
      for (const f of goldens.fixtures) {
        const arg = JSON.stringify(f.signals);
        const t0 = performance.now();
        engine.assemble(arg);
        times.push(performance.now() - t0);
      }
    }
    times.sort((a, b) => a - b);
    const mean = times.reduce((s, t) => s + t, 0) / times.length;
    const p95 = times[Math.floor(times.length * 0.95)];
    console.log(
      `\n  decision latency (Node, n=${times.length}): mean ${mean.toFixed(3)} ms, p95 ${p95.toFixed(3)} ms`
    );
    eq("decision latency p95 < 50 ms", p95 < 50, true);
  }

  console.log(failures === 0 ? "\nALL CHECKS PASSED" : `\n${failures} FAILURES`);
  process.exit(failures === 0 ? 0 : 1);
}

main();
