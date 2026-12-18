import os
import socket

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

app = Flask(__name__)
schema_ready = False


def connect():
    """Saari DB settings environment variables se aati hain (code mein password nahi)."""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "tasks"),
        user=os.getenv("DB_USER", "tasks"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
        row_factory=dict_row,
    )


def db():
    """Connection deta hai; pehli dafa table bhi bana deta hai (RDS par bhi chalega)."""
    global schema_ready
    conn = connect()
    if not schema_ready:
        # Lock: do workers ek saath table banane ki koshish na karein
        conn.execute("SELECT pg_advisory_xact_lock(1)")
        conn.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                   id SERIAL PRIMARY KEY,
                   title VARCHAR(200) NOT NULL,
                   done BOOLEAN NOT NULL DEFAULT FALSE,
                   created_at TIMESTAMPTZ NOT NULL DEFAULT now()
               )"""
        )
        conn.commit()
        schema_ready = True
    return conn


@app.errorhandler(psycopg.OperationalError)
def db_down(error):
    app.logger.error("Database error: %s", error)
    return jsonify(error="database unavailable"), 503


@app.get("/api/live")
def live():
    return jsonify(status="ok")


@app.get("/api/health")
def health():
    with db() as conn:
        conn.execute("SELECT 1")
    return jsonify(status="ok", database="connected", served_by=socket.gethostname())


@app.get("/api/tasks")
def list_tasks():
    with db() as conn:
        rows = conn.execute("SELECT id, title, done FROM tasks ORDER BY id DESC").fetchall()
    return jsonify(rows)


@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True)
    title = data.get("title") if isinstance(data, dict) else None
    if not isinstance(title, str) or not title.strip() or len(title.strip()) > 200:
        return jsonify(error="title is required (max 200 characters)"), 400
    with db() as conn:
        row = conn.execute(
            "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
            (title.strip(),),
        ).fetchone()
    return jsonify(row), 201


@app.patch("/api/tasks/<int:task_id>")
def toggle_task(task_id):
    with db() as conn:
        row = conn.execute(
            "UPDATE tasks SET done = NOT done WHERE id = %s RETURNING id, title, done",
            (task_id,),
        ).fetchone()
    return (jsonify(row), 200) if row else (jsonify(error="not found"), 404)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with db() as conn:
        deleted = conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,)).rowcount
    return ("", 204) if deleted else (jsonify(error="not found"), 404)
