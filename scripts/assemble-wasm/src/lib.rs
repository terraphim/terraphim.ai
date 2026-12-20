//! `terraphim-assemble-wasm`: per-visitor page assembly driven by a real
//! `terraphim_rolegraph::RoleGraph` compiled to WASM.
//!
//! At construction the whole homepage corpus (every card across all
//! role variants plus the role concept descriptions) is indexed into
//! the graph. Each decision is a real `query_graph` call — Aho-Corasick
//! `LeftmostLongest` matching over the visitor-roles thesaurus,
//! `magic_pair` edges and `node.rank + edge.rank + doc_hash` ranking —
//! not a lookup table. The deterministic rule table only decides the
//! role; the graph decides the block order.

mod decision;

use decision::{decide, index_corpus, suggest_blocks, Policy, Signals};
use terraphim_automata::load_thesaurus_from_json;
use terraphim_rolegraph::RoleGraph;
use terraphim_types::RoleName;
use wasm_bindgen::prelude::*;

#[wasm_bindgen(start)]
pub fn init() {
    console_error_panic_hook::set_once();
    // Warn only: debug logging can echo visitor-typed text.
    wasm_logger::init(wasm_logger::Config::new(log::Level::Warn));
    log::info!("Terraphim assemble WASM bindings initialized");
}

/// A live `terraphim_rolegraph::RoleGraph` + loaded policy. Construct
/// once; `assemble` and `suggest` query the real graph per call.
#[wasm_bindgen]
pub struct AssembleWasm {
    graph: RoleGraph,
    policy: Policy,
}

#[wasm_bindgen]
impl AssembleWasm {
    /// Build the graph from the visitor-roles thesaurus JSON and the
    /// policy JSON, then index every block and role document.
    #[wasm_bindgen(constructor)]
    pub fn new(thesaurus_json: &str, policy_json: &str) -> Result<AssembleWasm, JsValue> {
        let thesaurus = load_thesaurus_from_json(thesaurus_json)
            .map_err(|e| JsValue::from_str(&format!("thesaurus: {e}")))?;
        let mut graph = RoleGraph::new_sync(RoleName::new("visitor"), thesaurus)
            .map_err(|e| JsValue::from_str(&format!("rolegraph: {e}")))?;
        let policy: Policy = serde_json::from_str(policy_json)
            .map_err(|e| JsValue::from_str(&format!("policy: {e}")))?;
        index_corpus(&mut graph, &policy);
        Ok(AssembleWasm { graph, policy })
    }

    /// Decide the variant for a signals JSON object:
    /// `{chooser, for_param, utm_content, referrer_host, text}` ->
    /// `{role, score, blocks[], block_ranks{}, matched_concepts[],
    ///  query, engine, graph_nodes, graph_edges, graph_docs, trace[]}`.
    ///
    /// Deterministic: same inputs, same output, including the trace.
    /// The role comes from the rule table; the block order comes from a
    /// real `RoleGraph::query_graph` call over the indexed corpus.
    pub fn assemble(&self, signals_json: &str) -> Result<String, JsValue> {
        let signals: Signals = serde_json::from_str(signals_json)
            .map_err(|e| JsValue::from_str(&format!("signals: {e}")))?;
        serde_json::to_string(&decide(&self.policy, &self.graph, &signals))
            .map_err(|e| JsValue::from_str(&format!("serialise: {e}")))
    }

    /// RoleGraph-ranked block suggestions for the site search popup:
    /// `suggest(text, role_or_null, limit)` -> `[{block, title, href,
    /// graph_rank, roles}]` ordered by the graph query on `text`.
    pub fn suggest(&self, query: &str, role: JsValue, limit: usize) -> Result<String, JsValue> {
        let role = role.as_string();
        let out = suggest_blocks(&self.policy, &self.graph, query, role.as_deref(), limit);
        serde_json::to_string(&out).map_err(|e| JsValue::from_str(&format!("serialise: {e}")))
    }

    /// `{nodes, edges, documents}` — live graph stats for the
    /// "Powered by Terraphim RoleGraph" indicator.
    pub fn stats(&self) -> Result<String, JsValue> {
        serde_json::to_string(&serde_json::json!({
            "nodes": self.graph.get_node_count(),
            "edges": self.graph.get_edge_count(),
            "documents": self.graph.get_document_count(),
        }))
        .map_err(|e| JsValue::from_str(&format!("serialise: {e}")))
    }

    /// Concept matches in free text: `[{id, nterm}]`. Used by the Tier-2
    /// grounding check, which must show that every concept in generated
    /// text already appears in the supplied authored blocks.
    pub fn find_matches(&self, text: &str) -> Result<String, JsValue> {
        let out = decision::concepts_in(&self.graph, text);
        serde_json::to_string(&out).map_err(|e| JsValue::from_str(&format!("serialise: {e}")))
    }
}

#[wasm_bindgen]
pub fn version() -> String {
    format!("terraphim_assemble v{}", env!("CARGO_PKG_VERSION"))
}
