"""DAX e M: fichas, testes e progresso. Flask + SQLite."""
import json
import os
import sqlite3
from pathlib import Path

from flask import Flask, abort, g, jsonify, render_template, request

BASE = Path(__file__).parent
DB_PATH = os.environ.get("ESTUDO_DB_PATH", str(BASE / "estudo.db"))

app = Flask(__name__)


def load_content():
    commands = []
    for lang in ("dax", "m"):
        data = json.loads((BASE / "content" / f"{lang}.json").read_text(encoding="utf-8"))
        for c in data["commands"]:
            commands.append({**c, "lang": lang})
    return commands


CONTENT = load_content()
QUESTION_IDS = {q["id"] for c in CONTENT for q in c["questions"]}


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS answers (
                uid TEXT PRIMARY KEY, qid TEXT NOT NULL, correct INTEGER NOT NULL,
                day TEXT NOT NULL, ts INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS tests (
                uid TEXT PRIMARY KEY, kind TEXT NOT NULL, total INTEGER NOT NULL,
                correct INTEGER NOT NULL, day TEXT NOT NULL, ts INTEGER NOT NULL);
        """)


init_db()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.context_processor
def assets():
    static = BASE / "static"
    return {"version": int(max(f.stat().st_mtime for f in static.iterdir()))}


@app.route("/")
def index():
    return render_template("index.html", base=request.script_root)


@app.get("/api/content")
def content():
    return jsonify(CONTENT)


@app.get("/api/state")
def state():
    db = get_db()
    return jsonify(
        answers=[dict(r) for r in db.execute("SELECT * FROM answers ORDER BY ts, rowid")],
        tests=[dict(r) for r in db.execute("SELECT * FROM tests ORDER BY ts, rowid")],
    )


def body():
    # Exigir JSON impede envios a partir de formulários de outros sites.
    data = request.get_json(silent=True) if request.is_json else None
    if not isinstance(data, dict):
        abort(400)
    return data


def valid_common(d):
    return (isinstance(d.get("uid"), str) and 0 < len(d["uid"]) <= 60
            and isinstance(d.get("day"), str) and len(d["day"]) == 10
            and type(d.get("ts")) is int and 0 < d["ts"] < 10**14)


@app.post("/api/answers")
def add_answer():
    d = body()
    if not valid_common(d) or d.get("qid") not in QUESTION_IDS or type(d.get("correct")) is not bool:
        abort(400)
    db = get_db()
    db.execute("INSERT OR IGNORE INTO answers VALUES (?,?,?,?,?)",
               (d["uid"], d["qid"], int(d["correct"]), d["day"], d["ts"]))
    db.commit()
    return jsonify(ok=True)


@app.post("/api/tests")
def add_test():
    d = body()
    total, correct = d.get("total"), d.get("correct")
    if (not valid_common(d) or d.get("kind") not in ("treino", "misto", "comando", "diagnostico")
            or type(total) is not int or type(correct) is not int or not 0 <= correct <= total <= 200
            or total == 0):
        abort(400)
    db = get_db()
    db.execute("INSERT OR IGNORE INTO tests VALUES (?,?,?,?,?,?)",
               (d["uid"], d["kind"], total, correct, d["day"], d["ts"]))
    db.commit()
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5077)))
