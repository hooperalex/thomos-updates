"""Independent in-memory charts for the current conversation. The browser receives only data."""
import json
import math
import time

current={}
by_id={}
kinds=["bar","line","area","doughnut","pie","scatter"]
tool={"name":"visual_chart","description":(
    "Create opens another chart alongside existing panels. Update, read or close by workspace window number (0 for selected or latest chart). Use real supplied or verified data only, with source and unit. "
    "Label examples explicitly and set example=true only when the user specifically asks for sample data. "
    "Give labels in order plus named series of numeric values. Scatter uses x and values for each series. "
    "For other types use x=[]. Update may reuse unchanged fields. For read/close use blank strings, false and empty arrays."),
    "inputSchema":{"type":"object","properties":{
        "action":{"type":"string","enum":["create","update","read","close"]},
        "number":{"type":"integer","minimum":0,"maximum":4},
        "kind":{"type":"string","enum":["",*kinds]},
        "title":{"type":"string"},"unit":{"type":"string"},"source":{"type":"string"},
        "example":{"type":"boolean"},"labels":{"type":"array","items":{"type":"string"}},
        "series":{"type":"array","items":{"type":"object","properties":{
            "name":{"type":"string"},"values":{"type":"array","items":{"type":"number"}},
            "x":{"type":"array","items":{"type":"number"}}},
            "required":["name","values","x"],"additionalProperties":False}}},
        "required":["action","kind","title","unit","source","example","labels","series"],"additionalProperties":False}}


def clear():
    global current
    current={}
    by_id.clear()


def remove(identifier):
    global current
    if by_id.pop(identifier,None) is current:
        current=next(reversed(by_id.values()),{})


def label(s,maximum=120):
    if not isinstance(s,str) or not s.strip() or len(s)>maximum:
        raise ValueError("Use short non-empty labels, names, units and a source.")
    return " ".join(s.split())


def numbers(seq):
    if not isinstance(seq,list) or not 1<=len(seq)<=240 or any(
            type(n) not in (int,float) or not math.isfinite(n) for n in seq):
        raise ValueError("Each series needs 1 to 240 finite numbers.")
    return list(seq)


def handle(args):
    global current
    action=args.get("action")
    if action=="close":
        remove(current.get("id"))
        return "Chart closed."
    if action=="read":
        return json.dumps(current,ensure_ascii=False) if current else "Blocked: no open chart."
    if action not in ("create","update"):
        return "Blocked: unknown chart action."
    if action=="update" and not current:
        return "Blocked: no chart to update."
    try:
        prev=current if action=="update" else {}
        def field(key):
            return args.get(key) or prev.get(key)
        kind=field("kind")
        if kind not in kinds:
            return "Blocked: choose a supported chart type."
        title=label(field("title"))
        unit=label(field("unit"),48)
        source=label(field("source"),500)
        example=args.get("example") is True or prev.get("example",False)
        if not example and source.casefold() in ("unknown","n/a","example","sample","none","unsourced","invented"):
            return "Blocked: provide an actual source or ask for an explicit example."
        raw=field("series")
        if not isinstance(raw,list) or not 1<=len(raw)<=6:
            return "Blocked: supply one to six named series."
        labels=[] if kind=="scatter" else [label(item,80) for item in field("labels") or []]
        series=[]
        for item in raw:
            name=label(item["name"],80)
            if any(s["name"]==name for s in series):
                return "Blocked: give each series a different name."
            values=numbers(item["values"])
            x=numbers(item["x"]) if kind=="scatter" else []
            if len(values)!=(len(x) if kind=="scatter" else len(labels)):
                return "Blocked: match each value to its label or x coordinate."
            if kind in ("doughnut","pie") and (min(values)<0 or max(values)==0):
                return "Blocked: pie and doughnut charts need nonnegative values and a positive total."
            series.append(dict(name=name,values=values,x=x))
        version=str(time.monotonic_ns())
        current=dict(id=prev.get("id",version),version=version,kind=kind,title=title,source=source,
                     example=example,labels=labels,unit=unit,series=series)
        by_id[current["id"]]=current
        return f"{'Example ' if example else ''}{kind.title()} chart ready: {title}, {len(series)} series, {unit}."
    except (TypeError,KeyError,OverflowError,ValueError) as exc:
        return "Blocked: "+(str(exc) if isinstance(exc,ValueError) else "check the chart fields and numeric data.")
