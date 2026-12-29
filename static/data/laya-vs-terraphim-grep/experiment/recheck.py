import json, sys
from pathlib import Path
import torch, laya
B = Path("/workspace/laya-exp/bundle")
def parse_json(text, source="<string>"):
    try:
        return json.JSONDecoder().decode(text)
    except json.JSONDecodeError:
        raise ValueError(f"invalid JSON in {source}")

torch.set_num_threads(4)
torch.manual_seed(0)
agent = laya.load(str(B/"model"), device="cpu")
items = parse_json((B/"inputs.json").read_text(encoding="utf-8"), "inputs.json")["items"]
q = parse_json((B/"questions.json").read_text(encoding="utf-8"), "questions.json")
rq = parse_json((B/"questions-reversed.json").read_text(encoding="utf-8"), "questions-reversed.json")
pred = {r["id"]: r["result"] for r in (parse_json(l, "predictions.jsonl") for l in (B/"results/predictions.jsonl").read_text(encoding="utf-8").splitlines())}
rev = {r["id"]: r["result"] for r in parse_json((B/"results/reversed.json").read_text(encoding="utf-8"), "results/reversed.json")}
selected = [items[10], items[25], items[40], items[41], items[43], items[56]]
rows = []
for i in selected:
    a = agent.predict(i["text"], q, min_confidence=0.8)["answers"]
    b = agent.predict(i["text"], rq, min_confidence=0.8)["answers"]
    old = pred[i["id"]]["answers"]
    d1 = abs(a["relevance"]["noul"] - old["relevance"]["noul"])
    d2 = max(abs(a["topic"]["probabilities"][k]-old["topic"]["probabilities"][k]) for k in a["topic"]["probabilities"])
    d3 = max(abs(b["topic"]["probabilities"][k]-rev[i["id"]]["answers"]["topic"]["probabilities"][k]) for k in b["topic"]["probabilities"])
    same = a["topic"]["choice"] == old["topic"]["choice"] and b["topic"]["choice"] == rev[i["id"]]["answers"]["topic"]["choice"]
    rows.append(dict(id=i["id"], same_topics=same, max_difference=max(d1,d2,d3), passed=same and max(d1,d2,d3)<=.001))
out = dict(items=rows, all_passed=all(r["passed"] for r in rows))
(B/"results/recheck.json").write_text(json.dumps(out, indent=2)+"\n", encoding="utf-8")
print(json.dumps(out))
sys.exit(0 if out["all_passed"] else 1)
