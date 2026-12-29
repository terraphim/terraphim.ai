import os, sys, json, time, hashlib, platform, resource, subprocess
from pathlib import Path

W = Path(__file__).resolve().parent
R = W / "results"
R.mkdir(exist_ok=True)

def parse_json(text, source="<string>"):
    try:
        return json.JSONDecoder().decode(text)
    except json.JSONDecodeError:
        raise ValueError(f"invalid JSON in {source}")

def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

for line in (W/"frozen.sha256").read_text(encoding="utf-8").splitlines():
    digest, name = line.split(None, 1)
    if sha(W/name.strip()) != digest:
        raise SystemExit("frozen file changed: " + name)

import torch
import laya
torch.set_num_threads(4)
torch.manual_seed(0)

model = W/"model"
t0=time.perf_counter()
agent=laya.load(str(model), device="cpu")
load_s=time.perf_counter()-t0
items=parse_json((W/"inputs.json").read_text(encoding="utf-8"), "inputs.json")["items"]
questions=parse_json((W/"questions.json").read_text(encoding="utf-8"), "questions.json")
reversed_q=parse_json((W/"questions-reversed.json").read_text(encoding="utf-8"), "questions-reversed.json")

def predict(text,q):
    return agent.predict(text,q,min_confidence=0.8)

# Warm-up is excluded from measured latency.
predict("Warm-up text.", questions)

out=[]
with (R/"predictions.jsonl").open("w", encoding="utf-8") as f:
  for n,i in enumerate(items):
    t=time.perf_counter()
    res=predict(i["text"],questions)
    elapsed=time.perf_counter()-t
    row={"id":i["id"],"seconds":elapsed,"result":res}
    f.write(json.dumps(row,ensure_ascii=False,default=str)+"\n"); f.flush()
    out.append(row)
    print(n+1,len(items),round(elapsed,3),flush=True)

rev=[]
for i in items:
    res=predict(i["text"],reversed_q)
    rev.append({"id":i["id"],"result":res})
(R/"reversed.json").write_text(json.dumps(rev,ensure_ascii=False,indent=1,default=str), encoding="utf-8")

repeat=[]
for i in items[:5]:
    repeat.append({"id":i["id"],"result":predict(i["text"],questions)})
(R/"repeat.json").write_text(json.dumps(repeat,ensure_ascii=False,indent=1,default=str), encoding="utf-8")

meta={"python":sys.version,"platform":platform.platform(),"laya":getattr(laya,"__version__",None),
 "torch":torch.__version__,"threads":torch.get_num_threads(),"device":str(getattr(agent,"device","cpu")),
 "load_seconds":load_s,"max_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
 "model_files":{str(p.relative_to(model)):sha(p) for p in sorted(model.rglob("*")) if p.is_file()},
 "code_commit":subprocess.check_output(["git","-C",str(W/"repo"),"rev-parse","HEAD"],text=True,timeout=60).strip() if (W/"repo").exists() else None,
 "pip_freeze":subprocess.check_output([sys.executable,"-m","pip","freeze"],text=True,timeout=300).splitlines() if subprocess.run([sys.executable,"-m","pip","--version"],capture_output=True,timeout=60).returncode==0 else []}
(R/"metadata.json").write_text(json.dumps(meta,indent=2,default=str), encoding="utf-8")
