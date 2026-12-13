"""Learned word and phrase artwork, backed by local assets and validated polygons."""
from contextlib import contextmanager
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sqlite3
import threading

tool = {
    "name": "teach_shape",
    "description": (
        "Associate a concrete spoken word or short phrase with a reusable local illustration. "
        "Look up a match first. Save a single emoji or installed @number chosen by meaning. "
        "If none fits, draw a recognizable closed silhouette with 8–40 ordered [x,y] vertices "
        "in 0–100 screen coordinates from top left. The last vertex connects to the first. "
        "Use empty points for a symbol or empty icon for a polygon. Remove forgets one association."
    ),
    "inputSchema": {"type": "object", "properties": {
        "action": {"type": "string", "enum": ["lookup", "save", "remove"]},
        "word": {"type": "string", "description": "One to six words, no punctuation except hyphens and apostrophes."},
        "icon": {"type": "string", "description": "Single literal emoji, installed @number, or empty."},
        "points": {"type": "array", "items": {"type": "array", "items": {"type": "number", "minimum": 0, "maximum": 100},
                                             "minItems": 2, "maxItems": 2}, "maxItems": 40}
    }, "required": ["action", "word", "icon", "points"], "additionalProperties": False}
}

_ASSETS = Path(__file__).resolve().parent / "assets" / "icons.sqlite"
_THREAD = threading.local()
_LOCK = threading.RLock()
_saved = {}
_PRIORITY = ("lucide", "tabler", "mdi", "material-symbols", "fluent", "fluent-emoji-flat", "fluent-color")
_FILLER = frozenset("""
a an and or but it its as at by can could did do does done for from had has have he her here
him his how i if in into is just like me more most my no not of off on one only our out over
really she so some than that the their them then there these they this those through to too under
us very was we well were what when where which who why will with would yes you your yours
about again also am are be been being both any each every all even much please ok okay now actually
""".split())


def _word(value):
    if not isinstance(value, str) or len(value) > 80:
        return ""
    text = value.casefold().replace("’", "'").strip()
    if not re.fullmatch(r"[^\W_]+(?:[ '\-]+[^\W_]+){0,5}", text):
        return ""
    words = re.findall(r"[^\W_]+", text)
    if not any(w not in _FILLER and len(w) > 1 for w in words):
        return ""
    return " ".join(words)


def _assets():
    if not hasattr(_THREAD, "db"):
        _THREAD.db = sqlite3.connect(_ASSETS.as_uri() + "?mode=ro&immutable=1", uri=True)
    return _THREAD.db


def _variants(word):
    yield word
    if word.endswith("ies"):
        yield word[:-3] + "y"
    if word.endswith(("ches", "shes", "xes", "sses", "oes")):
        yield word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        yield word[:-1]


@lru_cache(maxsize=4096)
def _suggest(word):
    try:
        for term in _variants(word):
            if len(term) < 2 or term in _FILLER:
                continue
            # FTS narrows the candidates. Only accept the whole name, optionally
            # followed by appearance metadata. "car" must never select "car crash".
            rows = _assets().execute(
                'SELECT rowid,name,family FROM names WHERE names MATCH ? LIMIT 240',
                ('name:"' + term + '"',))
            best = None
            for ident, name, family in rows:
                if family not in _PRIORITY:
                    continue
                name = name.casefold()
                if name != term and re.sub(r" (?:outline(?: rounded)?|rounded|\d+ (?:regular|filled))$", "", name) != term:
                    continue
                score = (_PRIORITY.index(family), name != term, ident)
                if best is None or score < best:
                    best = score
                    if score[:2] == (0, False):
                        break
            if best:
                return "@" + str(best[2])
    except sqlite3.Error:
        pass
    return ""


def suggest(word):
    key = _word(word)
    return _suggest(key) if key else ""


def _path():
    return Path.home() / ".jarvis-history" / "shapes.sqlite"


@contextmanager
def _store():
    path = _path()
    path.parent.mkdir(mode=0o700, exist_ok=True)
    db = sqlite3.connect(path, timeout=2)
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS shapes(word TEXT PRIMARY KEY, icon TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS outlines(token TEXT PRIMARY KEY, points TEXT NOT NULL)")
            yield db
    finally:
        db.close()


def mapping():
    """Refresh at startup or after a worker edit. Return a caller-owned snapshot."""
    with _LOCK:
        path = _path()
        with _store() as db:
            _saved[path] = dict(db.execute("SELECT word,icon FROM shapes"))
        return _saved[path].copy()


def resolve(word):
    key = _word(word)
    if not key:
        return ""
    with _LOCK:
        path = _path()
        if path not in _saved:
            mapping()
        value = _saved[path].get(key)
    return value or _suggest(key)


def _polygon(points):
    if not isinstance(points, list) or not 8 <= len(points) <= 40:
        raise ValueError("Provide 8–40 polygon vertices.")
    vertices = []
    for pair in points:
        if not isinstance(pair, (tuple,list)) or len(pair) != 2 or not all(
                type(v) in (int,float) and 0 <= v <= 100 and math.isfinite(v) for v in pair):
            raise ValueError("Use numeric [x,y] vertices from 0 to 100.")
        vertices.append(tuple(round(float(v), 3) for v in pair))
    area = sum(x*y2-y*x2 for (x,y),(x2,y2) in zip(vertices,vertices[1:]+vertices[:1]))
    if len(set(vertices)) < 3 or abs(area) < 2:
        raise ValueError("Use a visible closed outline with nonzero area.")
    return json.dumps(vertices, separators=(",",":"), allow_nan=False)


@lru_cache(maxsize=256)
def _outline(path, token):
    with _store() as db:
        row = db.execute("SELECT points FROM outlines WHERE token=?", (token,)).fetchone()
    if not row:
        raise LookupError
    data = json.loads(row[0])
    if "^" + sha256(_polygon(data).encode()).hexdigest()[:12] != token:
        raise ValueError
    return tuple(map(tuple, data))


def get_path(token):
    if not isinstance(token, str) or not re.fullmatch(r"\^[0-9a-f]{12}", token):
        return None
    try:
        return [list(pair) for pair in _outline(_path(), token)]
    except (ValueError, LookupError, sqlite3.Error, OSError):
        return None


@lru_cache(maxsize=1)
def _emoji():
    return {e.replace("\ufe0f",""):e for e, in _assets().execute(
        "SELECT emoji FROM entries WHERE family='emoji' AND emoji<>''")}


def _symbol(icon):
    if not isinstance(icon, str) or len(icon) > 48:
        raise ValueError("Supply a single emoji or installed @number.")
    if re.fullmatch(r"@[1-9][0-9]{0,5}", icon):
        if _assets().execute("SELECT 1 FROM entries WHERE id=? AND length(svg)>0", (int(icon[1:]),)).fetchone():
            return icon
    elif icon:
        emoji = _emoji().get(icon.replace("\ufe0f",""))
        if emoji and icon in (emoji, emoji.replace("\ufe0f",""), emoji + "\ufe0f"):
            return emoji
    raise ValueError("Choose a single installed emoji or valid @number.")


def handle(args):
    if not isinstance(args, dict):
        return "Blocked: supply a word and action."
    word = _word(args.get("word"))
    if not word:
        return "Blocked: choose one to six meaningful words."
    op = args.get("action")
    try:
        if op == "lookup":
            icon = resolve(word)
            return "Local match: " + icon if icon else "No close local match."
        if op not in ("save","remove"):
            return "Blocked: use lookup, save or remove."
        polygon = None
        if op == "save":
            icon, points = args.get("icon",""), args.get("points",[])
            if not isinstance(points,list) or (points and icon != ""):
                raise ValueError("Use either one symbol or one outline.")
            if points:
                polygon = _polygon(points)
                icon = "^" + sha256(polygon.encode()).hexdigest()[:12]
            else:
                icon = _symbol(icon)
        with _LOCK:
            with _store() as db:
                db.execute("BEGIN IMMEDIATE")
                if op == "remove":
                    removed = db.execute("DELETE FROM shapes WHERE word=?", (word,)).rowcount
                else:
                    if polygon:
                        db.execute("INSERT OR IGNORE INTO outlines VALUES(?,?)", (icon,polygon))
                        if db.execute("SELECT points FROM outlines WHERE token=?", (icon,)).fetchone()[0] != polygon:
                            raise ValueError("Use a slightly different outline.")
                    db.execute("INSERT OR REPLACE INTO shapes VALUES(?,?)", (word,icon))
            _saved.pop(_path(),None)
        if op == "remove":
            return "Removed local association." if removed else "No saved association."
        return "Saved local association: " + icon
    except ValueError as error:
        return "Blocked: " + str(error)
    except (OSError, sqlite3.Error):
        return "Blocked: local shape library unavailable."
