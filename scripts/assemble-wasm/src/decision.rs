//! Deterministic rule-table assembly: visitor signals -> role + ordered
//! blocks + a JSON trace of every rule that fired.
//!
//! Pure Rust, no I/O — the wasm export in `lib.rs` is a thin adapter, so the
//! whole decision path runs under `cargo test` on the host target.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// Signals collected locally in the browser. Everything optional; an
/// all-empty set produces the default decision.
#[derive(Debug, Default, Deserialize)]
pub struct Signals {
    /// Explicit choice in the visible role chooser (remembered in
    /// localStorage by the bootstrap). Always wins.
    #[serde(default)]
    pub chooser: Option<String>,
    /// `?for=<role>` query parameter.
    #[serde(default)]
    pub for_param: Option<String>,
    /// `utm_content` campaign parameter.
    #[serde(default)]
    pub utm_content: Option<String>,
    /// Referrer host only — never the full URL.
    #[serde(default)]
    pub referrer_host: Option<String>,
    /// Text typed into the "What are you working on?" box.
    #[serde(default)]
    pub text: Option<String>,
}

#[derive(Debug, Default, Deserialize)]
pub struct Weights {
    #[serde(default = "w_chooser")]
    pub chooser: i64,
    #[serde(default = "w_for")]
    pub for_param: i64,
    #[serde(default = "w_utm")]
    pub utm_content: i64,
    #[serde(default = "w_referrer")]
    pub referrer: i64,
    #[serde(default = "w_text")]
    pub text_concept: i64,
}

const fn w_chooser() -> i64 {
    100
}
const fn w_for() -> i64 {
    10
}
const fn w_utm() -> i64 {
    8
}
const fn w_referrer() -> i64 {
    4
}
const fn w_text() -> i64 {
    3
}
const fn d_max_blocks() -> usize {
    3
}

/// The rule table. Loaded once from `data/assemble/policy.json`.
#[derive(Debug, Deserialize)]
pub struct Policy {
    #[serde(default)]
    pub version: u32,
    /// Valid role slugs, in declaration order.
    pub roles: Vec<String>,
    #[serde(default = "d_default_role")]
    pub default_role: String,
    /// Below this total the default variant stays.
    #[serde(default)]
    pub min_score: i64,
    #[serde(default = "d_max_blocks")]
    pub max_blocks: usize,
    /// Thesaurus concept id -> role slug.
    pub role_concepts: BTreeMap<u64, String>,
    /// `?for=` value -> role slug (values are lowercased before lookup).
    #[serde(default)]
    pub for_map: BTreeMap<String, String>,
    /// `utm_content` value -> role slug.
    #[serde(default)]
    pub utm_map: BTreeMap<String, String>,
    /// Referrer host -> role slug. Exact host match; a bare `www.` prefix
    /// is stripped before lookup.
    #[serde(default)]
    pub referrer_map: BTreeMap<String, String>,
    #[serde(default)]
    pub weights: Weights,
    /// role slug -> authored block ids in preferred order.
    #[serde(default)]
    pub blocks: BTreeMap<String, Vec<String>>,
    /// Block order for the default variant.
    #[serde(default)]
    pub default_blocks: Vec<String>,
}

fn d_default_role() -> String {
    "default".to_string()
}

#[derive(Debug, Serialize)]
pub struct Decision {
    pub role: String,
    pub score: i64,
    pub blocks: Vec<String>,
    pub trace: Vec<String>,
}

impl Policy {
    /// Resolve a user-facing value (`?for=`, utm, chooser) to a role slug:
    /// exact role first, then the alias map.
    fn resolve_role(&self, raw: &str) -> Option<String> {
        let v = raw.trim().to_lowercase();
        if v.is_empty() {
            return None;
        }
        if self.roles.iter().any(|r| r == &v) {
            return Some(v);
        }
        if let Some(role) = self.for_map.get(&v) {
            if self.roles.iter().any(|r| r == role) {
                return Some(role.clone());
            }
        }
        if let Some(role) = self.utm_map.get(&v) {
            if self.roles.iter().any(|r| r == role) {
                return Some(role.clone());
            }
        }
        None
    }

    fn blocks_for(&self, role: &str) -> Vec<String> {
        let list = self.blocks.get(role).unwrap_or(&self.default_blocks);
        list.iter().take(self.max_blocks).cloned().collect()
    }
}

fn credit(
    scores: &mut BTreeMap<String, i64>,
    trace: &mut Vec<String>,
    rule: &str,
    role: &str,
    w: i64,
) {
    *scores.entry(role.to_string()).or_insert(0) += w;
    trace.push(format!("{rule} -> {role} +{w}"));
}

/// The decision itself. `matched` is the ordered list of `(concept_id,
/// nterm)` produced by running the visitor thesaurus over the typed text.
pub fn decide(policy: &Policy, signals: &Signals, matched: &[(u64, String)]) -> Decision {
    let mut trace = Vec::new();

    // r1 — explicit chooser always wins.
    if let Some(raw) = signals.chooser.as_deref().filter(|s| !s.trim().is_empty()) {
        match policy.resolve_role(raw) {
            Some(role) => {
                trace.push(format!(
                    "r1:chooser {raw:?} -> {role} +{}",
                    policy.weights.chooser
                ));
                trace.push(format!("win:{role} @{}", policy.weights.chooser));
                return Decision {
                    blocks: policy.blocks_for(&role),
                    score: policy.weights.chooser,
                    role,
                    trace,
                };
            }
            None => trace.push(format!("r1:chooser {raw:?} unmapped, ignored")),
        }
    }

    let mut scores: BTreeMap<String, i64> = BTreeMap::new();

    // r2 — ?for= parameter.
    if let Some(v) = signals.for_param.as_deref().filter(|s| !s.trim().is_empty()) {
        match policy.resolve_role(v) {
            Some(role) => credit(
                &mut scores,
                &mut trace,
                &format!("r2:for={v:?}"),
                &role,
                policy.weights.for_param,
            ),
            None => trace.push(format!("r2:for={v:?} unmapped")),
        }
    }

    // r3 — campaign utm_content.
    if let Some(v) = signals.utm_content.as_deref().filter(|s| !s.trim().is_empty()) {
        match policy.resolve_role(v) {
            Some(role) => credit(
                &mut scores,
                &mut trace,
                &format!("r3:utm={v:?}"),
                &role,
                policy.weights.utm_content,
            ),
            None => trace.push(format!("r3:utm={v:?} unmapped")),
        }
    }

    // r4 — referrer host (host only, exact match, `www.` stripped).
    if let Some(host) = signals
        .referrer_host
        .as_deref()
        .map(|h| h.trim().to_lowercase())
        .filter(|h| !h.is_empty())
    {
        let bare = host.strip_prefix("www.").unwrap_or(&host);
        let role = policy
            .referrer_map
            .get(&host)
            .or_else(|| policy.referrer_map.get(bare));
        match role {
            Some(role) => credit(
                &mut scores,
                &mut trace,
                &format!("r4:referrer={host:?}"),
                role,
                policy.weights.referrer,
            ),
            None => trace.push(format!("r4:referrer={host:?} unmapped")),
        }
    }

    // r5 — typed text: each distinct matched concept contributes to its role.
    let mut seen = std::collections::BTreeSet::new();
    for (id, nterm) in matched {
        if !seen.insert(*id) {
            continue; // same concept matched via several synonyms -> count once
        }
        match policy.role_concepts.get(id) {
            Some(role) => credit(
                &mut scores,
                &mut trace,
                &format!("r5:text concept {nterm:?}"),
                role,
                policy.weights.text_concept,
            ),
            None => trace.push(format!("r5:text concept {nterm:?} (id {id}) not a role")),
        }
    }

    // Winner: highest score at or above min_score; ties resolved by the
    // lexicographically smallest role slug (scores iterate in sorted order).
    let winner = scores
        .iter()
        .filter(|(_, s)| **s >= policy.min_score)
        .fold(None::<(&String, &i64)>, |best, (role, score)| {
            match best {
                Some((_, bs)) if score <= bs => best,
                _ => Some((role, score)),
            }
        });

    match winner {
        Some((role, score)) => {
            trace.push(format!("win:{role} @{score}"));
            Decision {
                role: role.clone(),
                score: *score,
                blocks: policy.blocks_for(role),
                trace,
            }
        }
        None => {
            trace.push("r9:no signal above min_score -> default".to_string());
            Decision {
                role: policy.default_role.clone(),
                score: 0,
                blocks: policy
                    .default_blocks
                    .iter()
                    .take(policy.max_blocks)
                    .cloned()
                    .collect(),
                trace,
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn policy() -> Policy {
        serde_json::from_str(r#"{
            "version": 1,
            "roles": ["rust-engineer","platform-cto","ai-agent-builder","system-operator","analyst"],
            "default_role": "default",
            "min_score": 3,
            "max_blocks": 3,
            "role_concepts": {"200":"rust-engineer","201":"platform-cto","202":"ai-agent-builder","203":"system-operator","204":"analyst"},
            "for_map": {"rust":"rust-engineer","cto":"platform-cto","agents":"ai-agent-builder","ops":"system-operator"},
            "utm_map": {"rustdev":"rust-engineer","exec":"platform-cto","agentcamp":"ai-agent-builder"},
            "referrer_map": {"github.com":"rust-engineer","docs.terraphim.ai":"system-operator","news.ycombinator.com":"platform-cto"},
            "weights": {"chooser":100,"for_param":10,"utm_content":8,"referrer":4,"text_concept":3},
            "blocks": {
                "rust-engineer": ["quickstart","explainer","editor","install"],
                "platform-cto": ["capabilities","comparison","quickstart"],
                "ai-agent-builder": ["mcp-hooks","quickstart","editor"],
                "system-operator": ["installation","quickstart","capabilities"],
                "analyst": ["capabilities","explainer","quickstart"]
            },
            "default_blocks": ["quickstart","capabilities","editor"]
        }"#)
        .unwrap()
    }

    fn sig() -> Signals {
        Signals::default()
    }

    #[test]
    fn chooser_always_wins() {
        let p = policy();
        let s = Signals {
            chooser: Some("analyst".into()),
            for_param: Some("rust".into()),
            referrer_host: Some("github.com".into()),
            text: Some("rust cargo wasm".into()),
            ..sig()
        };
        let d = decide(&p, &s, &[(200, "rust".into())]);
        assert_eq!(d.role, "analyst");
        assert_eq!(d.score, 100);
        assert!(d.trace[0].starts_with("r1:chooser"));
    }

    #[test]
    fn for_param_maps_alias() {
        let p = policy();
        let s = Signals { for_param: Some("rust".into()), ..sig() };
        let d = decide(&p, &s, &[]);
        assert_eq!(d.role, "rust-engineer");
        assert_eq!(d.blocks, vec!["quickstart", "explainer", "editor"]); // max_blocks=3 of 4
    }

    #[test]
    fn utm_content_maps() {
        let p = policy();
        let s = Signals { utm_content: Some("agentcamp".into()), ..sig() };
        assert_eq!(decide(&p, &s, &[]).role, "ai-agent-builder");
    }

    #[test]
    fn referrer_host_maps_and_www_stripped() {
        let p = policy();
        let s = Signals { referrer_host: Some("github.com".into()), ..sig() };
        assert_eq!(decide(&p, &s, &[]).role, "rust-engineer");
        let s2 = Signals { referrer_host: Some("WWW.GITHUB.COM".into()), ..sig() };
        assert_eq!(decide(&p, &s2, &[]).role, "rust-engineer");
    }

    #[test]
    fn text_concepts_score_per_concept_once() {
        let p = policy();
        let s = Signals { text: Some("rust cargo wasm".into()), ..sig() };
        let matched = vec![(200u64, "rust".into()), (200, "cargo".into()), (200, "wasm".into())];
        let d = decide(&p, &s, &matched);
        assert_eq!(d.role, "rust-engineer");
        assert_eq!(d.score, 3); // distinct concept counted once
    }

    #[test]
    fn combined_signals_accumulate() {
        let p = policy();
        let s = Signals {
            for_param: Some("rust".into()),
            referrer_host: Some("github.com".into()),
            text: Some("cargo".into()),
            ..sig()
        };
        let d = decide(&p, &s, &[(200, "cargo".into())]);
        assert_eq!(d.role, "rust-engineer");
        assert_eq!(d.score, 10 + 4 + 3);
    }

    #[test]
    fn competing_roles_highest_wins() {
        let p = policy();
        let s = Signals {
            for_param: Some("ops".into()),
            text: Some("rust cargo".into()),
            ..sig()
        };
        let d = decide(&p, &s, &[(200, "rust".into()), (200, "cargo".into())]);
        // system-operator 10 vs rust-engineer 3
        assert_eq!(d.role, "system-operator");
    }

    #[test]
    fn ties_resolve_sorted_role_name() {
        let p = policy();
        // analyst (204) vs platform-cto (201): equal text-concept scores
        let s = Signals { text: Some("x".into()), ..sig() };
        let matched = vec![(201u64, "governance".into()), (204, "research".into())];
        let d = decide(&p, &s, &matched);
        assert_eq!(d.role, "analyst"); // "analyst" < "platform-cto"
    }

    #[test]
    fn no_signals_default() {
        let p = policy();
        let d = decide(&p, &sig(), &[]);
        assert_eq!(d.role, "default");
        assert_eq!(d.blocks, vec!["quickstart", "capabilities", "editor"]);
        assert!(d.trace.iter().any(|t| t.starts_with("r9:")));
    }

    #[test]
    fn below_min_score_defaults() {
        let mut p = policy();
        p.min_score = 50;
        let s = Signals { referrer_host: Some("github.com".into()), ..sig() };
        assert_eq!(decide(&p, &s, &[]).role, "default");
    }

    #[test]
    fn unknown_chooser_falls_through() {
        let p = policy();
        let s = Signals {
            chooser: Some("wizard".into()),
            for_param: Some("ops".into()),
            ..sig()
        };
        assert_eq!(decide(&p, &s, &[]).role, "system-operator");
    }

    #[test]
    fn determinism_same_inputs_same_output() {
        let p = policy();
        let s = Signals {
            for_param: Some("cto".into()),
            text: Some("rust".into()),
            ..sig()
        };
        let m = vec![(200u64, "rust".into())];
        let a = serde_json::to_string(&decide(&p, &s, &m)).unwrap();
        let b = serde_json::to_string(&decide(&p, &s, &m)).unwrap();
        assert_eq!(a, b);
    }
}
