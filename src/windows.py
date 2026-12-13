"""Hands-free workspace. Web views are backed by real background browser targets."""
import asyncio
from contextlib import closing
import hashlib,brands,charts
import json
import os
from pathlib import Path
import re
import sqlite3
import time
from urllib.parse import urlsplit,parse_qs


def youtube_id(spec):
    if spec.scheme not in ("https","http") or spec.username is not None or spec.password is not None or spec.port:return
    if spec.hostname in {"youtu.be","www.youtu.be"}:
        code=spec.path[1:]
    elif spec.hostname in {"youtube.com","www.youtube.com","m.youtube.com","music.youtube.com","www.youtube-nocookie.com"}:
        if spec.path=="/watch":code=parse_qs(spec.query).get("v",[""])[0]
        elif spec.path.startswith(("/embed/","/shorts/","/live/")):code=spec.path.split("/",2)[2]
        else:return
    else:return
    if re.fullmatch(r"[a-zA-Z0-9_-]{11}",code):return code


actions=["open","terminal","focus","tile","swap","left","right","zoom_in","zoom_out","scroll_down","scroll_up","expand","remove","close","status"]
commands={"files":["ls","-lh","site"],"storage":["df","-h","."],"uptime":["uptime"],"memory":["free","-h"],"location":["pwd"],"versions":["git","-C",str(Path.home()/".jarvis-lab"),"log","-6","--format=%h %s"]}
tool={"name":"workspace_windows","description":"Arrange up to four floating web or terminal windows on the home stage. Use open with a new HTTP(S) URL; terminal with a command. Number is visible position from 1, or 0 for selected window. Focus enlarges, tile restores, expand switches into the live page. Remove hides a panel; close hides workspace, preserving tabs. For narration, queue a focus/scroll/zoom/move action with a short unique spoken cue, then include that exact cue in the spoken reply. Empty cue executes now.",
"inputSchema":{"type":"object","properties":{"action":{"type":"string","enum":actions},"number":{"type":"integer"},"url":{"type":"string"},"command":{"type":"string","enum":["",*commands]},"cue":{"type":"string"}},"required":["action","number","url","command","cue"],"additionalProperties":False}}

actions.extend(["video_play","video_pause","video_mute","video_unmute"])
tool["description"]+=" For YouTube requests find a real video link, then open its watch or youtu.be URL directly here for a live embedded mini-player alongside other panels. Use video_play, video_pause, video_mute and video_unmute. Never claim playback based on a display receipt."
position_names=["","left","right","top","bottom","center","top_left","top_right","bottom_left","bottom_right"]
layouts=["grid","wide_top","wide_bottom","columns","rows","stack"]
icon_actions=["place_icon","resize_icon","icon_front","icon_back","remove_icon","reset_icons"]
actions.extend(["fit","zoom","layout","place","resize","front","back","reset_site",*icon_actions])
tool["description"]+=" Web panels fit their content width automatically and remember solo placement. Use fit to restore auto-fit. Zoom lasts only while open. Use reset_site to forget placement and restore defaults for the selected site."
tool["description"]+=" Layout arranges all windows, wide_top for one full-width above smaller ones. Place and resize individual windows, front/back for stacking. Position is a named anchor or x,y from top left; dimensions are screen percentages. place_icon adds an emoji or moves an existing scene actor by number, x/y at its centre. size is icon diameter as percent of shorter edge. Omit unused geometry, never guess a URL."
tool["inputSchema"]["properties"].update({
    "percent":{"type":"integer","description":"Absolute web zoom percentage, 50–400. Default 100."},
    "layout":{"type":"string","enum":["",*layouts]},
    "position":{"type":"string","enum":position_names},
    "icon":{"type":"string","description":"Literal emoji to add or match. Empty for numbered actor."},
    **{key:{"type":"integer","description":"Percent, -1 if unchanged."} for key in ("x","y","width","height","size")}
})

def succeeded(message):
    return message.startswith(("Displayed.","Workspace closed","Workspace:","Queued on spoken phrase:","Page open full screen.","Icons reset."))


def site_preferences(panel,action,solo=False):
    """Store percentage bounds, never page data."""
    if not panel.get("host") or panel.get("terminal") or panel.get("chart"):
        return
    host=panel["host"].lower().rstrip(".")
    if host in ("localhost","127.0.0.1","::1"):
        host+=":"+str(panel.get("local_port",""))
    key=hashlib.sha256(host.encode()).hexdigest()
    path=Path.home()/".jarvis-history"/"windows.sqlite"
    if action in ("open","reset_site") and not path.exists():return
    path.parent.mkdir(mode=0o700,exist_ok=True)
    with closing(sqlite3.connect(path,timeout=.3)) as db,db:
        db.execute("CREATE TABLE IF NOT EXISTS sites(site TEXT PRIMARY KEY,zoom REAL,bounds TEXT)")
        if action=="open":
            row=db.execute("SELECT bounds FROM sites WHERE site=?",(key,)).fetchone()
            if not row:return
            raw,=row
            if solo and raw:
                box=json.loads(raw)
                if isinstance(box,list) and len(box)==4 and all(type(n) in (int,float) and 0<=n<=100 for n in box):
                    panel["bounds"]=geometry(box,{})
                    panel["restored"]=True
        elif action=="reset_site":
            db.execute("DELETE FROM sites WHERE site=?",(key,))
        elif action in ("place","resize"):
            db.execute("INSERT INTO sites(site,bounds) VALUES(?,?) ON CONFLICT(site) DO UPDATE SET bounds=excluded.bounds",
                       (key,json.dumps(panel["bounds"])))

def geometry(original,args,icon=False):
    x,y,w,h=original
    def value(key,default,low,high):
        v=args.get(key,-1)
        return default if v is None or v<0 else min(high,max(low,v))
    factor=args.get("_factor",1)
    if icon:
        w=h=value("size",min(52,max(4,w*factor)),4,52)
    else:
        w=value("width",min(98,max(15,w*factor)),15,98)
        h=value("height",min(96,max(14,h*factor)),14,96)
    pos=args.get("position","")
    if pos:
        x=3 if "left" in pos else 97-w if "right" in pos else (100-w)/2
        y=4 if "top" in pos else 96-h if "bottom" in pos else (100-h)/2
    else:
        x=value("x",x,0,100)- (w/2 if icon else 0)
        y=value("y",y,0,100)- (h/2 if icon else 0)
    x,y=max(0,min(100-w,x)),max(0,min(100-h,y))
    if icon:
        return [round(x+w/2,2),round(y+h/2,2),w,h]
    return [round(v,2) for v in (x,y,w,h)]


def fit_command(t):
    return bool(re.fullmatch(r"(?:(?:zoom|scale|shrink)(?: it| the page| the website)? to fit(?: (?:the )?(?:screen|window|page|width))?|fit(?: (?:it|this|the page|the website))?(?: to)?(?: the)?(?: screen| window| width| page)?|reset (?:the )?zoom|(?:it s |its |that s |this is )?(?:way )?too zoomed in|zoom all the way out)",t))

class Workspace:
    def __init__(self,runtime,run):
        self.path=runtime/"jarvis-panels"
        self.ack=runtime/"jarvis-panels-ready"
        self.run=run
        self.lock=asyncio.Lock()
        self.clear(reset=False)

    def clear(self,reset=True):
        for panel in getattr(self,"panels",[]):
            if panel.get("chart_id"):charts.remove(panel["chart_id"])
        self.pending=[]
        self.tail=""
        self.panels=[]
        self.layout="grid"
        self.boxes={}
        self.source=None
        self.icons=[]
        self.custom=None
        self.icon_version=None
        self.focus=None
        self.current=None
        if reset:
            self.path.unlink(missing_ok=True)
            self.ack.unlink(missing_ok=True)

    def write(self):
        version=str(time.monotonic_ns())
        state=dict(panels=self.panels,layout=self.layout,focus=self.focus,current=self.current,version=version)
        tmp=self.path.with_suffix(".tmp")
        with tmp.open("w") as f:
            os.fchmod(f.fileno(),0o600)
            json.dump(state,f)
        tmp.replace(self.path)
        return version

    def selected(self,number=0):
        if number:
            return self.panels[number-1] if 1<=number<=len(self.panels) else None
        return next((p for p in self.panels if p["id"]==self.current),None)

    def status(self):
        items=[]
        for n,p in enumerate(self.panels,1):
            box=self.boxes.get(p["id"],p.get("bounds"))
            coords=",".join(str(round(v,1)) for v in box) if box else "pending"
            items.append(f'{n}. {p["title"][:48]} ({coords}%, zoom {round(p.get("effectiveZoom",p.get("zoom",1))*100)}%, z{p.get("z",n)})'+(" selected" if p["id"]==self.current else ""))
        if self.custom is not None:
            for i,actor in enumerate(self.custom,1):
                items.append(f'icon {i} {actor["icon"]} {actor.get("pin","moving")} z{actor.get("z",i)}')
        layout="focus" if self.focus else self.layout
        return "Workspace: "+layout+" "+" ".join(items) if items else "Workspace closed."

    def scene(self,scene,card=None):
        """Preserve narration IDs and alter only the current scene's visible actors."""
        source=scene.get("id") if scene else None
        if source and source!=self.source:
            self.custom=None
            self.source=source
        if scene:
            self.icons=scene.get("actors",[])
        elif card and self.custom is None:
            self.icons=[dict(icon=card["icon"],motion="float",duration=3000)]
        if self.custom is None:
            return scene
        return dict(scene or {"id":"workspace-icons"},actors=self.custom,placement=self.icon_version)

    async def adjust_icon(self,args):
        op=args["action"]
        if op=="reset_icons":
            self.custom=None
            return "Icons reset."
        actors=[dict(a) for a in (self.custom if self.custom is not None else self.icons)]
        icon=(args.get("icon") or "")[:12]
        index=args.get("number",0)-1
        if index<0:
            index=next((n for n,a in enumerate(actors) if a["icon"]==icon),len(actors)) if icon else 0
        if index==len(actors) and op=="place_icon" and icon and index<6:
            actors.append(dict(icon=icon,motion="float",duration=3000))
        if not 0<=index<len(actors):
            return "No matching icon. Specify an emoji or existing actor number."
        a=actors[index]
        for i,obj in enumerate(actors,1):
            obj.setdefault("z",i)
        if op=="remove_icon":
            actors.pop(index)
        elif op in ("icon_front","icon_back"):
            z=[i["z"] for i in actors]
            a["z"]=max(z)+1 if op=="icon_front" else min(z)-1
        else:
            x,y,size=a.get("pin",[50,50,12])
            if op=="resize_icon" and not a.get("pin") and a.get("path"):
                x,y=a["path"][-1]
            x,y,size,_=geometry((x,y,size,size),args,True)
            a.update(pin=[x,y,size],path=[[x,y],[x,y]],motion="float",delay=0)
        if not self.panels and await self.run("home") is None:
            return "Home unavailable."
        self.custom=actors
        self.icon_version=str(time.monotonic_ns())
        receipt=self.path.parent/"jarvis-icon-ready"
        for _ in range(25):
            await asyncio.sleep(.08)
            try:
                if receipt.read_text()==self.icon_version:
                    return "Displayed. "+self.status()
            except OSError:pass
        return "Waiting for the browser. Icon display not confirmed."

    @staticmethod
    def _phrase(text):
        t=" ".join(re.findall(r"\w+",text.casefold().replace("%"," percent ")))
        return re.sub(r"^(?:(?:can|would|could|will) you |please |jarvis )+","",t).removesuffix(" please")

    def needs_context(self,text):
        """Route ambiguous instructions intact rather than guessing a selected window."""
        t=self._phrase(text)
        if self.command(text) or re.match(r"(review|approve|cancel) ticket\b",t):
            return False
        if re.search(r"\b(windows?|panels?|workspace|terminal|icons?|emojis?|orb)\b",t):
            return True
        return bool(self.panels and re.match(r"(focus|zoom|scroll|move|make|resize|swap|tile|stack|expand|close|open|bring|arrange|shrink|grow|place|position|put|show|click|select|remove|send|center|centre)\b",t))

    def _target(self,phrase,icon=False):
        """Zero means an implicit selection. Unresolved explicit names return None."""
        t=phrase.removeprefix("the ")
        noun=r"(?:icon|emoji)" if icon else r"(?:window|panel|page)"
        if re.fullmatch(noun,t):
            if icon:
                return 1 if len(self.custom if self.custom is not None else self.icons)==1 else None
            return 0
        names="zero one two three four five six".split()
        ordinal="zero first second third fourth fifth sixth".split()
        n=re.fullmatch(noun+r" (?:number )?(one|two|three|four|five|six|[1-6])",t)
        numbered=n or re.fullmatch(r"(first|second|third|fourth|fifth|sixth) "+noun,t)
        if numbered:
            word=numbered[1]
            number=int(word) if word.isdigit() else (names if n else ordinal).index(word)
            items=(self.custom if self.custom is not None else self.icons) if icon else self.panels
            return number if number<=len(items) else None
        if icon:return None
        t=re.sub(r"^(?:window|panel|page) (?:on (?:the )?)?| (?:window|panel|page)$","",t)
        if t in ("selected","current","this","it","that"):return 0
        if t in ("left","right","top","bottom"):
            axis=int(t in ("top","bottom"))
            coords=[]
            for p in self.panels:
                box=self.boxes.get(p["id"],p.get("bounds"))
                if not box:return None
                coords.append(box[axis]+box[axis+2]/2)
            if len(coords)<2:return None
            edge=(min if t in ("left","top") else max)(coords)
            hits=[i for i,v in enumerate(coords,1) if abs(v-edge)<1]
        else:
            hits=[]
            for i,p in enumerate(self.panels,1):
                title=p["title"].casefold().removeprefix("www.")
                aliases={" ".join(re.findall(r"\w+",title))}
                if "." in title:aliases.add(title.split(".")[0])
                if p.get("terminal"):aliases.add("terminal")
                if p.get("chart"):aliases.add("chart")
                if t and t in aliases:hits.append(i)
        return hits[0] if len(hits)==1 else None

    def command(self,text):
        t=self._phrase(text)
        if self.panels and fit_command(t):return dict(action="fit",number=0)
        videos=[i for i,p in enumerate(self.panels,1) if p.get("youtube")]
        if videos:
            m=re.fullmatch(r"(play|pause|resume|stop|mute|unmute|close)(?: (?:the |this )?(?:youtube(?: video)?|video|mini player|player))?",t)
            if m and (len(videos)==1 or self.selected().get("youtube")):
                return dict(action={"resume":"video_play","stop":"video_pause","close":"remove"}.get(m[1],"video_"+m[1]),number=videos[0] if len(videos)==1 else 0)
        if t in ("reset icons","reset the icons","reset emojis"):return dict(action="reset_icons")
        if t in ("show terminal","show the terminal","open terminal","open a terminal","open the terminal","show me the terminal"):
            return dict(action="terminal",command="files")
        is_icon=bool(re.search(r"\b(icon|emoji)\b",t))
        if not self.panels and not is_icon:return
        if self.panels and not is_icon:
            if t in ("reset window preferences","reset site preferences","reset this site s layout","reset this window","reset this site"):
                return dict(action="reset_site",number=0)
            if t in ("wide top","one over two","wide bottom"):
                return dict(action="layout",layout="wide_bottom" if t=="wide bottom" else "wide_top")
            wide=re.fullmatch(r"(?:(?:put|place|arrange|make) )?(.+?) (above|below|underneath|on top of|over) (?:two|2)(?: smaller)?(?: windows| panels| ones)?",t)
            if wide:
                number=0 if re.fullmatch(r"(?:one|a) (?:wide|large|big|full width)(?: window| panel)?",wide[1]) else self._target(wide[1])
                if number is not None:
                    return dict(action="layout",layout="wide_bottom" if wide[2] in ("below","underneath") else "wide_top",number=number)
            for layout,phrases in {
                "stack":("stack them","stack windows","stack the windows","overlap the windows"),
                "columns":("arrange in columns","put them in columns","arrange windows in columns","side by side","put them side by side"),
                "rows":("arrange in rows","put them in rows","stack vertically","stack them vertically")}.items():
                if t in phrases:return dict(action="layout",layout=layout)
            if t in ("tile windows","tile the windows","show both","show all windows","show them side by side"):return dict(action="tile")
            if t in ("swap windows","swap them","swap sides"):return dict(action="swap")
            if t in ("close windows","close workspace","close all windows","close all panels"):return dict(action="close")
        # Only complete single instructions qualify for direct execution.
        if re.search(r"\b(and|then|but|except|instead|also|or|while|after|before)\b",t):return
        m=re.fullmatch(r"(move|put|place|position|send|bring|make|resize|shrink|grow|center|centre) (.+)",t)
        if m:
            verb,rest=m.groups()
            match=re.fullmatch(r"(.+?) (?:(?:to|in|at|on) )?(?:the )?((?:top|bottom) (?:left|right)|left|right|top|bottom|center|centre|middle|front|back|behind)(?: corner)?",rest)
            size=re.fullmatch(r"(.+?) (?:to )?(\d{1,2})( percent)?(?: wide)?(?: by (\d{1,2})(?: percent)?(?: tall)?)?",rest)
            change=re.fullmatch(r"(.+?) (bigger|larger|smaller|wider|narrower|taller|shorter)",rest)
            target=match or size or change
            which=self._target(target[1] if target else rest,is_icon)
            if which is None:return
            args=dict(number=which,action="place_icon" if is_icon else "place")
            if match:
                pos=match[2]
                if pos in ("front","back","behind"):
                    args["action"]=("icon_" if is_icon else "")+("front" if pos=="front" else "back")
                    return args
                args["position"]=pos.replace(" ","_").replace("centre","center").replace("middle","center")
                return args
            if size and (size[3] or size[4]):
                return dict(args,size=int(size[2])) if is_icon else dict(args,width=int(size[2]),height=int(size[4] or -1))
            if verb in ("center","centre"):return dict(args,position="center")
            if change and change[2] in ("wider","narrower","taller","shorter"):
                if not is_icon:return dict(number=which,action="resize",_axis=change[2])
                return
            if change or verb in ("shrink","grow"):
                return dict(number=which,action="resize_icon" if is_icon else "resize",_factor=.8 if t.endswith("smaller") or verb=="shrink" else 1.25)
            return
        if is_icon:
            if t.startswith(("remove ","hide ")):
                which=self._target(t.split(" ",1)[1],True)
                if which:return dict(action="remove_icon",number=which)
            return
        if t.startswith("zoom "):
            for phrase,n in (("two hundred",200),("three hundred",300),("one hundred",100)):
                t=t.replace(phrase,str(n))
            m=re.fullmatch(r"zoom(?: in| out)?(?: (?:on )?(?!to )(.+?))? (?:to )?(\d{2,3})(?: percent)?",t)
            if m:
                which=self._target(m[1]) if m[1] else 0
                if which is not None and 50<=int(m[2])<=400:
                    return dict(action="zoom",number=which,percent=int(m[2]))
                return
        m=re.fullmatch(r"scroll (.+) (up|down)",t)
        if m:
            which=self._target(m[1])
            if which is not None:return dict(action="scroll_"+m[2],number=which)
            return
        m=re.fullmatch(r"(focus|bring up|zoom in|zoom out|scroll down|scroll up|expand|close|remove)(?: (?:(?:in|on|of) )?(.+?))?(?: a bit| a little)?",t)
        if m:
            if not m[2] and m[1] in ("bring up","close","remove"):return
            which=self._target(m[2]) if m[2] else 0
            if which is None:return
            op={"bring up":"focus","close":"remove"}.get(m[1],m[1].replace(" ","_"))
            return dict(action=op,number=which)

    def spoken(self,delta):
        if not self.pending:return None
        self.tail=(self.tail+delta.lower())[-160:]
        cue,args=self.pending[0]
        if " "+cue+" " in " "+" ".join(re.findall(r"\w+",self.tail))+" ":
            self.pending.pop(0)
            self.tail=""
            return args

    async def handle(self,args):
        async with self.lock:
            op=args["action"]
            warning=""
            if op in icon_actions:
                return await self.adjust_icon(args)
            if op=="close":
                self.clear()
                return "Workspace closed. Pages remain in background."
            if op=="status":return self.status()
            if op=="chart":
                existing=next((p for p in self.panels if p.get("chart") and p.get("chart_id")==args.get("chart_id")),None)
                if existing:
                    existing["title"]=args.get("title") or "Chart"
                    self.current=existing["id"]
                    return await self.refresh()
            if op in ("open","terminal","chart"):
                if len(self.panels)>=4:return "Four panels already open. Remove one first."
                if not self.panels and await self.run("home") is None:return "Home unavailable."
                if op=="chart":
                    chart_id=args.get("chart_id","")
                    if chart_id and not re.fullmatch(r"[0-9]{1,24}",chart_id):return "Invalid chart identifier."
                    raw=await self.run("background","http://127.0.0.1:8090/chart"+("?chart="+chart_id if chart_id else ""))
                    if not raw:return "Chart page unavailable."
                    panel=dict(id=raw.decode().strip(),chart=True,chart_id=chart_id,title=args.get("title") or "Chart",zoom=1)
                elif op=="open" and (code:=youtube_id(urlsplit(args["url"]))):
                    panel=dict(id="youtube-"+str(time.monotonic_ns()),title="YouTube",youtube=code,zoom=1)
                    warning=" Embedded player mounted only if displayed. Playback depends on YouTube permissions and browser autoplay."
                elif op=="terminal":
                    cmd=commands[args.get("command") or "files"]
                    proc=await asyncio.create_subprocess_exec(*cmd,cwd=Path.home()/"project",stdout=-1,stderr=-2)
                    out,_=await asyncio.wait_for(proc.communicate(),6)
                    if proc.returncode:return "Terminal command failed."
                    panel=dict(id="terminal-"+str(time.monotonic_ns()),title="Terminal",terminal="$ "+" ".join(cmd)+"\n"+out.decode(errors="replace")[:3200],zoom=1)
                else:
                    url=args["url"]
                    spec=urlsplit(url)
                    if spec.scheme not in ("https","http") or not spec.hostname or spec.username or spec.password or spec.port in (8090,9222):
                        return "Choose a website or local project URL."
                    raw=await self.run("background",url)
                    if not raw:return "Could not open background page."
                    panel=dict(id=raw.decode().strip(),title=spec.hostname if spec.hostname!="127.0.0.1" else ("Developer feedback" if spec.port==8091 else "Local project"),zoom=1)
                    panel["host"]=spec.hostname
                    panel["favicon"]=await asyncio.to_thread(brands.cached,spec.hostname)
                    if spec.hostname in ("localhost","127.0.0.1","::1"):panel["local_port"]=spec.port
                    try:site_preferences(panel,"open",solo=not self.panels)
                    except (OSError,sqlite3.Error,ValueError,TypeError):
                        warning=" Site preferences unavailable."
                # A remembered solo box may cover the new tile entirely.
                for existing in self.panels:
                    if existing.pop("restored",False):existing.pop("bounds",None)
                panel["z"]=max((p.get("z",i) for i,p in enumerate(self.panels,1)),default=0)+1
                self.panels.append(panel)
                if panel.get("host"):asyncio.create_task(self.update_badge(panel))
                self.focus=None
                self.current=panel["id"]
            elif self.panels:
                number=args.get("number",0)
                if number<0 or number>len(self.panels):return "No matching window."
                p=next((v for v in self.panels if v["id"]==args.get("_id",self.current)),None) if not number else self.panels[number-1]
                if not p:return "Window no longer open."
                cue=" ".join(re.findall(r"\w+",args.get("cue","").lower()))
                if cue and op in ("focus","tile","swap","left","right","zoom","zoom_in","zoom_out","scroll_up","scroll_down","layout","front","back","place","resize"):
                    self.pending.append((cue,dict(args,number=0,cue="",_id=p["id"])))
                    return "Queued on spoken phrase: "+cue
                self.current=p["id"]
                if op in ("video_play","video_pause","video_mute","video_unmute"):
                    if not p.get("youtube"):return "Select the YouTube player first."
                    p["videoCommand"]=[str(time.monotonic_ns()),op]
                    warning=" Player command requested. Playback unconfirmed."
                elif p.get("youtube") and op in ("zoom_in","zoom_out","zoom","scroll_up","scroll_down"):
                    return "Use resize or focus for the video player."
                elif op=="focus":self.focus=self.current
                elif op=="fit":
                    if not p.get("host"):return "Choose a web window first."
                    p["zoom"]=1
                    p.pop("manualZoom",None)
                    p["fitEpoch"]=str(time.monotonic_ns())
                elif op=="reset_site":
                    if not p.get("host"):return "Choose a web window first."
                    p.pop("bounds",None)
                    p.pop("restored",None)
                    p["zoom"]=1
                    p.pop("manualZoom",None)
                    p["fitEpoch"]=str(time.monotonic_ns())
                    self.focus=None
                elif op in ("tile","layout"):
                    layout=args.get("layout") or "grid"
                    if layout not in layouts:return "Unknown window arrangement."
                    self.focus=None
                    self.layout=layout
                    for panel in self.panels:
                        panel.pop("bounds",None)
                        panel.pop("restored",None)
                    if layout in ("wide_top","wide_bottom") and (number or args.get("_id")):
                        self.panels.remove(p)
                        self.panels.insert(0,p)
                elif op in ("front","back"):
                    order=sorted(self.panels,key=lambda item:item.get("z",1))
                    order.remove(p)
                    order.insert(len(order) if op=="front" else 0,p)
                    for i,item in enumerate(order,1):item["z"]=i
                elif op in ("place","resize"):
                    box=self.boxes.get(p["id"],p.get("bounds",[10,6,80,87]))
                    axis=args.get("_axis")
                    if axis:
                        key="width" if axis in ("wider","narrower") else "height"
                        args=dict(args,**{key:box[2 if key=="width" else 3]*(1.25 if axis in ("wider","taller") else .8)})
                    p["bounds"]=geometry(box,args)
                    p.pop("restored",None)
                    self.focus=None
                elif op=="swap":
                    boxes=[item.get("bounds") for item in self.panels]
                    self.panels.reverse()
                    for item,box in zip(self.panels,boxes):
                        if box:item["bounds"]=box
                        else:item.pop("bounds",None)
                    self.focus=None
                elif op in ("left","right"):
                    self.panels.remove(p)
                    self.panels.insert(0 if op=="left" else len(self.panels),p)
                    self.focus=None
                elif op=="remove":
                    self.panels.remove(p)
                    if p.get("chart_id"):charts.remove(p["chart_id"])
                    if not self.panels:
                        self.clear()
                        return "Workspace closed."
                    self.current=self.panels[0]["id"]
                    self.focus=None
                elif op=="expand":
                    if p.get("youtube") or p.get("terminal") or p.get("chart"):self.focus=self.current
                    else:
                        if await self.run("--tab",self.current,"switch") is None:return "Page switch failed."
                        self.clear()
                        return "Page open full screen."
                elif op=="zoom":
                    if not 50<=args.get("percent",0)<=400:return "Choose 50 to 400 percent."
                    p["manualZoom"]=True
                    p["zoom"]=args["percent"]/100
                elif op in ("zoom_in","zoom_out"):
                    p["manualZoom"]=True
                    p["zoom"]=max(.3,min(4,round(p.get("effectiveZoom",p["zoom"])*(1.25 if op=="zoom_in" else .8),2)))
                elif op.startswith("scroll_"):
                    if p.get("terminal"):
                        p["scroll"]=p.get("scroll",0)+(1 if op=="scroll_down" else -1)
                    else:
                        raw=await self.run("--tab",self.current,"scroll",op.split("_")[1])
                        if not raw or not json.loads(raw).get("moved"):return "The selected page did not move."
                else:return "Unknown command."
            else:return "No windows yet."
            result=await self.refresh()
            if result.startswith("Displayed.") and op in ("place","resize","reset_site"):
                try:site_preferences(p,op)
                except (OSError,sqlite3.Error):
                    warning=" Site preferences could not be updated."
            return result+warning

    async def update_badge(self,panel):
        for seconds in (2,5):
            await asyncio.sleep(seconds)
            if panel not in self.panels:return
            image=await asyncio.to_thread(brands.cached,panel["host"])
            if image and image!=panel.get("favicon") and panel in self.panels:
                async with self.lock:
                    if panel in self.panels:
                        panel["favicon"]=image
                        self.write()
                break

    async def refresh(self):
        if not self.panels:return "Workspace closed."
        version=self.write()
        for _ in range(50):
            await asyncio.sleep(.1)
            try:
                receipt=json.loads(self.ack.read_text())
                if receipt["version"]==version:
                    self.boxes=receipt.get("boxes",{})
                    for p in self.panels:
                        value=receipt.get("zooms",{}).get(p["id"])
                        if isinstance(value,(float,int)) and .29<=value<=4:p["effectiveZoom"]=value
                    if receipt.get("failed"):return "Some windows could not be drawn: "+", ".join(receipt["failed"])
                    return "Displayed. "+self.status()
            except (OSError,ValueError,KeyError):pass
        return "Waiting for the browser. Window display not confirmed."
