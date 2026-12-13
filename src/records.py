"""Local app records. Email excerpts and events are user-saved copies only."""
import re
import sqlite3
import unicodedata
from contextlib import contextmanager
from pathlib import Path

KINDS = ("task", "email", "note", "contact", "event")
_LIMITS = {"title": 300, "body": 32000, "person": 200, "address": 500, "when": 160, "source": 500}
_DETAILS = ("body", "person", "address", "when", "source")
# The old checklist remains authoritative for task names, completion and IDs.
_ROWS = """
SELECT 'task:' || t.id AS id, 'task' AS kind, t.item AS title,
       coalesce(r.body,'') AS body, coalesce(r.person,'') AS person,
       coalesce(r.address,'') AS address, coalesce(r.moment,'') AS "when",
       t.done AS done, coalesce(r.source,'local') AS source
FROM todos t LEFT JOIN app_records r ON r.todo_id=t.id
UNION ALL
SELECT kind || ':' || id AS id, kind, title, body, person, address, moment AS "when", 0 AS done, source
FROM app_records WHERE todo_id IS NULL
"""


@contextmanager
def _db(write=False):
    folder = Path.home() / ".jarvis-history"
    folder.mkdir(mode=0o700, exist_ok=True)
    db = sqlite3.connect(folder / "todos.sqlite", timeout=2)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS todos(id INTEGER PRIMARY KEY, item TEXT, done INTEGER DEFAULT 0)")
            db.execute("""CREATE TABLE IF NOT EXISTS app_records(
                id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL,
                todo_id INTEGER UNIQUE REFERENCES todos(id) ON DELETE CASCADE,
                title TEXT, body TEXT NOT NULL, person TEXT NOT NULL, address TEXT NOT NULL,
                moment TEXT NOT NULL, source TEXT NOT NULL,
                CHECK ((kind='task')=(todo_id IS NOT NULL)))""")
            if write:
                db.execute("PRAGMA foreign_keys=ON")
                db.execute("BEGIN IMMEDIATE")
            yield db
    finally:
        db.close()


def _kind(value):
    if not isinstance(value, str):
        raise ValueError("Use task, email, note, contact or event.")
    value = value.strip().casefold().removesuffix("s")
    if value and value not in KINDS:
        raise ValueError("Use task, email, note, contact or event.")
    return value


def _record(row):
    return dict(dict(row), done=bool(row["done"])) if row else None


def _get(db, key):
    if not isinstance(key, str) or not re.fullmatch(r"[a-z]+:[1-9][0-9]{0,18}", key):
        return None
    kind, number = key.split(":")
    if kind not in KINDS or int(number) > 2**63 - 1:
        return None
    tasks, others = _ROWS.split("UNION ALL")
    sql = tasks + " WHERE t.id=?" if kind == "task" else others + " AND app_records.id=? AND kind=?"
    args = (number,) if kind == "task" else (number, kind)
    return _record(db.execute(sql, args).fetchone())


def get(id):
    with _db() as db:
        return _get(db, id)


def _normal(value):
    folded = unicodedata.normalize("NFKD", value.casefold())
    return "".join(c for c in folded if not unicodedata.combining(c))


def search(kind="", query="", limit=100):
    """All terms must appear, possibly in different fields. Keep checklist order."""
    kind = _kind(kind)
    if not isinstance(query, str) or len(query) > 500:
        raise ValueError("Use up to 500 characters to search.")
    if type(limit) is not int or limit < 0:
        raise ValueError("Use a nonnegative integer limit.")
    if not limit:
        return []
    terms = set(_normal(query).split())
    found = []
    with _db() as db:
        sql = "SELECT * FROM (" + _ROWS + ")"
        if kind:
            sql += " WHERE kind=?"
        sql += " ORDER BY CASE WHEN kind='task' THEN 0 ELSE 1 END, CASE WHEN kind='task' THEN 1 ELSE -1 END * CAST(substr(id,instr(id,':')+1) AS INTEGER)"
        for row in db.execute(sql, (kind,) if kind else ()):
            if terms:
                text = _normal(" ".join(str(row[k]) for k in row.keys() if k != "done"))
                if not all(term in text for term in terms):
                    continue
            found.append(_record(row))
            if len(found) >= limit:
                break
    return found


def _clean(key, value, kind):
    maximum = 100 if key == "title" and kind == "task" else _LIMITS[key]
    if not isinstance(value, str) or "\0" in value or len(value) > maximum:
        raise ValueError(f"Use text up to {maximum} characters for {key}.")
    if key == "title":
        value = " ".join(value.split())
    return value.strip()


def save(record):
    """Insert once, or patch supplied fields by stable ID. Never replace by title."""
    if not isinstance(record, dict) or record.keys() - _LIMITS.keys() - {"kind", "id", "done"}:
        raise ValueError("Use the supported record fields.")
    key = record.get("id", "")
    with _db(write=True) as db:
        old = _get(db, key) if key else None
        if key != "" and not old:
            raise ValueError("Record not found.")
        kind = _kind(record.get("kind", "")) or (old and old["kind"])
        if not kind or (old and kind != old["kind"]):
            raise ValueError("Choose a record type and keep it unchanged.")
        data = {k: _clean(k, record[k], kind) if k in record else (old or {}).get(k, "")
                for k in _LIMITS}
        data["source"] = data["source"] or "local"
        if kind == "contact" and not data["title"]:
            data["title"] = _clean("title", data["person"] or data["address"], kind)
        if not data["title"]:
            raise ValueError("Give this record a title.")
        done = record.get("done", old["done"] if old else False)
        if type(done) is not bool or (kind != "task" and done):
            raise ValueError("Only tasks can be marked done.")
        title = data["title"]
        if kind == "task":
            if "title" in record and re.search(r"\b(password|passcode|api key|private key|one.time code|credit card)\b", title, re.I):
                raise ValueError("Please keep credentials out of your checklist.")
            if not old:
                match = db.execute("SELECT id FROM todos WHERE done=? AND item=? COLLATE NOCASE ORDER BY id LIMIT 1",
                                   (done, title)).fetchone()
                if match:
                    old = _get(db, f"task:{match[0]}")
                    for field in _DETAILS:
                        previous = old[field]
                        if field not in record or not data[field] or (field == "source" and data[field] == "local"):
                            data[field] = previous
                        elif previous and previous != data[field] and not (field == "source" and previous == "local"):
                            raise ValueError("That task already has details. Edit it by ID.")
                    title = old["title"]
            if old:
                number = int(old["id"].split(":")[1])
                db.execute("UPDATE todos SET item=?,done=? WHERE id=?", (title, done, number))
            else:
                number = db.execute("INSERT INTO todos(item,done) VALUES(?,?)", (title, done)).lastrowid
            db.execute("""INSERT INTO app_records(kind,todo_id,body,person,address,moment,source)
                          VALUES('task',?,?,?,?,?,?) ON CONFLICT(todo_id) DO UPDATE SET
                          body=excluded.body,person=excluded.person,address=excluded.address,
                          moment=excluded.moment,source=excluded.source""",
                       (number, *(data[k] for k in _DETAILS)))
        else:
            values = (title, *(data[k] for k in _DETAILS))
            if old:
                number = int(key.split(":")[1])
                db.execute("""UPDATE app_records SET title=?,body=?,person=?,address=?,moment=?,source=?
                              WHERE id=? AND kind=?""", (*values, number, kind))
            else:
                match = db.execute("""SELECT id FROM app_records WHERE kind=? AND title=? COLLATE NOCASE
                                      AND body=? AND person=? AND address=? AND moment=? AND source=?""",
                                   (kind, *values)).fetchone()
                if match:
                    number = match[0]
                else:
                    number = db.execute("""INSERT INTO app_records(kind,title,body,person,address,moment,source)
                                           VALUES(?,?,?,?,?,?,?)""", (kind, *values)).lastrowid
        return _get(db, f"{kind}:{number}")


def complete(id, done):
    if not isinstance(id, str) or not id.startswith("task:"):
        raise ValueError("Choose a task to mark done.")
    return save({"id": id, "done": done})
