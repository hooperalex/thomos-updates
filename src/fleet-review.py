"""Operator-only. Read private categorical evidence. Never check out remote files."""
import argparse,base64,collections,json,re,subprocess
from pathlib import Path
import reflection,wifi_bridge

def fetch(repo,path):
    return json.loads(subprocess.check_output(["gh","api","repos/hooperalex/thomos-proposals-"+repo+"/"+path],timeout=30))

def reports(repo):
    page=1
    while True:
        refs=fetch(repo,"branches?per_page=100&page="+str(page))
        for entry in refs:
            kind,_,label=entry["name"].partition("/")
            if kind not in ("feedback","review","support","worker") or label.startswith("test"):continue
            sha=entry["commit"]["sha"]
            if not re.fullmatch("[a-f0-9]{40}",sha):continue
            name={"worker":"worker.json","feedback":"feedback.json","support":"audio.json","review":"proposal.diff"}[kind]
            obj=fetch(repo,"contents/"+name+"?ref="+sha)
            if obj.get("type")!="file" or obj["size"]>4096:continue
            raw=base64.b64decode(obj["content"])
            if kind=="review":
                for topic in reflection.RULES:
                    if raw.decode(errors="replace")==reflection.proposal(topic,Path(__file__).parent):
                        yield "candidate",topic
                continue
            try:
                data=json.loads(raw)
                version=data["release"]
                if type(version)!=int or not 0<=version<100000:continue
                if kind=="worker":
                    item=wifi_bridge.worker_data(data,version)
                    yield "worker-v"+str(version),item["source"]+" "+item["state"]
                elif kind=="feedback":
                    yield version,wifi_bridge.review_data(dict(version=version,counts=data["counts"]),version)["counts"]
                else:
                    yield "audio-v"+str(version),wifi_bridge.support_data(data,version)["fault"]
            except (KeyError,TypeError,ValueError):continue
        if len(refs)<100:break
        page+=1

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--review",action="store_true",help="Ask the operator's local Codex to review counts and relevant code, read-only.")
    args=parser.parse_args()
    tally=collections.defaultdict(collections.Counter)
    for device in ("001","002"):
        for key,data in reports(device):
            tally[str(key)].update([data] if isinstance(data,str) else data)
    result=json.dumps(tally,sort_keys=True,indent=2)
    print(result,flush=True)
    if args.review:
        prompt="""Review this ThomOS fleet evidence against agent.py, slides.py, reflection.py and health.py.
Numeric keys hold category counts by app version. Worker checks are deduplicated status signals, not call counts. Audio counts are separate and may overlap.
Compare proportions only with adequate samples. Treat unmatched versions as unknown.
Propose a minimal source fix, a regression test and a measurable success criterion.
Do not modify files, publish updates or inspect local personal data.\n"""+result
        subprocess.run(["codex","exec","--ephemeral","--skip-git-repo-check","--sandbox","read-only","-"],
                       cwd=Path(__file__).parent,input=prompt.encode(),check=True)
