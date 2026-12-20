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
  }

  // 2. determinism: every fixture decided 4x -> byte-identical JSON
  {
    let identical = true;
    for (const f of goldens.fixtures) {
      const arg = JSON.stringify(f.signals);
      const first = engine.assemble(arg);
      for (let i = 0; i < 3; i++) {
        if (engine.assemble(arg) !== first) identical = false;
      }
    }
    eq("determinism: 4x identical across all fixtures", identical, true);
  }

  // 3. find_matches export used by the Tier-2 grounding check
  {
    const m = JSON.parse(engine.find_matches("kubernetes runbook"));
    eq("find_matches returns concept ids", m.map((x) => x.id), [203, 203]);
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
