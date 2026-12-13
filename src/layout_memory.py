"""Per-view reading preferences. Only explicit corrections change the layout."""
from contextlib import contextmanager
from pathlib import Path
import re
import sqlite3
import threading

KINDS = tuple("tasks list records table text detail task email note contact event windows slides chart mind_map".split())
_ISSUES = ("overflow", "clipping", "overlap")
_STEPS = {"bigger": (1, 0), "smaller": (-1, 0), "more_space": (0, 1), "less_space": (0, -1)}
_LOCK = threading.RLock()
_cache = {}

# Match the entire utterance so quoted feedback, edits to other objects and
# instructions with a second action can be handled in their original context.
_subject = r"(?:(?:the|this|that|my) )?(?:text|writing|type|font(?: size)?|letters|words|print|layout|spacing|it|this|that)"
_lead = rf"(?:(?:make |give me )?{_subject} (?:is |s |looks |feels )?|(?:it|that|this)s |make )?(?:a (?:bit|little) |slightly |much |way )?"
_layout = r"(?:(?:my|this|the|that) )?(?:(?:text|font|layout|display|view|spacing) )?(?:layout|preferences|settings|format|style|spacing|font size)"
_rules = [
    ("bigger", _lead + r"(?:bigger|larger|too (?:small|tiny)|hard to read|easier to read)"),
    ("smaller", _lead + r"(?:smaller|tinier|too (?:big|large|huge))"),
    ("bigger", r"(?:increase|enlarge|raise) (?:the )?(?:font|text)(?: size)?"),
    ("smaller", r"(?:reduce|decrease|shrink) (?:the )?(?:font|text)(?: size)?"),
    ("more_space", _lead + r"(?:too (?:cramped|crowded|tight|dense|squashed)|more (?:breathing )?spac(?:e|ing))"),
    ("more_space", r"(?:(?:give me|add|leave) (?:a (?:little|bit) )?more space(?: between (?:the )?(?:lines|rows|items|words))?|increase (?:the )?spacing|spread (?:it|this|them|things) out|space (?:it|them|this) out)"),
    ("less_space", _lead + r"(?:less spac(?:e|ing)|too much (?:empty )?spac(?:e|ing)|more compact)"),
    ("less_space", r"(?:reduce|decrease|tighten) (?:the )?spacing"),
    ("brief", _lead + r"(?:too much text|too many words|too wordy|shorter|more concise|brief|briefer|less text|fewer words)"),
    ("brief", r"(?:(?:show|use) (?:less text|fewer words)|keep it (?:short|brief)|there s too much text)"),
    ("full", r"(?:show |use )?(?:more text|(?:the )?full text|longer version)"),
    ("remember", rf"(?:remember|save|keep) {_layout}"),
    ("reset", rf"(?:reset|forget|clear) {_layout}|(?:restore|use|go back to) (?:the )?default (?:layout|spacing|font size|settings)|reset to defaults"),
]


def command(text):
    phrase = " ".join(re.findall(r"[a-z0-9]+", text.casefold()))
    phrase = re.sub(r"^(?:jarvis |please |(?:could|can|would|will) you )+", "", phrase)
    phrase = phrase.removesuffix(" please")
    for op, pattern in _rules:
        if re.fullmatch(pattern, phrase):
            return op
    return None


def _path():
    return Path.home() / ".jarvis-history" / "layout.sqlite"


@contextmanager
def _db(path):
    path.parent.mkdir(mode=0o700, exist_ok=True)
    db = sqlite3.connect(path, timeout=2)
    try:
        with db:
            db.execute("""CREATE TABLE IF NOT EXISTS layouts(
              kind TEXT PRIMARY KEY, scale INTEGER NOT NULL CHECK(scale BETWEEN 8 AND 15),
              spacing INTEGER NOT NULL CHECK(spacing BETWEEN 8 AND 16),
              brief INTEGER NOT NULL CHECK(brief IN (0,1)))""")
            db.execute("""CREATE TABLE IF NOT EXISTS hints(
              kind TEXT, issue TEXT, PRIMARY KEY(kind,issue))""")
            yield db
    finally:
        db.close()


def _read(db, kind):
    return db.execute("SELECT scale,spacing,brief FROM layouts WHERE kind=?", (kind,)).fetchone() or (10,10,0)


def _values(row):
    return dict(scale=row[0]/10, spacing=row[1]/10, brief=bool(row[2]))


def get(kind):
    if kind not in KINDS:
        return _values((10,10,0))
    path = _path()
    with _LOCK:
        if (path,kind) not in _cache:
            with _db(path) as db:
                _cache[path,kind] = _read(db, kind)
        return _values(_cache[path,kind])


def apply(kind, op):
    if kind not in KINDS or op not in (*_STEPS, "brief", "full", "remember", "reset"):
        raise ValueError("Unknown view or layout correction.")
    path = _path()
    with _LOCK:
        with _db(path) as db:
            db.execute("BEGIN IMMEDIATE")
            scale, spacing, brief = _read(db, kind)
            if op == "reset":
                db.execute("DELETE FROM layouts WHERE kind=?", (kind,))
                db.execute("DELETE FROM hints WHERE kind=?", (kind,))
                row = (10,10,0)
            else:
                ds, dg = _STEPS.get(op, (0,0))
                if op in ("brief", "full"):
                    brief = int(op == "brief")
                row = (max(8,min(15,scale+ds)), max(8,min(16,spacing+dg)), brief)
                db.execute("INSERT OR REPLACE INTO layouts VALUES(?,?,?,?)", (kind,*row))
        _cache[path,kind] = row
        return _values(row)


def observed(kind, issue):
    """At most three distinct flags per view, never text, counts or preference changes."""
    if kind not in KINDS or issue not in _ISSUES:
        return False
    with _LOCK, _db(_path()) as db:
        db.execute("INSERT OR IGNORE INTO hints VALUES(?,?)", (kind,issue))
    return True


def context():
    lines = []
    with _LOCK, _db(_path()) as db:
        prefs = {k:(s,g,b) for k,s,g,b in db.execute("SELECT kind,scale,spacing,brief FROM layouts")
                 if k in KINDS and s in range(8,16) and g in range(8,17) and b in (0,1)}
        hints = set(db.execute("SELECT kind,issue FROM hints"))
        for kind in KINDS:
            flags = [issue for issue in _ISSUES if (kind,issue) in hints]
            if kind in prefs or flags:
                s,g,b = prefs.get(kind,(10,10,0))
                parts = [f"text {s/10:g}x", f"spacing {g/10:g}x"] if kind in prefs else []
                if b:
                    parts.append("brief")
                if flags:
                    parts.append("avoid " + "/".join(flags))
                lines.append(kind + " " + ", ".join(parts))
    return "Saved view guidance. " + ". ".join(lines) + "." if lines else ""
