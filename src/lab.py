"""Rehearse a local site in a disposable, networkless Chromium instance."""
import json, os, re, shutil, subprocess, tempfile, threading
from pathlib import Path

root=Path.home()/".jarvis-lab"
site=Path.home()/"project/site"
draft=site.parent/"rehearsal"
lock=threading.Lock()
tool={"name":"site_lab","description":"Snapshot a local site, prepare a copy under rehearsal/, test or replay immutable non-sensitive browser steps without network or a live profile, list versions, publish or restore only at user request. URL is a local relative filename. A failed test returns diagnostic evidence. Never enter personal information.",
"inputSchema":{"type":"object","properties":{
 "action":{"type":"string","enum":["snapshot","prepare","test","replay","versions","publish","restore"]},
 "version":{"type":"string"},"file":{"type":"string"},
 "steps":{"type":"array","items":{"type":"object","properties":{"action":{"type":"string","enum":["click","visible","text","down","up"]},"value":{"type":"string"}},"required":["action","value"],"additionalProperties":False}}},
 "required":["action","version","file","steps"],"additionalProperties":False}}

def git(*args):
    return subprocess.run(["git","-c","user.name=VoiceLab","-c","user.email=local@localhost",*args],
        cwd=root,check=True,capture_output=True,timeout=15,text=True).stdout.strip()

def checked(path):
    if not path.is_dir() or path.is_symlink():
        raise ValueError("Missing or unsafe site")
    for p in path.rglob("*"):
        if p.is_symlink() or not (p.is_file() or p.is_dir()) or p.name.startswith("."):
            raise ValueError("Exclude hidden files, links and devices before testing")

def snapshot():
    checked(site)
    if not (root/".git").exists():
        git("init","-q")
    if (root/"site").exists():
        shutil.rmtree(root/"site")
    shutil.copytree(site,root/"site")
    git("add","-Af","--","site")
    if git("status","--porcelain","--","site"):
        git("commit","-qm","Site checkpoint","--","site")
    return git("rev-parse","--short","HEAD")

runner=r"""
const {chromium}=require('/opt/voice/playwright')
const fs=require('fs')
const recipe=JSON.parse(fs.readFileSync(0,'utf8'))
;(async()=>{
 const b=await chromium.launch({executablePath:'/usr/lib/chromium/chromium',args:['--disable-gpu','--disable-dev-shm-usage']})
 let step=0
 try{
  const p=await b.newPage({serviceWorkers:'block'})
  p.setDefaultTimeout(1800)
  const errors=[]
  p.on('pageerror',e=>errors.push(e.name))
  await p.goto('file:///site/'+recipe.file)
  for(const s of recipe.steps){
    step++
    if(s.action==='click')await p.locator(s.value).first().click()
    else if(s.action==='visible')await p.locator(s.value).first().waitFor({state:'visible'})
    else if(s.action==='text')await p.getByText(s.value).first().waitFor({state:'visible'})
    else if(['down','up'].includes(s.action)){
      const n=await p.evaluate(()=>scrollY)
      await p.mouse.wheel(0,s.action==='up'?-550:550)
      await p.waitForFunction(y=>scrollY!==y,n)
    }else throw Error('Invalid step')
  }
  await p.waitForTimeout(250)
  if(!await p.locator('body').isVisible())errors.push('Empty page')
  console.log(JSON.stringify({passed:!errors.length,step,errors:errors.slice(0,4)}))
 }catch(e){console.log(JSON.stringify({passed:false,step,error:e.name,reason:'Check local file, selector or expected state'}))}
 finally{await b.close()}
})()
"""

def test(path,recipe):
    checked(path)
    if not re.fullmatch(r"[A-Za-z0-9_ /.-]+\.html",recipe["file"]) or ".." in recipe["file"] or not (path/recipe["file"].lstrip("/")).is_file():
        raise ValueError("Select a local HTML file")
    cmd=["bwrap","--unshare-all","--die-with-parent","--new-session","--clearenv","--setenv","PATH","/usr/bin","--setenv","HOME","/tmp",
         "--ro-bind","/usr","/usr","--symlink","usr/lib","/lib","--symlink","usr/bin","/bin","--ro-bind","/etc/fonts","/etc/fonts",
         "--ro-bind","/opt/voice/playwright","/opt/voice/playwright","--ro-bind",str(path),"/site",
         "--dev","/dev","--proc","/proc","--tmpfs","/tmp","--chdir","/tmp","node","-e",runner]
    result=subprocess.run(cmd,input=json.dumps(recipe),text=True,capture_output=True,timeout=25)
    if result.returncode:
        raise RuntimeError("Isolated Chromium failed to start")
    return json.loads(result.stdout)

THEME='/* ThomOS Tide · add class="thomos" to body. Scoped to the app. */\nbody.thomos{color-scheme:dark;--deep:#06131f;--ink:#effcff;--muted:#a4bfce;--mint:#77f2d3;--sky:#71cfff;--line:#94dff22d;--panel:#102638e8;--accent:var(--mint);background:radial-gradient(ellipse at 82% 0%,#143b51,transparent 55%),var(--deep);color:var(--ink);font:500 clamp(16px,1.6vw,21px)/1.52 system-ui,sans-serif;min-height:100dvh;margin:0}\n.thomos *{box-sizing:border-box}\n.thomos main{width:min(100%,68rem);margin:auto;padding:clamp(20px,5vw,68px) clamp(18px,5vw,60px) 96px}\n.thomos :is(h1,h2,h3){line-height:1.14;letter-spacing:-.035em;text-wrap:balance;margin:.4em 0 .75em}\n.thomos h1{font-size:clamp(2rem,5vw,4rem)}\n.thomos :is(.muted,small){color:var(--muted)}\n.thomos .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1rem}\n.thomos :is(.panel,dialog){border:1px solid var(--line);background:var(--panel);border-radius:24px;color:inherit;padding:clamp(16px,2.6vw,32px);box-shadow:0 18px 52px #0002}\n.thomos :is(button,input,select,textarea){font:inherit;min-height:48px;padding:.58em 1em;border:1px solid var(--line);border-radius:15px;color:inherit;background:#071827;max-width:100%}\n.thomos button{border-radius:99px;font-weight:700;background:var(--accent);color:var(--deep);cursor:pointer;transition:filter .16s,transform .16s}\n.thomos button.secondary{background:#22455b;color:var(--ink)}\n.thomos button:hover{filter:brightness(1.1)}\n.thomos button:active{transform:scale(.98)}\n.thomos button:disabled{opacity:.55;cursor:default}\n.thomos a{color:var(--sky)}\n.thomos :focus-visible{outline:3px solid var(--sky);outline-offset:4px}\n.thomos table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}\n.thomos :is(td,th){text-align:left;padding:.72em;border-bottom:1px solid var(--line)}\n@media(prefers-reduced-motion:reduce){.thomos *{transition:none!important;animation:none!important}}\n'
def theme():
    checked(draft)
    path=draft/"thomos-tide.css"
    if not path.exists():
        with path.open('x') as f:f.write(THEME)
    return ' New apps use <link rel="stylesheet" href="thomos-tide.css"> and <body class="thomos"><main>. Use .grid, .panel, .muted, button.secondary. Preserve existing designs.'

def handle(args):
    action=args["action"]
    with lock:
        root.mkdir(mode=0o700,exist_ok=True)
        recipe=root/"recipe.json"
        if action=="versions":
            return git("log","-20","--format=%h %ci") if (root/".git").exists() else "No versions yet"
        if action=="snapshot":
            return snapshot()
        if action=="prepare":
            if draft.exists():
                return "Existing rehearsal/ preserved. Continue editing it."+theme()
            version=snapshot()
            shutil.copytree(site,draft)
            (root/"base").write_text(version)
            return "Edit rehearsal/ only. Site version "+version+theme()
        if action=="test":
            steps=[dict(action=s["action"],value=s["value"][:150]) for s in args["steps"][:16]]
            recipe.write_text(json.dumps(dict(file=args["file"] or "index.html",steps=steps)))
        if action in ("test","replay"):
            if not recipe.exists():
                return "No test recorded. Supply local steps first."
            return json.dumps(test(draft,json.loads(recipe.read_text())))
        if action not in ("restore","publish"):
            raise ValueError("Unknown action")
        before=snapshot()
        if action=="restore":
            version=args["version"]
            if not re.fullmatch("[a-f0-9]{7,40}",version):
                raise ValueError("Use a listed version")
            git("restore","--source="+version,"--worktree","--","site")
            source=root/"site"
        else:
            if not recipe.exists() or not (root/"base").exists() or before!=(root/"base").read_text():
                return "Publish blocked. Missing rehearsal checks or the live site changed."
            source=draft
        checked(source)
        with tempfile.TemporaryDirectory(dir=site.parent) as scratch:
            tmp=Path(scratch)
            shutil.copytree(source,tmp/"candidate")
            checks=json.loads(recipe.read_text()) if action=="publish" else dict(file="index.html",steps=[])
            evidence=test(tmp/"candidate",checks)
            if not evidence["passed"]:
                return "Unchanged. "+json.dumps(evidence)
            site.rename(tmp/"old")
            try:
                (tmp/"candidate").rename(site)
                after=snapshot()
            except Exception:
                if site.exists():
                    site.rename(tmp/"failed")
                (tmp/"old").rename(site)
                raise
            if action=="publish":
                draft.rename(root/("published-"+os.urandom(6).hex()))
                recipe.unlink(missing_ok=True)
            return f"Site now {after}, rollback version {before}."

class PreviewFeedback:
    """Summarise local browser receipts without sending app text to the worker."""
    def __init__(self):
        self.active=False
        self.last=None
        self.sent=set()

    def observe(self,view):
        import re
        if not isinstance(view,dict) or view.get("private") or view.get("screen")!="local preview":
            return "",False
        frame=view.get("render")
        if not isinstance(frame,dict):return "",False
        kinds=r"(?:TypeError|ReferenceError|SyntaxError|RangeError|script error|console error|[a-z]{2,16} (?:failed|HTTP [45]\d\d))"
        faults=tuple(sorted({e for e in frame.get("issues",[]) if isinstance(e,str) and re.fullmatch(kinds,e)}))
        state=(frame.get("document"),bool(frame.get("ready")),bool(frame.get("painted")),bool(frame.get("overflow")),faults)
        if state==self.last and not (self.active and faults and faults not in self.sent and len(self.sent)<3):
            return "",False
        self.last=state
        note="Local preview "+("loaded" if state[1] else "loading")
        if state[2]:note+=", first content painted"
        if state[3]:note+=", horizontal overflow"
        if faults:note+=", observed "+", ".join(faults)
        repair=bool(self.active and faults and faults not in self.sent and len(self.sent)<3)
        if repair:self.sent.add(faults)
        return note,repair
