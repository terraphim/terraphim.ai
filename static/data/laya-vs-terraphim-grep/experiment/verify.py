import json, hashlib, math, statistics
from pathlib import Path
from collections import Counter

B = Path(__file__).resolve().parent
R = B / "results"
def parse_json(text, source="<string>"):
    try:
        return json.JSONDecoder().decode(text)
    except json.JSONDecodeError:
        raise ValueError(f"invalid JSON in {source}")

def load(p): return parse_json(Path(p).read_text(encoding="utf-8"), p)
def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

checks = {}
frozen = [l.split(None, 1) for l in (B/"frozen.sha256").read_text(encoding="utf-8").splitlines()]
checks["frozen_files_unchanged"] = all(sha(B/n.strip()) == h for h, n in frozen)
items = load(B/"inputs.json")["items"]
labels = load(B/"labels.json")
base = load(R/"baseline.json")["items"]
rows = [parse_json(l, "predictions.jsonl") for l in (R/"predictions.jsonl").read_text(encoding="utf-8").splitlines()]
pred = {r["id"]: r for r in rows}
rev = {r["id"]: r["result"] for r in load(R/"reversed.json")}
rep = load(R/"repeat.json")
m = load(R/"metrics.json")
meta = load(R/"metadata.json")
ids = [i["id"] for i in items]
real = [i["id"] for i in items if i["source"] in ("rss", "x")]
syn = [i["id"] for i in items if i["source"] == "synthetic"]
checks["complete_unique_outputs"] = (len(rows) == len(pred) == 57 and set(pred) == set(ids) == set(rev)
    and len(real) == 41 and len(syn) == 16 and [r["id"] for r in rep] == ids[:5])
checks["public_sources_only"] = set(Counter(i["source"] for i in items)) == {"rss", "x", "synthetic"}

src = Path("/workspace/kimiko-workspace/memory/news-digests/2026-12-28-processed.json")
if src.exists():
    source = load(src)["items"]
    by = {i["id"]: i for i in source if i.get("source") in ("rss", "x")}
    excluded = {i["id"] for i in source if i.get("source") not in ("rss", "x")}
    checks["inputs_match_public_source"] = set(real) == set(by) and not (set(ids) & excluded)
    checks["relevance_labels_match_source"] = all(
        labels[i]["relevant"] == (by[i]["classification"] in ("experiment", "idea", "feedback", "already covered"))
        and labels[i]["recorded_score"] == by[i]["relevance_score"]
        and labels[i]["recorded_kept"] == by[i]["kept"] for i in real)

topics = set(load(B/"questions.json")["topic"]["criteria"])
def valid(res, need_rel=True):
    a = res["answers"]
    p = a["topic"]["probabilities"]
    ok = set(p) == topics and a["topic"]["choice"] in topics
    ok = ok and all(math.isfinite(v) and 0 <= v <= 1 for v in p.values()) and abs(sum(p.values())-1) < 0.01
    ok = ok and p[a["topic"]["choice"]] >= max(p.values()) - 1e-9
    if need_rel:
        v = a["relevance"]["noul"]
        ok = ok and math.isfinite(v) and 0 <= v <= 1
    return ok
checks["valid_probabilities"] = (all(valid(pred[i]["result"]) and valid(rev[i], False) for i in ids)
    and all(valid(r["result"]) for r in rep))

def close(a, b): return abs(a-b) < 1e-9
def binary_check(key, fn):
    c = Counter()
    for i in real:
        c[(bool(labels[i]["relevant"]), bool(fn(i)))] += 1
    tp, fp, fn_, tn = c[True, True], c[False, True], c[True, False], c[False, False]
    x = m["relevance"][key]
    return ((x["tp"], x["fp"], x["fn"], x["tn"]) == (tp, fp, fn_, tn)
        and close(x["accuracy"], (tp+tn)/len(real))
        and close(x["recall"], tp/(tp+fn_))
        and close(x["balanced_accuracy"], (tp/(tp+fn_)+tn/(tn+fp))/2))

P = {i: pred[i]["result"]["answers"]["relevance"]["noul"] for i in ids}
T = {i: pred[i]["result"]["answers"]["topic"]["choice"] for i in ids}
checks["relevance_counts"] = (
    binary_check("laya", lambda i: P[i] >= .5)
    and binary_check("terraphim_recorded", lambda i: labels[i]["recorded_kept"])
    and binary_check("terraphim_rerun", lambda i: base[i]["relevant"])
    and binary_check("always_not_relevant", lambda i: False))

def rank_auc(scores):
    # Mann-Whitney statistic with average ranks for ties.
    ordered = sorted(real, key=lambda i: scores[i])
    ranks = {}
    j = 0
    while j < len(ordered):
        k = j
        while k+1 < len(ordered) and scores[ordered[k+1]] == scores[ordered[j]]:
            k += 1
        for q in range(j, k+1):
            ranks[ordered[q]] = (j+k+2)/2
        j = k+1
    n1 = sum(bool(labels[i]["relevant"]) for i in real)
    n0 = len(real)-n1
    return (sum(ranks[i] for i in real if labels[i]["relevant"]) - n1*(n1+1)/2)/(n1*n0)

checks["auroc"] = (
    close(rank_auc(P), m["relevance"]["laya_auroc"])
    and close(rank_auc({i: labels[i]["recorded_score"] for i in real}), m["relevance"]["terraphim_recorded_auroc"])
    and close(rank_auc({i: base[i]["score"] for i in real}), m["relevance"]["terraphim_rerun_auroc"]))
checks["brier"] = close(sum((P[i]-int(labels[i]["relevant"]))**2 for i in real)/len(real), m["relevance"]["brier"])

bins = [[] for _ in range(10)]
for i in real:
    c = max(P[i], 1-P[i])
    bins[min(int(c*10), 9)].append(c-int((P[i] >= .5) == labels[i]["relevant"]))
checks["relevance_ece"] = close(sum(abs(sum(b)) for b in bins)/len(real), m["relevance"]["ece_10"])

BT = {i: labels[i]["recorded_topic"] if i in real else base[i]["topic"] for i in ids}
RT = {i: rev[i]["answers"]["topic"]["choice"] for i in ids}
def topic_check(key, group, p):
    x = m["topic"][key]
    correct = sum(p[i] == labels[i]["topic"] for i in group)
    f = []
    for c in sorted({labels[i]["topic"] for i in group}):
        tp = sum(labels[i]["topic"] == c and p[i] == c for i in group)
        den = sum(labels[i]["topic"] == c for i in group) + sum(p[i] == c for i in group)
        f.append(2*tp/den if den else 0)
    return x["correct"] == correct and close(x["accuracy"], correct/len(group)) and close(x["macro_f1"], sum(f)/len(f))

checks["topic_metrics"] = (
    topic_check("real_laya", real, T) and topic_check("real_terraphim", real, BT)
    and topic_check("real_terraphim_rerun", real, {i: base[i]["topic"] for i in ids})
    and topic_check("real_majority_multi_agent", real, {i: "multi-agent-orchestration" for i in ids})
    and topic_check("synthetic_laya", syn, T)
    and topic_check("synthetic_terraphim", syn, {i: base[i]["topic"] for i in ids}))
changes = sum(T[i] != RT[i] for i in ids)
checks["option_reversal"] = changes == m["topic"]["reversed_order"]["all_changes"]
delta = max(abs(r["result"]["answers"]["relevance"]["noul"]-P[r["id"]]) for r in rep)
repeat = delta <= .001 and all(r["result"]["answers"]["topic"]["choice"] == T[r["id"]] for r in rep)
checks["repeat_consistency"] = repeat == m["runtime"]["repeat_consistent"]

r = m["relevance"]; t = m["topic"]
rc = [r["laya"]["accuracy"] >= .75, r["laya"]["balanced_accuracy"] >= .75,
      r["laya"]["recall"] >= .8, r["laya_auroc"] > r["terraphim_recorded_auroc"],
      r["ece_10"] <= .15, repeat]
tc = [t["real_laya"]["accuracy"] >= .7,
      t["real_laya"]["accuracy"] > t["real_terraphim"]["accuracy"],
      t["real_laya"]["macro_f1"] > t["real_terraphim"]["macro_f1"],
      t["synthetic_laya"]["accuracy"] >= .75,
      t["synthetic_laya"]["accuracy"] >= t["synthetic_terraphim"]["accuracy"],
      changes/len(ids) <= .2, repeat]
checks["verdicts"] = (m["verdict"]["relevance"] == ("pass" if all(rc) else "fail")
    and m["verdict"]["topic"] == ("pass" if all(tc) else "fail"))
checks["pinned_code_and_cpu"] = (meta["code_commit"] == "e61e9238bb45e4b75543104b429bff61e9ef8170"
    and meta["device"] == "cpu" and meta["threads"] == 4)
if (B/"model").exists():
    checks["model_hashes"] = all(sha(B/"model"/n) == h for n, h in meta["model_files"].items())

out = {"checks": checks, "all_passed": all(checks.values()),
       "max_repeat_relevance_difference": delta,
       "scope": "Independent recomputation from saved predictions; the full model run was not repeated."}
(R/"verification.json").write_text(json.dumps(out, indent=2)+"\n", encoding="utf-8")
print(json.dumps(out, indent=2))
raise SystemExit(0 if out["all_passed"] else 1)
