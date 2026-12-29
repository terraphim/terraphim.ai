import json, math, statistics, random
from pathlib import Path
from collections import Counter
def parse_json(text, source="<string>"):
    try:
        return json.JSONDecoder().decode(text)
    except json.JSONDecodeError:
        raise ValueError(f"invalid JSON in {source}")

B=Path(__file__).resolve().parent
R=B/"results"
def load(p): return parse_json(Path(p).read_text(encoding="utf-8"), p)
items=load(B/"inputs.json")["items"]
labels=load(B/"labels.json")
base=load(R/"baseline.json")
pred={r["id"]:r for r in (parse_json(l,"predictions.jsonl") for l in (R/"predictions.jsonl").read_text(encoding="utf-8").splitlines())}
rev={r["id"]:r["result"] for r in load(R/"reversed.json")}
rep=load(R/"repeat.json")
assert set(pred)=={i["id"] for i in items}
real=[i["id"] for i in items if i["source"] in ("rss","x")]
syn=[i["id"] for i in items if i["source"]=="synthetic"]

def div(a,b): return a/b if b else 0.0
def binary(ids,p):
 tp=sum(bool(p[i]) and labels[i]["relevant"] for i in ids)
 fp=sum(bool(p[i]) and not labels[i]["relevant"] for i in ids)
 fn=sum(not p[i] and labels[i]["relevant"] for i in ids)
 tn=sum(not p[i] and not labels[i]["relevant"] for i in ids)
 return dict(n=len(ids),tp=tp,fp=fp,fn=fn,tn=tn,accuracy=div(tp+tn,len(ids)),
  precision=div(tp,tp+fp),recall=div(tp,tp+fn),specificity=div(tn,tn+fp),
  f1=div(2*tp,2*tp+fp+fn),balanced_accuracy=(div(tp,tp+fn)+div(tn,tn+fp))/2)

def auc(y,s):
 pos=[v for a,v in zip(y,s) if a]; neg=[v for a,v in zip(y,s) if not a]
 if not pos or not neg: return None
 return sum((a>b)+0.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg))

def ece(conf,correct):
 total=0
 for b in range(10):
  idx=[k for k,c in enumerate(conf) if min(int(c*10),9)==b]
  if idx:
   total += len(idx)/len(conf)*abs(sum(conf[k] for k in idx)/len(idx)-sum(correct[k] for k in idx)/len(idx))
 return total

def topic(ids,p):
 y=[labels[i]["topic"] for i in ids]
 classes=sorted(set(y))
 f1=[]
 for c in classes:
  tp=sum(labels[i]["topic"]==c and p[i]==c for i in ids)
  fp=sum(labels[i]["topic"]!=c and p[i]==c for i in ids)
  fn=sum(labels[i]["topic"]==c and p[i]!=c for i in ids)
  f1.append(div(2*tp,2*tp+fp+fn))
 return dict(n=len(ids),correct=sum(labels[i]==labels[i] and labels[i]["topic"]==p[i] for i in ids),
  accuracy=div(sum(labels[i]["topic"]==p[i] for i in ids),len(ids)),
  macro_f1=sum(f1)/len(f1),classes=classes,predicted=dict(Counter(p[i] for i in ids)))

def paired(ids,a,b,key):
 # a and b correctness; bootstrap difference a-b
 diff=[int(a[i])-int(b[i]) for i in ids]
 rng=random.Random(20261228)
 boots=sorted(sum(rng.choice(diff) for _ in ids)/len(ids) for _ in range(5000))
 return dict(difference=sum(diff)/len(ids),ci95=[boots[124],boots[4874]],
  laya_only_correct=sum(v==1 for v in diff),baseline_only_correct=sum(v==-1 for v in diff))

ans=lambda i,q: pred[i]["result"]["answers"][q]
prob={i:float(ans(i,"relevance")["noul"]) for i in pred}
lp={i:prob[i]>=0.5 for i in real}
bp={i:bool(labels[i]["recorded_kept"]) for i in real}
fresh={i:bool(base["items"][i]["relevant"]) for i in pred}
lt={i:ans(i,"topic")["choice"] for i in pred}
bt={i:(labels[i]["recorded_topic"] if i in real else base["items"][i]["topic"]) for i in pred}
ft={i:base["items"][i]["topic"] for i in pred}

y=[labels[i]["relevant"] for i in real]
rel={
 "laya":binary(real,lp),
 "terraphim_recorded":binary(real,bp),
 "terraphim_rerun":binary(real,fresh),
 "always_not_relevant":binary(real,{i:False for i in real}),
 "laya_auroc":auc(y,[prob[i] for i in real]),
 "terraphim_recorded_auroc":auc(y,[labels[i]["recorded_score"] for i in real]),
 "terraphim_rerun_auroc":auc(y,[base["items"][i]["score"] for i in real]),
 "brier":sum((prob[i]-int(labels[i]["relevant"]))**2 for i in real)/len(real),
 "ece_10":ece([max(prob[i],1-prob[i]) for i in real],[lp[i]==labels[i]["relevant"] for i in real]),
 "paired_accuracy_vs_recorded":paired(real,{i:lp[i]==labels[i]["relevant"] for i in real},{i:bp[i]==labels[i]["relevant"] for i in real},None)
}
english=[i for i in real if not any(ord(c)>0x3000 for c in next(x["text"] for x in items if x["id"]==i))]
rel["without_cjk"]={"laya":binary(english,lp),"terraphim_recorded":binary(english,bp)}
gate=[i for i in real if max(prob[i],1-prob[i])>=0.8]
rel["selective_0.8"]={"accepted":len(gate),"coverage":len(gate)/len(real),
 "accuracy":div(sum(lp[i]==labels[i]["relevant"] for i in gate),len(gate)) if gate else None}

top={
 "real_laya":topic(real,lt),"real_terraphim":topic(real,bt),"real_terraphim_rerun":topic(real,ft),
 "real_majority_multi_agent":topic(real,{i:"multi-agent-orchestration" for i in real}),
 "synthetic_laya":topic(syn,lt),"synthetic_terraphim":topic(syn,ft),
 "paired_real_accuracy":paired(real,{i:lt[i]==labels[i]["topic"] for i in real},{i:bt[i]==labels[i]["topic"] for i in real},None),
 "real_agreement_with_stored_topics":sum(lt[i]==labels[i]["stored_topic"] for i in real)/len(real),
 "rerun_agreement_with_recorded_topics":sum(ft[i]==bt[i] for i in real)/len(real),
}
allids=real+syn
top["reversed_order"]={
 "real_changes":sum(lt[i]!=rev[i]["answers"]["topic"]["choice"] for i in real),
 "all_changes":sum(lt[i]!=rev[i]["answers"]["topic"]["choice"] for i in allids),
 "n_all":len(allids),
 "real":topic(real,{i:rev[i]["answers"]["topic"]["choice"] for i in real}),
 "synthetic":topic(syn,{i:rev[i]["answers"]["topic"]["choice"] for i in syn})}
def tconf(i): return max(float(v) for v in ans(i,"topic")["probabilities"].values())
tg=[i for i in real if tconf(i)>=0.8]
top["real_ece_10"]=ece([tconf(i) for i in real],[lt[i]==labels[i]["topic"] for i in real])
top["selective_0.8"]={"accepted":len(tg),"coverage":len(tg)/len(real),
 "accuracy":div(sum(lt[i]==labels[i]["topic"] for i in tg),len(tg)) if tg else None}

times=sorted(pred[i]["seconds"] for i in allids)
repeat_ok=all(r["result"]["answers"]["topic"]["choice"]==lt[r["id"]] and
 abs(float(r["result"]["answers"]["relevance"]["noul"])-prob[r["id"]])<=0.001 for r in rep)
runtime={"median_seconds":statistics.median(times),"p95_seconds":times[math.ceil(.95*len(times))-1],
 "total_seconds":sum(times),"repeat_consistent":repeat_ok,
 "truncated":sum(bool((pred[i]["result"].get("usage") or {}).get("truncated")) for i in allids)}

rc={
 "accuracy_at_least_0.75":rel["laya"]["accuracy"]>=.75,
 "balanced_accuracy_at_least_0.75":rel["laya"]["balanced_accuracy"]>=.75,
 "recall_at_least_0.80":rel["laya"]["recall"]>=.80,
 "auroc_above_terraphim":rel["laya_auroc"]>rel["terraphim_recorded_auroc"],
 "ece_at_most_0.15":rel["ece_10"]<=.15,
 "repeat_consistent":repeat_ok}
tc={
 "real_accuracy_at_least_0.70":top["real_laya"]["accuracy"]>=.70,
 "real_accuracy_above_terraphim":top["real_laya"]["accuracy"]>top["real_terraphim"]["accuracy"],
 "real_macro_f1_above_terraphim":top["real_laya"]["macro_f1"]>top["real_terraphim"]["macro_f1"],
 "synthetic_accuracy_at_least_0.75":top["synthetic_laya"]["accuracy"]>=.75,
 "synthetic_accuracy_at_least_terraphim":top["synthetic_laya"]["accuracy"]>=top["synthetic_terraphim"]["accuracy"],
 "reversal_changes_at_most_20_percent":top["reversed_order"]["all_changes"]/len(allids)<=.20,
 "repeat_consistent":repeat_ok}
result={"relevance":rel,"topic":top,"runtime":runtime,
 "criteria":{"relevance":rc,"topic":tc},
 "verdict":{"relevance":"pass" if all(rc.values()) else "fail","topic":"pass" if all(tc.values()) else "fail"}}
(R/"metrics.json").write_text(json.dumps(result,indent=2,ensure_ascii=False), encoding="utf-8")
print(json.dumps(result,indent=2,ensure_ascii=False))
