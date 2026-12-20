//! `terraphim-assemble-wasm`: per-visitor page assembly as a deterministic
//! Rust rule table compiled to WASM.
//!
//! The semantic layer is `terraphim_automata`'s `CompiledMatcher` over the
//! visitor-roles thesaurus (Aho-Corasick LeftmostLongest, ASCII
//! case-insensitive). The decision layer is a pure-Rust rule table — no
//! interpreter — so identical signals always produce an identical
//! `{role, score, blocks[], trace[]}` decision.

mod decision;

use decision::{decide, Policy, Signals};
use terraphim_automata::{load_thesaurus_from_json, CompiledMatcher, MatcherOptions};
use wasm_bindgen::prelude::*;

#[wasm_bindgen(start)]
pub fn init() {
    console_error_panic_hook::set_once();
    // Warn only: debug logging can echo visitor-typed text.
    wasm_logger::init(wasm_logger::Config::new(log::Level::Warn));
    log::info!("Terraphim assemble WASM bindings initialized");
}

/// Compiled matcher + loaded policy. Construct once, call `assemble`
/// per decision.
#[wasm_bindgen]
pub struct AssembleWasm {
    matcher: CompiledMatcher,
    policy: Policy,
}

#[wasm_bindgen]
impl AssembleWasm {
    /// Build from the visitor-roles thesaurus JSON and the policy JSON.
    #[wasm_bindgen(constructor)]
    pub fn new(thesaurus_json: &str, policy_json: &str) -> Result<AssembleWasm, JsValue> {
        let thesaurus = load_thesaurus_from_json(thesaurus_json)
            .map_err(|e| JsValue::from_str(&format!("thesaurus: {e}")))?;
        let matcher = CompiledMatcher::from_thesaurus(&thesaurus, MatcherOptions::default())
            .map_err(|e| JsValue::from_str(&format!("matcher: {e}")))?;
        let policy: Policy = serde_json::from_str(policy_json)
            .map_err(|e| JsValue::from_str(&format!("policy: {e}")))?;
        Ok(AssembleWasm { matcher, policy })
    }

    /// Decide the variant for a signals JSON object:
    /// `{chooser, for_param, utm_content, referrer_host, text}` ->
    /// `{role, score, blocks[], trace[]}`.
    ///
    /// Deterministic: same inputs, same output, including the trace.
    pub fn assemble(&self, signals_json: &str) -> Result<String, JsValue> {
        let signals: Signals = serde_json::from_str(signals_json)
            .map_err(|e| JsValue::from_str(&format!("signals: {e}")))?;
        let matched = match signals.text.as_deref().map(str::trim).filter(|t| !t.is_empty()) {
            Some(text) => self
                .matcher
                .find_matches(text, false)
                .map_err(|e| JsValue::from_str(&format!("match: {e}")))?
                .into_iter()
                .map(|m| (m.normalized_term.id, m.normalized_term.value.to_string()))
                .collect::<Vec<(u64, String)>>(),
            None => Vec::new(),
        };
        serde_json::to_string(&decide(&self.policy, &signals, &matched))
            .map_err(|e| JsValue::from_str(&format!("serialise: {e}")))
    }

    /// Concept matches in free text: `[{id, nterm}]`. Used by the Tier-2
    /// grounding check, which must show that every concept in generated
    /// text already appears in the supplied authored blocks.
    pub fn find_matches(&self, text: &str) -> Result<String, JsValue> {
        let out: Vec<serde_json::Value> = self
            .matcher
            .find_matches(text, false)
            .map_err(|e| JsValue::from_str(&format!("match: {e}")))?
            .into_iter()
            .map(|m| {
                serde_json::json!({
                    "id": m.normalized_term.id,
                    "nterm": m.normalized_term.value.to_string(),
                })
            })
            .collect();
        serde_json::to_string(&out).map_err(|e| JsValue::from_str(&format!("serialise: {e}")))
    }
}

#[wasm_bindgen]
pub fn version() -> String {
    format!("terraphim_assemble v{}", env!("CARGO_PKG_VERSION"))
}
