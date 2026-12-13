"""Offline illustrations and scene backgrounds. Only packaged assets are accessible."""
import functools,brands
from collections import deque
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import zlib
import time
import threading
import random

ROOT=Path(__file__).resolve().parent
tool={"name":"visual_library","description":"Use favicon for the selected floating website (query is a panel number or empty), logos for brand names or icons for objects. Search offline emoji, icons and still or animated backgrounds. For fresh artwork use the first search hit, which cycles through equivalents. Use a chosen emoji or @number token verbatim in any visual tool. Use set_background with an exact backdrop id. Background lasts until cleared or hangup. Use morph to reshape the actual orb, optionally with a background.",
      "inputSchema":{"type":"object","properties":{
          "action":{"type":"string","enum":["icons","logos","favicon","backgrounds","set_background","clear_background","orb","morph","emoji_mode"]},
          "background":{"type":"string","description":"Optional packaged background ID for morph, e.g. perseid-lake."},
          "query":{"type":"string","description":"For emoji_mode use both, auto (words), directed (chosen), off or options. For morph use hearts (split, arc and reunite), heart, question or star. For orb use auto, fly, near, far, still or center. Otherwise object, family or exact backdrop ID. Empty lists available backdrops."}
      },"required":["action","query"],"additionalProperties":False}}
background=""
motion="auto"

# Expose artwork across families rather than filling the shortlist with
# the same drawing in a dozen pixel sizes. No queries or usage go to disk.
_recent=deque(maxlen=32)
_decks={}
_lock=threading.RLock()
_ticks="tick check checkmark check-mark check-mark-button check-box-with-check check-circle circle-check check-box done"
_groups=[
    _ticks,
    "dog dog-face puppy", "cat cat-face kitten", "rabbit rabbit-face bunny",
    "horse horse-face", "pig pig-face", "monkey monkey-face", "cow cow-face",
    "mouse mouse-face", "tiger tiger-face", "bee honeybee", "dinosaur t-rex sauropod",
    "tree deciduous-tree evergreen-tree trees", "flower blossom sunflower flowers",
    "apple red-apple green-apple", "car automobile auto", "plane airplane aeroplane",
    "bicycle bike", "boat sailboat", "train locomotive", "robot robot-face",
    "email e-mail envelope mail", "calendar date", "note memo notes",
    "tasks checklist clipboard todo to-do task-list", "contacts address-book contact-card",
    "book open-book books", "lightbulb light-bulb bulb idea", "chart bar-chart graph",
    "computer laptop desktop-computer", "music musical-notes musical-note",
    "rain cloud-with-rain rainy cloud-rain", "cloud cloudy clouds",
    "storm cloud-with-lightning-and-rain thunderstorm", "snow snowflake cloud-with-snow",
    "earth globe world", "happy smiling-face grinning-face smiling-face-with-smiling-eyes",
    "sad frowning-face disappointed-face", "sleep sleepy-face sleeping-face",
    "science test-tube microscope", "space rocket ringed-planet astronaut",
]
_related={term:group.split() for group in _groups for term in group.split()}

def _name(text):
    return "-".join(re.findall(r"[a-z0-9]+",text.lower()))

def _base(family,name):
    base=_name(name)
    if family in ("fluent","fluent-color"):
        base=re.sub(r"-(?:12|16|20|24|28|32|48)(?:-filled|-regular)?$","",base)
    if family=="material-symbols":
        base=re.sub(r"(-outline)?(-rounded|-sharp)?$","",base)
    return base

# Equivalence is deliberately narrower than keyword search.
_same={term:group.split()[0] for group in [_ticks,
    "rabbit rabbit-face bunny","horse horse-face","pig pig-face","monkey monkey-face",
    "cow cow-face","tiger tiger-face","bee honeybee",
    "car automobile", "airplane aeroplane", "bike bicycle", "robot robot-face",
    "e-mail email envelope mail", "light-bulb lightbulb", "cloud-with-rain cloud-rain rainy",
    "dog dog-face", "cat cat-face"] for term in group.split()}

@functools.lru_cache(1)
def warm_variants():
    """Search metadata only. FTS truncation must not hide equivalent drawings."""
    groups={}
    with closing(library()) as db:
        for n,family,name,e in db.execute("SELECT id,family,name,emoji FROM entries ORDER BY id"):
            if not name.isascii():continue
            base=_base(family,name)
            if base not in _same:continue
            pool=groups.setdefault(_same[base],{})
            key=family,base
            if key not in pool or "-48" in name:
                pool[key]=dict(icon=e or "@"+str(n),name=name,set=family)
    return {k:tuple(p.values()) for k,p in groups.items()}

def _draw(key,pool):
    # Random order without replacement, avoiding a duplicate at the cycle seam.
    remaining,last=_decks.get(key,([],None))
    if not remaining:
        remaining=list(pool)
        random.shuffle(remaining)
        if len(remaining)>1 and remaining[-1]==last:
            remaining[0],remaining[-1]=remaining[-1],remaining[0]
    choice=remaining.pop()
    if key not in _decks and len(_decks)>=1024:_decks.pop(next(iter(_decks)))
    _decks[key]=(remaining,choice)
    return choice

@functools.lru_cache(256)
def _options(term):
    """Rank exact objects first. Only search may use broader keyword hits."""
    names=_related.get(term,[term])
    def clause(name):
        return "("+" AND ".join('"'+w+'"*' for w in name.split("-"))+")"
    with closing(library()) as db:
        rows=db.execute("""SELECT id,entries.family,entries.name,emoji FROM names JOIN entries ON names.rowid=entries.id
            WHERE names MATCH ? ORDER BY lower(replace(entries.name,' ','-'))=? DESC,
            bm25(names,3,1,1), length(entries.name),id LIMIT 180""",
            (" OR ".join(map(clause,names)),term)).fetchall()
    families=("emoji","fluent-emoji-flat","fluent-color","lucide","tabler","mdi","material-symbols","fluent")
    unique={}
    for n,family,name,e in rows:
        base=_base(family,name)
        rank=0 if base==term else 1 if base in names else 2
        key=(family,base)
        if key not in unique or "-48" in name:
            unique[key]=(rank,families.index(family) if family in families else 99,
                         dict(icon=e or "@"+str(n),name=name,set=family))
    return sorted(unique.values(),key=lambda item:item[:2])

def _search(term):
    options=_options(term)
    subject=_same.get(term,term)
    equivalent=warm_variants().get(subject,()) if term in _same else ()
    # All aliases draw from one complete deck. A related keyword like
    # "astronaut" may be listed for "space", but never replaces a rocket.
    candidates=equivalent or [item for rank,_,item in options if rank==0]
    if not candidates:candidates=[item for rank,_,item in options if rank==1]
    if not candidates:candidates=[row[2] for row in options[:5]]
    by_token={item["icon"]:item for item in candidates}
    if not by_token:return []
    with _lock:
        choice=_draw(("query",subject),by_token)
        ranking=sorted(options,key=lambda row:(row[0]==2,row[2]["icon"] in _recent))
        rows={choice:by_token[choice]}
        for _,_,item in ranking:rows.setdefault(item["icon"],item)
        for token,item in by_token.items():rows.setdefault(token,item)
        return list(rows.values())[:16]

def vary(icon):
    """Selection is final. Never swap a chosen glyph during playback."""
    with _lock:_recent.append(icon)
    return icon

def vary_actors(actors):
    choices={}
    for actor in actors:
        token=actor["icon"]
        if token not in choices:
            choices[token]=token if token.startswith(("@","~")) else vary(token)
    return [dict(actor,icon=choices[actor["icon"]]) for actor in actors]

def library():
    return sqlite3.connect((ROOT/"assets/icons.sqlite").as_uri()+"?immutable=1",uri=True)

@functools.lru_cache(128)
def icon(key):
    if not re.fullmatch(r"@[0-9]{1,6}",key):return None
    if int(key[1:])>=800000:return brands.icon(int(key[1:]))
    db=library()
    try:
        row=db.execute("select svg from entries where id=?",(int(key[1:]),)).fetchone()
        if row and row[0]:return zlib.decompress(row[0])
    finally:
        db.close()

@functools.lru_cache(1)
def backdrops():
    index=ROOT/"backdrops/index.json"
    if not index.exists():return {}
    return {x["id"]:x for x in json.loads(index.read_text()) if re.fullmatch(r"[a-zA-Z0-9_-]+",x["id"])}

def backdrop(key):
    item=backdrops().get(key)
    if not item:return None
    file=ROOT/"backdrops"/Path(item["file"]).name
    mime={".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".gif":"image/gif"}.get(file.suffix.lower())
    if mime:return mime,file.read_bytes()

_animation=None
def morph():
    if _animation and time.monotonic()<_animation[0]:
        return _animation[1]


def stop_morph():
    global _animation
    _animation=None


def clear():
    stop_morph()
    global background,motion
    background=""
    motion="auto"

def handle(args):
    global background,motion,_animation
    op=args["action"]
    q=args.get("query","").strip().lower()[:100]
    terms=re.findall(r"[a-z0-9]+",q)[:6]
    if op=="morph":
        if q not in ("hearts","heart","question","star"):return "Blocked: unsupported orb shape."
        wall=args.get("background")
        if wall and wall not in backdrops():return "Blocked: search backgrounds first."
        if wall:background=wall
        duration=9 if q=="hearts" else 5
        motion="center"
        _animation=(time.monotonic()+duration,dict(shape=q,id=str(time.monotonic_ns()),duration=duration))
        return "Orb animation requested: "+q
    if op=="orb":
        if q not in ("auto","fly","near","far","still","center"):return "Blocked: unknown orb motion."
        motion=q
        return "Orb motion set to "+q
    if op=="logos" or (op=="icons" and ("logo" in terms or "".join(terms) in brands.names())):
        match=brands.find("".join(t for t in terms if t not in ("logo","logos","brand","icon")))
        if match or op=="logos":return json.dumps(match,ensure_ascii=False)
    if op=="icons":
        if not terms:return "Blocked: give an object or visual keyword."
        return json.dumps(_search("-".join(terms)),ensure_ascii=False)
    if op=="clear_background":
        clear()
        return "Background cleared."
    if op=="set_background":
        if q not in backdrops():return "Blocked: search backgrounds first."
        background=q
        return "Background selected: "+q
    if op!="backgrounds":return "Blocked: unknown action."
    return json.dumps([{"id":k,"title":v["title"],"format":v["file"].split(".")[-1]} for k,v in backdrops().items()
                       if all(w in json.dumps(v).lower() for w in terms)],ensure_ascii=False)

def verify_variants():
    """Run with python3 media.py --verify-variants against packaged artwork."""
    for subject,aliases in (("tick",("check","tick","check mark","checkmark","done")),
                            ("dog",("dog","dog face")),("cat",("cat","cat face"))):
        pool={row["icon"] for row in warm_variants()[subject]}
        assert len(pool)>=7, (subject,len(pool))
        last=None
        for cycle in range(2):
            seen=set()
            for i in range(len(pool)):
                query=aliases[i%len(aliases)]
                rows=json.loads(handle(dict(action="icons",query=query)))
                token=rows[0]["icon"]
                assert token in pool and token not in seen and token!=last,(subject,token)
                assert not token.startswith("@") or icon(token)
                assert vary(token)==token and vary_actors([{"icon":token}])[0]["icon"]==token
                seen.add(token)
                last=token
            assert seen==pool
        print(subject,len(pool),"distinct choices, two complete cycles and exact playback")

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--verify-variants"]:verify_variants()
