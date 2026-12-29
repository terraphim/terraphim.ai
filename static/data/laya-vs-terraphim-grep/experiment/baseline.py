import json, sys, time, tempfile, importlib.util, subprocess, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
def parse_json(text, source="<string>"):
    try:
        return json.JSONDecoder().decode(text)
    except json.JSONDecodeError:
        raise ValueError(f"invalid JSON in {source}")

B=Path(__file__).resolve().parent
W=Path("/workspace/kimiko-workspace")
s=importlib.util.spec_from_file_location("nm",W/"bin/news-merge.py")
m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
items=parse_json((B/"inputs.json").read_text(encoding="utf-8"), "inputs.json")["items"]
work=[dict(i,_title=i["title"],_text=i["snippet"]) for i in items]
t=time.perf_counter()
with tempfile.TemporaryDirectory(prefix="baseline-",dir="/workspace/laya-exp") as tmp:
 tagged,stats=m.x.tag(work,tmp)
elapsed=time.perf_counter()-t
by={i["id"]:i for i in tagged}
out={}
for i in items:
 v=by.get(i["id"],dict(i,tags=[],score=0))
 score=v.get("score",0)
 out[i["id"]]={"relevant":bool(v.get("tags")) and score>=m.THRESHOLD,"score":score,
               "topic":m.topic_of(v),"tags":v.get("tags",[])}
binary=m.x.nt.CFG["terraphim_bin"]
meta={"binary":binary,"version":subprocess.check_output([binary,"--version"],text=True,timeout=60).strip(),
 "sha256":hashlib.sha256(Path(binary).read_bytes()).hexdigest(),"seconds":elapsed,**stats}
(B/"results").mkdir(exist_ok=True)
(B/"results/baseline.json").write_text(json.dumps({"metadata":meta,"items":out},indent=2,ensure_ascii=False), encoding="utf-8")
print(json.dumps(meta))
