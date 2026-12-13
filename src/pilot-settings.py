"""Optional JSON transfer of layout, notifications and assistant name and voice."""
import json
from pathlib import Path
import re
import sys
import tempfile

import events
import layout_memory as layouts


def _voice_path():
    return Path.home()/".jarvis-history/speaking-voice"


def _voices():
    # Read the literal allowlist without initialising the audio agent.
    source=Path(__file__).with_name("agent.py").read_text()
    names=re.search(r'^VOICES\s*=\s*tuple\("([a-z ]+)"\.split\(\)\)',source,re.M)
    return names[1].split() if names else []


def export():
    with events._db() as db:
        prefs = events._settings(db)
    with layouts._db(layouts._path()) as db:
        views = {k: [s,g,b] for k,s,g,b in db.execute("SELECT kind,scale,spacing,brief FROM layouts")
                 if k in layouts.KINDS}
    data=dict(version=1, notifications={k:prefs[k] for k in events.DEFAULT}, layouts=views)
    voice=_voice_path()
    if not voice.is_symlink() and voice.is_file() and voice.stat().st_size<=64:
        value=voice.read_text().strip()
        if value in _voices():
            data["voice"]=value
    name=voice.with_name("assistant-name")
    if not name.is_symlink() and name.is_file() and name.stat().st_size<=64:
        value=name.read_text().strip()
        if re.fullmatch(r"[A-Za-z]{2,22}",value):
            data["assistant_name"]=value
    return validate(data)


def validate(data):
    if not isinstance(data,dict) or set(data)-{"voice","assistant_name"}!={"version","notifications","layouts"} or type(data["version"]) is not int or data["version"]!=1:
        raise ValueError("Unsupported settings file")
    if "assistant_name" in data and (not isinstance(data["assistant_name"],str) or not re.fullmatch(r"[A-Za-z]{2,22}",data["assistant_name"])):
        raise ValueError("Invalid assistant name")
    if "voice" in data and data["voice"] not in _voices():
        raise ValueError("Invalid speaking voice")
    views,prefs=data["layouts"],data["notifications"]
    if isinstance(prefs,dict):
        for key in ("email","custom"):
            if key in events.DEFAULT:prefs.setdefault(key,events.DEFAULT[key])
    if not isinstance(views,dict) or not isinstance(prefs,dict) or set(prefs)!=set(events.DEFAULT):
        raise ValueError("Invalid preferences")
    for kind,row in views.items():
        if (kind not in layouts.KINDS or not isinstance(row,list) or len(row)!=3 or
            not all(type(n) is int for n in row) or row[0] not in range(8,16) or
            row[1] not in range(8,17) or row[2] not in (0,1)):
            raise ValueError("Invalid layout")
    if any(prefs[k] not in events.MODES for k in events.ICONS):
        raise ValueError("Invalid notification mode")
    times=prefs["quiet_start"],prefs["quiet_end"]
    if times!=("","") and (times[0]==times[1] or not all(
            isinstance(t,str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", t) for t in times)):
        raise ValueError("Invalid quiet hours")
    return data


def restore(data):
    validate(data)
    path=layouts._path()
    with layouts._db(path):
        pass
    with events._db() as db:
        db.execute("ATTACH DATABASE ? AS prefs",(str(path),))
        db.executemany("INSERT OR REPLACE INTO settings(k,v) VALUES(?,?)",data["notifications"].items())
        db.executemany("INSERT OR REPLACE INTO prefs.layouts(kind,scale,spacing,brief) VALUES(?,?,?,?)",
                       [(k,*row) for k,row in data["layouts"].items()])
    for key,file in (("voice",_voice_path()),("assistant_name",_voice_path().with_name("assistant-name"))):
        if key in data:
            file.parent.mkdir(mode=0o700,exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=file.parent,delete=False) as tmp:
                tmp.write(data[key].encode("ascii"))
            Path(tmp.name).replace(file)


def decode(raw):
    if len(raw)>16384:
        raise ValueError("Settings file too large.")
    return validate(json.loads(raw))


if __name__=="__main__":
    if sys.argv[1:]==["export"]:
        print(json.dumps(export(),indent=2))
    elif sys.argv[1:]==["import"]:
        restore(decode(sys.stdin.buffer.read(16385)))
        print("Preferences imported. Reboot between calls to reload all views.")
    else:
        raise SystemExit("Use export or import.")
