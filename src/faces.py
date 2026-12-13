"""Camera-local recognition hints. Never use as authentication or authorization."""
from collections import deque
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
import time

import numpy as np

MODELS=Path("/opt/voice/models")
STORE=Path.home()/".jarvis-faces"/"profiles.json"
NAME=r"[^\W\d_]+(?:[ '’-][^\W\d_]+){0,2}"
FRESH=3.5
AWAY=30
_lock=threading.RLock()
_inference=threading.Lock()
_samples=deque(maxlen=3)
_seen={}
_group=deque(maxlen=3)

# Separate an uninterrupted introduction (token) from a recent visit. A brief
# occlusion invalidates the token but cannot make someone a new arrival again.
VISIT_AWAY=600
_skip_intro_until=0
_last_familiar=float("-inf")
_visits=deque(maxlen=16)
_visit=None


def _expire_visits(now):
    while _visits and now-_visits[0]["last"]>=VISIT_AWAY:
        _visits.popleft()


def _recent_visit(vector,now):
    _expire_visits(now)
    match=max(range(len(_visits)),key=lambda i:float(_visits[i]["anchor"]@vector),default=None)
    if match is not None and _visits[match]["anchor"]@vector>=.44:
        record=_visits[match]
        del _visits[match]
        record["last"]=now
        _visits.append(record)
        return record,False
    record=dict(anchor=vector.copy(),last=now,asked=False)
    _visits.append(record)
    return record,True


def opening_token():
    """Return an eligible single visitor at the start of a conversation only."""
    with _lock:
        if _current()=="?" and _visit and not _visit["asked"]:
            return _token


def mark_asked(token):
    with _lock:
        if not token or token!=opening_token():return False
        _visit["asked"]=True
        return True


# A change in identity confidence is never evidence that a person joined.
# Keep the current group and earlier descriptors only in memory for this call.
JOIN_MAX=.18
class JoinWatch:
    def __init__(self,now,recent=()):
        self.started=self.last=now
        self.recent=list(recent)
        self.base=None
        self.steady=[]
        self.candidate=None
        self.sent=False

    def clear_pending(self):
        self.candidate=None
        self.steady.clear()

    @staticmethod
    def remaining(base,current):
        unused=list(current)
        for anchor in base:
            hits=[i for i,v in enumerate(unused) if float(anchor@v)>=.48]
            if len(hits)!=1:return None
            unused.pop(hits[0])
        return unused

    def observe(self,state,v,now):
        if self.sent:return
        if now-self.last>FRESH:
            self.base=None
            self.clear_pending()
        self.last=now
        if state not in ("absent","single","multiple"):
            self.clear_pending()
            return
        group=[] if state=="absent" else [v] if state=="single" else list(v)
        if any(x is None for x in group):
            self.clear_pending()
            return
        # Establish a baseline after startup or a camera outage. A brief loss
        # of detection cannot lower the head count and create a false re-entry.
        if self.base is None or len(group)<len(self.base) or now-self.started<6:
            self.candidate=None
            if self.steady and (len(self.steady[0][1])!=len(group) or self.remaining(self.steady[0][1],group) is None):
                self.steady.clear()
            if not self.steady or now-self.steady[-1][0]>=.5:self.steady.append((now,group))
            if len(self.steady)>=3 and (self.base is None or now-self.started<6 or now-self.steady[0][0]>=20):
                self.base=group
                self.recent=(self.recent+group)[-40:]
                self.steady.clear()
            return
        self.steady.clear()
        if len(group)!=len(self.base)+1:
            self.candidate=None
            return
        extra=self.remaining(self.base,group)
        if extra is None or len(extra)!=1:
            self.candidate=None
            return
        person=extra[0]
        if max((float(person@x) for x in [*_profiles.values(),*self.recent,*self.base]),default=-1)>=JOIN_MAX:
            # A new slot that was ever a plausible match is not a stranger
            # just because the next few frames look worse.
            self.base=group
            self.recent=(self.recent+[person])[-40:]
            self.candidate=None
            return
        if self.candidate is None or float(self.candidate["anchor"]@person)<.60:
            self.candidate=dict(anchor=person,first=now,last=now,count=1)
        elif now-self.candidate["last"]>=.5:
            self.candidate["last"]=now
            self.candidate["count"]+=1

    def take(self,now):
        c=self.candidate
        if self.sent or not c or now-c["last"]>1.8 or c["count"]<5 or c["last"]-c["first"]<4:return
        if now-c["first"]>30:
            self.sent=True
            return
        self.sent=True
        return c["anchor"]


_join_watch=None


def start_call():
    global _join_watch
    with _lock:
        now=time.monotonic()
        _expire_visits(now)
        _join_watch=JoinWatch(now,[r["anchor"] for r in _visits]) if enabled() else None


def end_call():
    global _join_watch
    with _lock:_join_watch=None


def take_join():
    with _lock:
        now=time.monotonic()
        if not enabled() or not _join_watch or now<_skip_intro_until:return
        person=_join_watch.take(now)
        if person is None:return
        if _status=="multiple":
            record,_=_recent_visit(person,now)
            if record["asked"]:return
            record["asked"]=True
            return "group",None
        if _status=="unknown" and _anchor is not None and _anchor@person>=.60:
            token=opening_token()
            if token:return "solo",token


def enabled():
    return _enabled and not _storage_error
_last=-100.
_person=_arrival=_token=_anchor=None
_status="unavailable"
_profiles={}
_enabled=_wake=True
_storage_error=False
_epoch=0


def _unit(value):
    vector=np.asarray(value,dtype=np.float32).reshape(-1)
    norm=np.linalg.norm(vector)
    if vector.size!=128 or not np.isfinite(norm) or norm<1e-6:
        raise ValueError("Invalid descriptor")
    return vector/norm


def _load():
    global _profiles,_enabled,_wake,_storage_error
    if not STORE.exists():return
    try:
        if STORE.is_symlink() or STORE.parent.is_symlink() or STORE.stat().st_mode&0o077:
            raise ValueError("Unsafe storage")
        data=json.loads(STORE.read_text())
        profiles={}
        for name,vector in data["profiles"].items():
            if len(name)>36 or not re.fullmatch(NAME,name):raise ValueError("Invalid name")
            profiles[name]=_unit(vector)
        _profiles=profiles
        _enabled=data["enabled"] is True
        _wake=data["wake"] is True
    except (OSError,TypeError,ValueError,KeyError,AttributeError):
        _enabled=_wake=False
        _storage_error=True


_load()


def _persist(profiles,enabled,wake):
    global _profiles,_enabled,_wake,_epoch
    STORE.parent.mkdir(mode=0o700,exist_ok=True)
    if STORE.parent.is_symlink():raise OSError("Unsafe storage")
    STORE.parent.chmod(0o700)
    data=dict(enabled=enabled,wake=wake,profiles={k:v.tolist() for k,v in profiles.items()})
    with tempfile.NamedTemporaryFile("w",dir=STORE.parent,delete=False) as f:
        try:
            json.dump(data,f,allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
            os.replace(f.name,STORE)
        finally:
            Path(f.name).unlink(missing_ok=True)
    _profiles,_enabled,_wake=profiles,enabled,wake
    _epoch+=1


@lru_cache(1)
def _models():
    import cv2
    cv2.setNumThreads(1)
    detector=cv2.FaceDetectorYN.create(str(MODELS/"yunet.onnx"),"",(320,320),.8,.3,500)
    recognizer=cv2.FaceRecognizerSF.create(str(MODELS/"sface.onnx"),"")
    return detector,recognizer


def _extract(frame,check_expression=False):
    import cv2
    image=cv2.imdecode(np.frombuffer(frame,dtype=np.uint8),cv2.IMREAD_COLOR)
    if image is None:return "unavailable",None
    height,width=image.shape[:2]
    if max(width,height)>800:
        ratio=800/max(width,height)
        image=cv2.resize(image,None,fx=ratio,fy=ratio,interpolation=cv2.INTER_AREA)
    detector,recognizer=_models()
    detector.setInputSize(image.shape[1::-1])
    _,faces=detector.detect(image)
    if faces is None or not len(faces):return "absent",None
    def descriptor(face):
        x,y,w,h=face[:4]
        if (face[-1]<.90 or min(w,h)<64 or x<0 or y<0
                or x+w>image.shape[1] or y+h>image.shape[0]):
            return None
        crop=recognizer.alignCrop(image,face)
        vector=_unit(recognizer.feature(crop))
        if check_expression and len(faces)==1 and vector is not None and _fer is not None and _fer_enabled:
            now=time.monotonic()
            if now-expression.last>=2:
                try:expression.observe(vector,expression_score(crop),now)
                except Exception:expression.clear()
        return vector
    if len(faces)>1:
        # Bound CPU on the laptop and retain an empty slot for uncertain faces.
        rows=sorted(faces,key=lambda row:row[0]+row[2]*.5)
        return "multiple",[descriptor(row) if i<5 else None for i,row in enumerate(rows)]
    vector=descriptor(faces[0])
    return ("single",vector) if vector is not None else ("uncertain",None)


def _group_names():
    if not _group:return []
    current=_group[-1][1]
    if len(_group)<3:return [None]*len(current)
    return [name if name and all(row[i]==name for _,row in _group) else None
            for i,name in enumerate(current)]


def _observe_group(now,vectors):
    global _status,_person,_arrival,_token,_anchor,_visit
    _visit=None
    _status="multiple"
    _samples.clear()
    _person=_token=_anchor=None
    matches=[_match(v) if v is not None else None for v in vectors]
    names=[n if n and n!="?" and matches.count(n)==1 else None for n in matches]
    if _group and len(_group[-1][1])!=len(names):_group.clear()
    if not _group or now-_group[-1][0]>=.35:_group.append((now,names))
    stable=_group_names()
    if _arrival not in stable:_arrival=None
    for name in stable:
        if not name:continue
        if _wake and not _arrival and now-_seen.get(name,float("-inf"))>=AWAY:
            _arrival=name
        _seen[name]=now


def _match(vector):
    scores=sorted(((float(vector@v),name) for name,v in _profiles.items()),reverse=True)
    if not scores or scores[0][0]<.32:return "?"
    score,name=scores[0]
    if score<.48 or len(scores)>1 and score-scores[1][0]<.10:return None
    return name


def _reset(status):
    global _status,_person,_arrival,_token,_anchor,_visit
    _visit=None
    _status=status
    _group.clear()
    _samples.clear()
    _person=_arrival=_token=_anchor=None


def observe(frame,check_expression=False):
    """Run from one camera worker. Inference never holds the context lock."""
    global _last,_status,_person,_arrival,_token,_anchor,_visit,_last_familiar
    with _inference:
        with _lock:
            if not _enabled:return
            epoch=_epoch
        try:
            state,vector=_extract(frame,check_expression) if frame else ("unavailable",None)
        except Exception:
            state,vector="unavailable",None
        with _lock:
            if state!="single" or not check_expression or not _enabled or epoch!=_epoch:expression.clear()
            if not _enabled or epoch!=_epoch:return
            now=time.monotonic()
            _expire_visits(now)
            if _join_watch:_join_watch.observe(state,vector,now)
            # Lost cameras and uncertain or crowded frames do not prove absence.
            if now-_last>FRESH or state in ("unavailable","uncertain"):
                _reset(state)
                for key in _seen:_seen[key]=now
            _last=now
            if state=="multiple":
                _observe_group(now,vector or [])
                return
            _group.clear()
            if vector is None:
                _reset(state)
                return
            found=_match(vector)
            if found is None:
                expression.clear()
                _reset("uncertain")
                for key in _seen:_seen[key]=now
                return
            if (_samples and (_samples[-1][1]!=found or any(v@vector<.55 for _,_,v in _samples))
                    or _anchor is not None and _anchor@vector<.55):
                _reset("uncertain")
            # Pin eligibility at first sight, before the stability wait.
            if found!="?" and found in _seen and now-_seen[found]<AWAY:
                _seen[found]=now
            if not _samples or now-_samples[-1][0]>=.35:
                _samples.append((now,found,vector))
            if len(_samples)<3:
                _status="uncertain"
                return
            _person=found
            _status="unknown" if found=="?" else "recognized"
            if found=="?":
                if _token is None:
                    _token=secrets.token_hex(16)
                    _anchor=_unit(np.mean([sample for _,_,sample in _samples],axis=0))
                    # Do not turn a known face losing its label into an idle
                    # wake or an opening question. Never reuse the old name.
                    if now-_last_familiar<20:
                        _visit=dict(last=now,asked=True)
                        return
                    _visit,new=_recent_visit(_anchor,now)
                    if now<_skip_intro_until:_visit["asked"]=True
                    elif new and _wake:_arrival="?"
                else:_visit["last"]=now
                return
            _last_familiar=now
            if _wake and now-_seen.get(found,float("-inf"))>=AWAY:
                _arrival=found
            _seen[found]=now


def _current():
    now=time.monotonic()
    _expire_visits(now)
    if not _enabled or now-_last>FRESH:
        _reset("unavailable")
    return _person


def arrival(defer_unknown=False):
    """Consume each stable presence once, using ? for an unenrolled visitor."""
    global _arrival
    with _lock:
        person=_current()
        if defer_unknown and _arrival=="?" and person=="?":return None
        result=_arrival if _wake and (_arrival==person or _arrival in _group_names()) else None
        _arrival=None
        return result


def context():
    with _lock:
        person=_current()
        if not _enabled or _status=="unavailable":return ""
        data={"presence":_status}
        if _status=="multiple":
            data["camera_left_to_right"]=_group_names()
        if person and person!="?":data["name"]=person
        return json.dumps(data,ensure_ascii=False)


def unknown_token():
    """Opaque binding for an introduction. Never put this in chat or logs."""
    with _lock:
        return _token if _current()=="?" else None


def introduce(name,token):
    """Accept a personal introduction only for the uninterrupted visitor."""
    with _lock:
        if not token or token!=unknown_token():
            return "Blocked: the same person is no longer clearly in view."
        if not isinstance(name,str) or not re.fullmatch(NAME,name) or len(name)>36:
            return "Blocked: give one short name."
        return handle("Remember my face as "+name)


def command(text):
    text=" ".join(text.split()).strip(" .!?,")
    text=re.sub(r"^(?:(?:jarvis|jack|jill|please|can you|could you)[, ]+)+","",text,flags=re.I)
    text=re.sub(r"[, ]+please$","",text,flags=re.I)
    for action,pattern in (
        ("save",r"(?:remember|save|enrol[l]?|register|learn) my face as ("+NAME+")"),
        ("forget",r"forget ("+NAME+r")['’]s face"),
        ("forget",r"(?:delete|forget|remove) (?:the )?face profile (?:for )?("+NAME+")"),
        ("forget",r"(?:delete|forget|remove) my face(?: profile)?"),
        ("status",r"(?:(?:identify|recognise|recognize|name|pick out) (?:all )?(?:the |these |those )?(?:people|faces|everyone|us)(?: (?:you (?:can )?see|in (?:front of you|the (?:room|frame))|here))?|who (?:are|is) (?:all )?(?:these|those|the) (?:people|faces)(?: (?:here|in the room))?|who else (?:is here|can you see))"),
        ("status",r"(?:see my face|can you see my face|is my face visible|face recognition status|do you recogni[sz]e (?:me|us|anyone)|who am i|who (?:do|can) you (?:see|recogni[sz]e)(?: (?:here|now|in the room|in front of you|right now))?|who (?:is|s) (?:here|with me|in (?:the )?(?:room|picture|frame))|who['’]s (?:here|with me|in (?:the )?(?:room|picture|frame))|who are (?:we|they))"),
        ("toggle",r"(enable|disable|turn on|turn off) (face wake|wake on (?:face|recognition)|fac(?:e|ial) recognition)")):
        match=re.fullmatch(pattern,text,re.I)
        if match:return (action,*match.groups())


def handle(text):
    global _arrival,_enabled,_wake,scene,_skip_intro_until
    cmd=command(text)
    if not cmd:return "Blocked: unknown face command."
    action,*args=cmd
    with _lock:
        if _storage_error:return "Blocked: local face storage is unavailable. Recognition is off."
        person=_current()
        profiles=_profiles.copy()
        try:
            if action=="toggle":
                on=args[0].lower() in ("enable","turn on")
                wake="wake" in args[1].lower()
                if wake:return "Camera wake is off. Camera observations cannot start a voice call."
                _persist(profiles,on,False)
                _arrival=None
                if not _enabled:
                    end_call()
                    _visits.clear()
                    _reset("unavailable")
                    scene=SceneWatch()
                return "Face recognition"+(" enabled." if on else " disabled.")
            if action=="forget":
                who=args[0] if args else person
                name=next((n for n in profiles if who and n.casefold()==who.casefold()),None)
                if not name:return "No matching profile. Say forget followed by the name and face."
                _persist({k:v for k,v in profiles.items() if k!=name},_enabled,_wake)
                _seen.pop(name,None)
                if person==name:
                    # Avoid immediately asking someone who just requested removal.
                    _skip_intro_until=time.monotonic()+AWAY
                _reset("uncertain")
                return "Forgot the local face profile for "+name+"."
            if not _enabled:return "Face recognition is off."
            if action=="status":
                if _status=="multiple":
                    return "From camera left to right, possible local matches: "+", ".join(name or "unidentified" for name in _group_names())+". Do not infer who is speaking."
                if _status=="unknown":return "One face is clearly visible. No name matched. Never ask for a name based on this status alone."
                if _status=="absent":return "No faces currently detected."
                if _status=="unavailable":return "No recent local camera match available."
                identity=("Possible local match: "+person+".") if person and person!="?" else "No confident local match."
                return identity+" Face recognition is on. Camera wake is off."
            name=args[0]
            if len(name)>36 or any(w.casefold() in {"and","then","or","please"} for w in name.split()):
                return "Blocked: give one short name."
            if name.islower():name=name.title()
            if not person:
                if _status=="multiple":return "Blocked: more than one person is visible. Try again alone."
                if _status=="unavailable":return "Blocked: camera or local face models unavailable."
                return "Blocked: look at the camera alone for three seconds, then try again."
            if person!="?" or any(n.casefold()==name.casefold() for n in profiles):
                return "Blocked: a matching face or name is already enrolled."
            profiles[name]=_unit(np.mean([v for _,_,v in _samples],axis=0))
            _persist(profiles,True,_wake)
            if _visit:_visit["asked"]=True
            _seen[name]=time.monotonic()
            _reset("uncertain")
            return "Saved "+name+"'s local face profile without a photo."
        except OSError:
            if action=="toggle" and args[0].lower() in ("disable","turn off"):
                _enabled=_wake=False
                _reset("unavailable")
                return "Recognition stopped for now. I could not save that setting."
            return "Blocked: could not update local face storage."

# Setup only. Crops leave the detector for local preview, vectors stay here.
_candidates={}
def setup_preview(frame):
    import cv2,base64
    image=cv2.imdecode(np.frombuffer(frame,dtype=np.uint8),cv2.IMREAD_COLOR)
    if image is None:return []
    h,w=image.shape[:2]
    result=[]
    with _inference,_lock:
        _candidates.clear()
        if not _enabled:return []
        detector,recognizer=_models()
        detector.setInputSize((w,h))
        _,rows=detector.detect(image)
        if rows is None:return []
        for face in sorted(rows,key=lambda r:r[0]):
            x,y,a,b=map(int,face[:4])
            if face[-1]<.90 or min(a,b)<64 or x<0 or y<0 or x+a>w or y+b>h:continue
            vec=_unit(recognizer.feature(recognizer.alignCrop(image,face)))
            pad=min(a,b)//5
            crop=image[max(0,y-pad):y+b+pad,max(0,x-pad):x+a+pad]
            ok,buf=cv2.imencode('.jpg',cv2.resize(crop,(120,round(120*crop.shape[0]/crop.shape[1]))))
            if not ok:continue
            token=secrets.token_hex(12)
            _candidates[token]=(time.monotonic(),vec)
            result.append(dict(token=token,image=base64.b64encode(buf).decode('ascii')))
            if len(result)==10:break
    return result

def setup_confirm(labels):
    with _lock:
        if not isinstance(labels,dict):raise ValueError()
        updated=dict(_profiles)
        for token,label in labels.items():
            name=label.strip()
            if not name:continue
            then,vec=_candidates[token]
            if not _enabled or time.monotonic()-then>300 or len(name)>36 or not re.fullmatch(NAME,name):raise ValueError()
            if any(n.casefold()==name.casefold() for n in updated) or any(vec@v>=.48 for v in updated.values()):raise ValueError()
            updated[name]=vec
        if len(updated)>len(_profiles):_persist(updated,_enabled,_wake)
        _candidates.clear()


# Local scene labels only. No camera data is sent to the model host.
_NANO_URL="https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/object_detection_nanodet/object_detection_nanodet_2022nov.onnx"
_NANO_SHA="4b82da9944b88577175ee23a459dce2e26e6e4be573def65b1055dc2d9720186"
_LABELS=("person|bicycle|car|motorcycle|airplane|bus|train|truck|boat|traffic light|fire hydrant|stop sign|parking meter|bench|bird|cat|dog|horse|sheep|cow|elephant|bear|zebra|giraffe|backpack|umbrella|handbag|tie|suitcase|frisbee|skis|snowboard|sports ball|kite|baseball bat|baseball glove|skateboard|surfboard|tennis racket|bottle|wine glass|cup|fork|knife|spoon|bowl|banana|apple|sandwich|orange|broccoli|carrot|hot dog|pizza|donut|cake|chair|couch|potted plant|bed|dining table|toilet|TV|laptop|mouse|remote|keyboard|phone|microwave|oven|toaster|sink|refrigerator|book|clock|vase|scissors|teddy bear|hair dryer|toothbrush").split("|")
_net=None
_object_off=STORE.with_name("objects-off")
_objects=not _object_off.exists()
_model_state="waiting"


def load_objects():
    global _net,_model_state
    import hashlib,subprocess,cv2
    if _net is not None:return
    path=STORE.with_name("nanodet.onnx")
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    if not path.is_file() or path.stat().st_size!=3800954 or hashlib.sha256(path.read_bytes()).hexdigest()!=_NANO_SHA:
        _model_state="downloading"
        raw=subprocess.run(["curl","-q","-fsSL","--proto","=https","--proto-redir","=https",
            "--max-filesize","3800954","--max-time","40",_NANO_URL],check=True,timeout=44,capture_output=True).stdout
        if hashlib.sha256(raw).hexdigest()!=_NANO_SHA:raise ValueError("Object model checksum failed")
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:tmp.write(raw)
        os.replace(tmp.name,path)
    cv2.setNumThreads(1)
    _net=cv2.dnn.readNet(str(path))
    _model_state="ready"


def detect_objects(frame):
    import cv2
    image=cv2.imdecode(np.frombuffer(frame,dtype=np.uint8),cv2.IMREAD_COLOR)
    if image is None:raise ValueError("Invalid frame")
    h,w=image.shape[:2]
    scale=416/max(h,w)
    h,w=max(1,round(h*scale)),max(1,round(w*scale))
    y,x=(416-h)//2,(416-w)//2
    tile=np.full((416,416,3),114,np.float32)
    tile[y:y+h,x:x+w]=cv2.resize(image,(w,h),interpolation=cv2.INTER_AREA)[:,:,::-1]
    tile-=(103.53,116.28,123.675)
    tile/=(57.375,57.12,58.395)
    _net.setInput(cv2.dnn.blobFromImage(tile))
    outputs=_net.forward(_net.getUnconnectedOutLayersNames())
    # We need presence, not bounding boxes or instance counts.
    best=np.maximum.reduce([v.reshape(-1,80).max(axis=0) for v in outputs if v.shape[-1]==80])
    return tuple(_LABELS[i] for i in best.argsort()[::-1][:5] if best[i]>=.51)


class SceneWatch:
    def __init__(self):
        self.frames=deque(maxlen=3)
        self.objects=set()
        self.last=-100
        self.due=0
        self.changes={}
        self.sent={}
        self.next_hint=0
        self.face=""
        self.candidate=""
        self.count=0
        self.face_at=-100

    def observe_people(self,raw,now):
        data=json.loads(raw or '{}')
        state=data.get("presence")
        if not state or state=="uncertain":
            self.count=0
            return
        if state=="multiple":
            # Reordering the same group is not a new arrival.
            names=data["camera_left_to_right"]
            raw=json.dumps(dict(presence="multiple",count=len(names),possible_names=sorted(x for x in names if x)))
        self.count=self.count+1 if raw==self.candidate and now-self.face_at<=4 else 1
        self.candidate=raw
        self.face_at=now
        if self.count>=(5 if state=="absent" else 2) and self.face!=raw:
            previous=self.face
            self.face=raw
            if previous or state!="absent":self.changes["people"]=now

    def observe_objects(self,labels,now,idle):
        if now-self.last>18:self.frames.clear();self.objects.clear()
        self.last=now
        self.frames.append(set(labels))
        before=self.objects.copy()
        for name in set.union(*self.frames)|before:
            count=sum(name in f for f in self.frames)
            if count>=2:self.objects.add(name)
            elif count==0:self.objects.discard(name)
        for name in self.objects-before:self.changes[name]=now
        self.due=now+(2 if set(labels)!=self.objects else 6 if idle else 4)

    def current(self,now):
        return sorted(self.objects) if now-self.last<16 and _objects and enabled() else []

    def take(self,now):
        if now<self.next_hint or not enabled():return
        current=self.current(now)
        fresh=[k for k,t in self.changes.items() if now-t<25 and
               (k=="people" and now-self.face_at<5 or k in current) and
               now-self.sent.get(k,-1000)>=(12 if k=="people" else 120)]
        self.changes.clear()
        if not fresh:return
        self.next_hint=now+60
        self.sent.update({k:now for k in fresh})
        return json.dumps(dict(people=json.loads(self.face) if "people" in fresh else None,
            possible_new_objects=sorted(k for k in fresh if k!="people" and not (k=="person" and "people" in fresh))))


scene=SceneWatch()

def objects_enabled():
    return enabled() and _objects


def object_status():
    if not objects_enabled():return "Local object detection is off."
    found=scene.current(time.monotonic())
    if found:return "Possible objects in the recent camera view: "+", ".join(found)+". These are estimates."
    return "No stable recent object labels. Local object detector: "+_model_state+"."


def object_control(command):
    global _objects,scene
    if command=="status":return object_status()
    if command=="on" and not enabled():return "Enable face recognition first to resume local camera observations."
    _object_off.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    if command=="on":_object_off.unlink(missing_ok=True)
    else:_object_off.touch(mode=0o600)
    _objects=command=="on"
    scene=SceneWatch()
    return "Object detection is "+command+"."


# OpenCV Zoo MobileFaceNet. An expression is a weak conversational cue, not a diagnosis.
_FER_URL="https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/facial_expression_recognition/facial_expression_recognition_mobilefacenet_2022july.onnx"
_FER_SHA="4f61307602fc089ce20488a31d4e4614e3c9753a7d6c41578c854858b183e1a9"
_fer=None
_fer_off=STORE.with_name("expression-off")
_fer_enabled=not _fer_off.exists()


def load_expression():
    global _fer
    import hashlib,subprocess,cv2
    path=STORE.with_name("expression.onnx")
    if path.is_file() and path.stat().st_size==4791892:
        raw=path.read_bytes()
    else:raw=b""
    if hashlib.sha256(raw).hexdigest()!=_FER_SHA:
        raw=subprocess.run(["curl","-q","-fsSL","--proto","=https","--proto-redir","=https",
            "--max-filesize","4791892","--max-time","40",_FER_URL],check=True,timeout=44,capture_output=True).stdout
        if hashlib.sha256(raw).hexdigest()!=_FER_SHA:raise ValueError("Expression model checksum failed")
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:tmp.write(raw)
        os.replace(tmp.name,path)
    _fer=cv2.dnn.readNet(str(path))


def expression_score(crop):
    import cv2
    _fer.setInput(cv2.dnn.blobFromImage(crop,1/127.5,(112,112),(127.5,)*3,swapRB=True))
    logits=_fer.forward().reshape(7)
    p=np.exp(logits-logits.max())
    p/=p.sum()
    if not np.isfinite(p).all() or p.max()<.80:return None
    return ("tense","uncomfortable","uneasy","smiling",None,"downcast","surprised")[p.argmax()]


class Expression:
    def __init__(self):
        self.clear()
        self.next_hint=0
        self.previous=None

    def clear(self):
        self.last=-100
        self.samples=deque(maxlen=3)
        self.anchor=None

    def observe(self,vector,value,now):
        if now-self.last>6 or self.anchor is None or self.anchor@vector<.55:
            self.clear()
            self.anchor=vector
        if now-self.last<2:return
        self.last=now
        self.samples.append(value)

    def take(self,now):
        if not _fer_enabled or not enabled() or now<self.next_hint or now-self.last>5:return
        if len(self.samples)!=3 or len(set(self.samples))!=1:return
        cue=self.samples[0]
        if not cue or cue==self.previous:return
        self.next_hint=now+120
        self.previous=cue
        return cue


expression=Expression()


def expression_control(op):
    global _fer_enabled
    if op=="status":
        if not enabled() or not _fer_enabled:return "Expression cues are off."
        return "Expression cues are on." if _fer is not None else "Expression cues are waiting for the local model."
    _fer_off.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    if op=="on":_fer_off.unlink(missing_ok=True)
    else:_fer_off.touch(mode=0o600)
    _fer_enabled=op=="on"
    expression.clear()
    return "Expression cues "+op+"."
