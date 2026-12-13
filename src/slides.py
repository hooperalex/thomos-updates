"""Spoken and explicit controls share one deck. Only an explicit cue changes slides."""
import re
import time
import companion, media

actor = companion.scene_tool["inputSchema"]["properties"]["actors"]
tool = {"name":"present_slides","description":"Create an animated deck or move to exactly one slide. Each slide stays visible until changed. first label is visible, narration is spoken. Follow automatically by default. Give each scene a short concrete cue spoken as the scene begins. Set follow=false only for explicit manual mode. Set slides=[] for controls and number=0 unless jumping.",
 "inputSchema":{"type":"object","properties":{
 "action":{"type":"string","enum":["create","next","back","replay","go","pause","resume","close","status"]},
 "number":{"type":"integer"},"follow":{"type":"boolean"},
 "slides":{"type":"array","items":{"type":"object","properties":{
 "label":{"type":"string"},"narration":{"type":"string"},"cue":{"type":"string"},"actors":actor},
 "required":["label","narration","cue","actors"],"additionalProperties":False}}},
 "required":["action","number","follow","slides"],"additionalProperties":False}}

def normal(s):
    return " ".join(re.findall(r"\w+",s.casefold()))

def control(text):
    t=re.sub(r"^(?:(?:can|could|would) you |please |jarvis )+","",normal(text)).removesuffix(" please")
    jump=re.fullmatch(r"(?:go to |show )?slide (\d+|one|two|three|four|five|six|seven|eight|nine|ten)",t)
    if jump:
        v=jump[1]
        return dict(action="go",number=int(v) if v.isdigit() else "_ one two three four five six seven eight nine ten".split().index(v))
    if t in ("rewind","rewind the story","go back a scene","previous scene"):return dict(action="rewind")
    if t in ("start over","rewind to the start","restart the story"):return dict(action="go",number=1)
    if re.fullmatch(r"(?:zoom in|zoom out|pull back|pan out|show the whole scene|zoom in on (?:the )?(?:rocket|nose cone|exhaust(?: plume)?|flames|payload|thrusters))",t):
        return dict(action="camera",cue=t)
    for action,phrases in {
        "next":["next","next one","next slide","go on","carry on","advance","move on","go to the next slide"],
        "back":["previous","previous one","previous slide","back","go back","go back a slide","one slide back"],
        "replay":["replay","replay slide","replay that","replay this slide","repeat slide","play that again","show that again"],
        "pause":["pause","pause the story","pause story","pause the animation","pause slides","hold that","freeze"],
        "resume":["resume","continue the story","resume the story","resume slides","continue"],
        "close":["close slides","stop the story","end the story","end presentation","stop slides","exit slides","close presentation"]}.items():
        if t in phrases:
            return dict(action=action)
    return None

class Deck:
    def __init__(self):
        self.pages=[]
        self.cast={}
        self.index=0
        self.view=None
        self.follow=False
        self.discard_cues()
        self.confirmed=False

    def handle(self,args):
        action=args["action"]
        if action=="create":
            pages=[]
            # Preserve a character across scenes, replay and a mid-story rewrite.
            cast=dict(self.cast)
            for source in args["slides"][:16]:
                visual=companion.Visuals()
                visual.animate({"actors":source["actors"],"cue":""})
                if not visual.scene:
                    raise ValueError("Slide needs an actor")
                actors=[]
                for actor in visual.scene["actors"]:
                    key=actor["icon"]
                    if not key:raise ValueError("An actor needs artwork")
                    if key not in cast:
                        cast[key]=key if key.startswith(("@","~")) else media.vary(key)
                    actors.append(dict(actor,icon=cast[key]))
                pages.append(dict(label=source["label"][:42],actors=actors,
                                  narration=source["narration"][:300],cue=normal(source["cue"])[:64]))
            if not pages:
                raise ValueError("Empty presentation")
            if args.get("follow",True):
                for page in pages[1:]:
                    page["cue"]=page["cue"] or normal(page["label"])
            self.cast=cast
            self.pages=pages
            self.index=0
            self.follow=args.get("follow",True)
        elif action=="close":
            self.__init__()
            return "Presentation closed."
        elif not self.pages:
            return "No presentation is open."
        elif action=="status":
            return self.status()
        elif action in ("pause","resume"):
            self.view["paused"]=action=="pause"
            self.discard_cues()
            return "Paused." if self.view["paused"] else "Resumed."
        elif action in ("next","back","go"):
            target={"next":self.index+1,"back":self.index-1,"go":args.get("number",0)-1}[action]
            if not 0<=target<len(self.pages):
                return "No slide in that direction. "+self.status()
            self.index=target
        elif action!="replay":
            raise ValueError("Unknown slide control")
        self.discard_cues()
        return self._show()

    def _show(self):
        page=self.pages[self.index]
        self.confirmed=False
        art={a["icon"] for a in page["actors"]}
        backdrop=""
        if art.intersection({"🚀","🪐","🌍","🌕","🌙"}):backdrop="orbital-dawn"
        elif art.intersection({"🌲","🌳","🦌","🏕️"}):backdrop="mist-pines"
        elif art.intersection({"🐬","🐠","🐳","🌊"}):backdrop="lagoon"
        self.view={"background":backdrop,"id":str(time.monotonic_ns()),"actors":page["actors"],"label":page["label"],
                   "follow":self.follow,"number":self.index+1,"total":len(self.pages),"paused":False}
        return self.status()+" Say naturally: "+page["narration"]

    def status(self):
        if not self.view:
            return "Slides closed."
        return "Slide %d of %d, %s (%s%s)."%(self.index+1,len(self.pages),self.view["label"],
            "displayed" if self.confirmed else "queued",", paused" if self.view["paused"] else "")

    def discard_cues(self):
        self.tail=""
        self.pending=0

    def acknowledge(self,ident):
        """Only the exact visible frame may release the next spoken transition."""
        if not self.view or ident!=self.view["id"]:
            return False
        self.confirmed=True
        self._advance()
        return True

    def _advance(self):
        if self.confirmed and self.pending and not self.view["paused"]:
            self.pending-=1
            self.index+=1
            self._show()

    def spoken(self,delta):
        if not self.view or not self.follow or self.view["paused"]:
            return
        # A delayed renderer can still be acknowledging N as we hear N+1 and N+2.
        # Keep matched cues, never a timer. Release at most one per visible frame.
        self.tail+=delta
        while self.index+self.pending+1<len(self.pages):
            page=self.index+self.pending
            cue=self.pages[page+1]["cue"].split()
            if not cue:
                break
            phrase=r"\W+".join(map(re.escape,cue))
            # Accept a distinctive cue noun even when narration paraphrases
            # the transition. Never jump past the next unconfirmed scene.
            previous=set(normal(self.pages[page]["narration"]).split())
            label=set(normal(self.pages[page+1]["label"]).split())
            generic={"first","second","third","another","after","before","finally","watch","scene","little","there","about","again","starts","comes","begins"}
            for word in set(cue):
                if len(word)<4 or word in generic:continue
                stem=word.removesuffix("s") if not word.endswith("ss") else word
                if {stem,stem+"s"} & previous:continue
                if word in label or (len(cue)>1 and word==cue[-1] and len(word)>4):
                    phrase+="|"+re.escape(stem)+"s?"
            match=re.search(r"(?<!\w)(?:"+phrase+r")(?!\w)",self.tail,re.I)
            if not match:
                break
            self.pending+=1
            self.tail=self.tail[match.end():]
        self.tail=self.tail[-180:]
        self._advance()

def demo():
    def item(icon,motion,delay=0,path=()):
        return dict(icon=icon,motion=motion,duration=3400,delay=delay,path=[dict(x=x,y=y) for x,y in path])
    return dict(action="create",follow=True,slides=[
        dict(label="Lift off",cue="",narration="Three, two, one… lift off! Look at the exhaust plume. Hot gas shoots down, pushing us up. Now the whole rocket glides into the darkness.",actors=[item("🚀","launch"),item("🌍","float",0,[(24,72),(24,72)])]),
        dict(label="In orbit",cue="moon",narration="The Moon keeps falling towards Earth, but it moves sideways so fast that it keeps missing.",actors=[item("🌍","float",0,[(50,50),(50,50)]),item("🌙","orbit",200)]),
        dict(label="Slingshot",cue="Saturn",narration="At Saturn, gravity bends our flight path into a giant slingshot.",actors=[item("🪐","float",0,[(66,46),(66,46)]),item("🚀","launch",250,[(9,80),(33,66),(63,71),(89,50),(83,24),(53,14),(22,18)])])])

# Mood describes Jarvis's delivery, never an inference about the listener.
palette={"calm":193,"curious":267,"playful":327,"excited":32,"gentle":153,"thoughtful":224,"warm":9}
mood_tool={"name":"set_mood","description":"Silently choose the orb colour for your own expressive tone. Use when your tone changes or the user asks.",
 "inputSchema":{"type":"object","properties":{"mood":{"type":"string","enum":list(palette)}},"required":["mood"],"additionalProperties":False}}

class Mood:
    def __init__(self):
        self.name=None
        self.tail=""
        self.until=0

    def express(self,name,hold=9):
        if name not in palette:
            raise ValueError("Unknown mood")
        self.name=name
        self.until=time.monotonic()+hold

    def spoken(self,delta):
        self.tail=(self.tail+delta)[-65:]
        if time.monotonic()<self.until:
            return
        line=normal(self.tail)
        for name,terms in (("playful","haha|hehe|cheeky|tickles|giggle|mischief|funny|silly|playful"),
                           ("excited","wow|hooray|amazing|awesome|excited|lift off|fantastic"),
                           ("gentle","sorry|take your time|no rush|alright|gentle|breathe"),
                           ("warm","love|lovely|welcome|beautiful|delighted"),
                           ("thoughtful","let me think|wonder|imagine|consider|thoughtful"),
                           ("calm","relax|peaceful|calm|quiet")):
            if re.search(r"(?:^| )(?:"+terms+r")$",line):
                self.express(name,4)
                return
        if "?" in delta:
            self.express("curious",3)

    def hue(self):
        return palette[self.name] if time.monotonic()<self.until else None

class SceneCamera:
    """Listen to played narration only. Cues never change the slide index."""
    cues=re.compile(r"\b(?P<wide>pull(?:ing)? back|zoom(?:ing)? out|pan(?:ning)? out|wider (?:view|scene|universe)|(?:whole|entire|full|surrounding) (?:picture|scene|rocket|space|sky)|around (?:us|the rocket)|rest of the solar system|vastness of space|surrounding stars|out into space|solar system|galaxies)\b"
                    r"|\b(?P<exhaust>exhaust|plume|nozzles?|thrusters?|rocket engines?|flames?|hot gases|burning fuel)\b"
                    r"|\b(?P<nose>nose cone|tip of the rocket|rocket s tip|payload)\b"
                    r"|\b(?P<center>zoom(?:ing)? in|closer look|close up|look closely)\b")
    def __init__(self):
        self.key=None
        self.shot=None
        self.tail=""
    def spoken(self,scene,delta,manual=False):
        if not scene or scene.get("paused"):return
        if self.key!=scene["id"]:
            self.__init__()
            self.key=scene["id"]
        actors=scene.get("actors",[])
        if not actors:return
        rocket=next((i for i,a in enumerate(actors) if a["icon"]=="🚀"),None)
        self.tail=(self.tail+delta)[-128:]
        matches=list(self.cues.finditer(normal(self.tail)))
        if not matches:return
        target=matches[-1].lastgroup
        if target in ("exhaust","nose") and rocket is None:return
        self.tail=""
        self.expires=None if manual or target=="wide" else time.monotonic()+3.6
        self.shot=dict(index=rocket or 0,target=target,zoom={"wide":1,"center":1.65}.get(target,2.2))
    def frame(self,scene):
        if scene and self.key==scene["id"] and self.shot:
            if self.expires is not None and time.monotonic()>=self.expires:
                self.shot=None
                return scene
            return dict(scene,camera=self.shot)
        return scene

def actor_at(icon,x,y,*route,motion="float",duration=2100):
    points=[(x,y),*(route or [(x,y)])]
    return dict(icon=icon,motion=motion,duration=duration,delay=0,
                path=[[a,b] for a,b in points])

# Visual vocabulary only. The model supplies the explanation and chooses
# the order through the words it actually speaks.
sun=actor_at("☀️",21,24)
sea=actor_at("🌊",27,72)
cloud=actor_at("☁️",68,24)
flower=actor_at("🌻",24,68)
earth=actor_at("🌍",50,50)
bee=actor_at("🐝",18,28,(36,35),(28,52))
illustrations={
    "water":[
        ("rain rainfall raindrops rains raining precipitation downpour", [cloud,actor_at("💧",68,37,(68,68)),sea]),
        ("heat heats warms sun evaporation evaporates evaporate vapor vapour rises rising steam", [sun,sea,actor_at("💧",36,68,(46,42),(61,24))]),
        ("condenses cools condensation clouds cloud droplets", [sea,actor_at("☁️",50,27,(68,24))]),
        ("rivers runoff flows collects ocean oceans", [sea,actor_at("💧",69,49,(58,72),(36,72))])],
    "honey":[
        ("nectar flowers flower pollen collects collect", [flower,bee]),
        ("hive return carries carry back home", [flower,actor_at("🐝",28,52,(47,24),(70,46)),actor_at("🏠",77,63)]),
        ("honeycomb wax cells thick thickens stored honey", [actor_at("🐝",38,35,(53,43)),actor_at("🍯",66,58)])],
    "orbit":[
        ("earth moon gravity around orbits orbit orbiting sideways",[earth,dict(icon="🌙",motion="orbit",duration=6700,delay=0,path=[])]),
        ("fall falls falling pulls pull toward towards",[earth,actor_at("🌙",82,24,(73,35),(65,45))])],
    "sky":[
        ("sun sunlight white light atmosphere",[sun,actor_at("✨",30,30,(52,45),(73,60))]),
        ("scatter scattering scattered scatters blue shorter blueish",[sun]+[actor_at("🔵",48,45,end) for end in [(73,21),(77,51),(56,74)]]),
        ("sunset red orange longer",[actor_at("🌅",24,65),actor_at("🟠",35,60,(79,48))])]
}

class Director:
    """Keep a subject on stage and animate its actions at the playback clock."""
    exclude=re.compile(r"\b(?:voice only|audio only|just (?:say|tell|answer|talk)|no (?:visuals?|animation)|do not show|don t show|without visuals|cancel|stop|password|passcode|email|private|credit card|secret|forecast|weather|website|browser|screen|draft|open|search|my|you|your)\b")
    question=re.compile(r"\b(?:why|explain|how (?:does|do|are|is|did|can)|what (?:happens|makes|causes|is|are|if)|where (?:does|do)|tell me (?:about|a story)|story about|imagine|teach me|animate|show me how)\b")
    routes={"jump":[(43,27),(69,63)],"fly":[(51,22),(78,39)],"swim":[(46,57),(63,69),(80,51)],
            "run":[(45,64),(77,64)],"grow":[(33,39)],"sleep":[(30,73)]}
    extra={"moon":"🌙","earth":"🌍","rain":"🌧️","cloud":"☁️","clouds":"☁️","honey":"🍯","ocean":"🌊","water":"💧"}
    def __init__(self):
        self.reset()

    def reset(self):
        self.view=None
        self.topic=None
        self.enabled=False
        self.tail=""
        self.lead=None
        self.until=0

    def show(self,actors):
        if not self.view or self.view["actors"]!=actors:
            self.view=dict(id=str(time.monotonic_ns()),actors=actors,paused=False,automatic=True,topic=self.topic)
        self.until=time.monotonic()+9

    def current(self):
        return self.view if self.view and (self.view["paused"] or time.monotonic()<self.until) else None

    def subject(self,word):
        return self.extra.get(word) or (companion.words.get(word) if word in companion.subjects else None)

    def begin(self,text):
        t=normal(text)
        t=re.sub(r"^(?:can|could|would) you (?:please )?","",t)
        if not self.question.search(t) or self.exclude.search(t):
            self.reset()
            return
        words=t.split()
        topic=self.topic_for(t)
        lead=next((self.subject(w) for w in words if self.subject(w)),None)
        if self.enabled and self.current() and (topic,lead)==(self.topic,self.lead):return
        self.reset()
        self.enabled=True
        self.topic,self.lead=topic,lead
        if topic:self.show(illustrations[topic][0][1])
        elif lead:self.show([actor_at(lead,31,58)])

    @staticmethod
    def topic_for(t):
        terms=set(t.split())
        topic=None
        if terms & {"rain","rains","rainfall","evaporation","precipitation"} or "water cycle" in t:topic="water"
        elif terms & {"bee","bees"} and terms & {"honey","nectar"}:topic="honey"
        elif "moon" in terms and terms & {"gravity","orbit","orbits","around","fall","earth"}:topic="orbit"
        elif {"sky","blue"}<=terms:topic="sky"
        return topic

    def spoken(self,delta):
        if not self.enabled or self.view and self.view["paused"]:return
        self.until=time.monotonic()+9
        # Retain an unfinished token across transcript chunks.
        parts=re.split(r"\W+",self.tail+delta.casefold())
        self.tail=parts.pop()[-40:]
        for w in parts:
            if self.topic:
                for cues,actors in illustrations[self.topic]:
                    if w in cues.split():
                        self.show(actors)
                        break
                continue
            action=companion.actions.get(w)
            if self.lead and action in self.routes:
                actor=actor_at(self.lead,31,58,*self.routes[action])
                self.show([actor]+self.view["actors"][1:])
            elif (icon:=self.subject(w)) and icon!=self.lead:
                if self.lead:self.show([self.view["actors"][0],actor_at(icon,78,36)])
                else:
                    self.lead=icon
                    self.show([actor_at(icon,31,58)])

class LiveCard:
    """A read-only view of words already heard. Never replaces an explicit screen."""
    private=re.compile(r'@|://|\b(?:private|password|passcode|secret|pin|token|email|credit card|verification code|api key|sk-|phone number|my address)\b|(?:\d[ -]*){7}',re.I)
    def __init__(self):
        self.served=set()
        self.generated=None
        self.reset()

    def reset(self):
        self.title=self.words=''
        self.view=None
        self.until=0

    def begin(self,text):
        t=normal(text)
        self.reset()
        if self.private.search(text) or re.search(r'\b(?:just (?:say|tell|answer|talk)|voice only|audio only|no (?:screen|visuals?|animation)|do not show|don t show|without visuals|stop|close|hide|clear|cancel|dictate|type|write|send|sign in|log in)\b',t):return
        if re.search(r'\b(?:compare|versus|vs|difference|better|pros and cons)\b',t):self.title='Comparison'
        elif re.search(r'\b(?:news|headlines|briefing|summary|summari[sz]e|recap)\b',t):self.title='Highlights'
        elif re.search(r'\b(?:how to|how do i|recipe|steps|instructions|walk me through)\b',t):self.title='Steps'
        elif re.search(r'\b(?:ideas|suggest|recommend|choices|options|list|tips|ways|give me|top|best|plan)\b',t):self.title='Ideas'
        elif re.search(r'\b(?:explain|why|when|who|where|which|what|how|tell me about|show me|teach me|describe|calculate|convert|weather|forecast)\b',t) and not re.search(r'\b(?:your name|are you|can you do|you doing|hear me)\b',t):self.title='Answer'

    def spoken(self,delta):
        if not self.title:return
        self.words=(self.words+delta)[-1800:]
        if self.private.search(self.words):
            self.reset()
            return
        chunks=re.split(r'(?<=[.!?;])\s+|\n+|\s+(?=(?:first|second|third|finally|next)[,:])',self.words.strip(),flags=re.I)
        rows=[]
        for chunk in chunks:
            if not chunk or re.match(r"^(?:sure|okay|of course|let me|i.ll (?:check|look|find|pull)|one moment|hang on)\b",chunk,re.I) and len(chunk)<60:continue
            while len(chunk)>92:
                i=chunk.rfind(' ',0,93)
                if i<30:i=92
                rows.append([chunk[:i]])
                chunk=chunk[i:].lstrip()
            if chunk:rows.append([chunk])
        if not rows:return
        self.until=time.monotonic()+18
        self.view=dict(kind='list' if self.title!='Answer' else 'text',title='' if self.title=='Answer' else self.title,
                       rows=rows[-4:],id=str(time.monotonic_ns()),highlight=min(3,len(rows)-1))

    def current(self):
        return self.view if time.monotonic()<self.until else None
