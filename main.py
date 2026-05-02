"""
Group 10 — FastAPI Server
Connects to MySQL, PostgreSQL, and SQLite databases.
Provides a unified REST API and a beautiful web UI to run and compare queries.
"""

import os
import time
import json
import sqlite3
from decimal import Decimal
from datetime import date, datetime
from contextlib import contextmanager

import mysql.connector
import psycopg2
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# ─── App Setup ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Group 10 — Database Comparison API",
    description="Compare MySQL, PostgreSQL, and SQLite query execution",
    version="1.0.0",
)

# Serve static files (screenshots, etc.)
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ─── Database Config ───────────────────────────────────────────────────

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "Group_10DB",
}

POSTGRES_CONFIG = {
    "host": "localhost",
    "dbname": "GROUP_10DB",
    "user": "postgres",
    "password": "postgres",
}

SQLITE_PATH = os.path.join(os.path.dirname(__file__), "Group_10DB.db")


# ─── Helpers ───────────────────────────────────────────────────────────


def json_serializer(obj):
    """Custom JSON serializer for types not serializable by default."""
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    if isinstance(obj, bytes):
        return obj.decode("utf-8", errors="replace")
    return str(obj)


@contextmanager
def get_mysql_conn():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def get_postgres_conn():
    conn = psycopg2.connect(**POSTGRES_CONFIG)
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def get_sqlite_conn():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def execute_query(db_type: str, query: str) -> dict:
    """Execute a query against the specified database and return results with timing."""
    start = time.perf_counter()
    columns = []
    rows = []
    error = None
    row_count = 0

    try:
        if db_type == "mysql":
            with get_mysql_conn() as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                if cursor.description:
                    columns = [desc[0] for desc in cursor.description]
                    rows = [list(row) for row in cursor.fetchall()]
                row_count = cursor.rowcount
                if not cursor.description:
                    conn.commit()
                cursor.close()

        elif db_type == "postgres":
            with get_postgres_conn() as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                if cursor.description:
                    columns = [desc[0] for desc in cursor.description]
                    rows = [list(row) for row in cursor.fetchall()]
                row_count = cursor.rowcount
                if not cursor.description:
                    conn.commit()
                cursor.close()

        elif db_type == "sqlite":
            with get_sqlite_conn() as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                if cursor.description:
                    columns = [desc[0] for desc in cursor.description]
                    rows = [list(row) for row in cursor.fetchall()]
                row_count = len(rows) if rows else cursor.rowcount
                if not cursor.description:
                    conn.commit()
                cursor.close()

    except Exception as e:
        error = str(e)

    elapsed = time.perf_counter() - start

    # Serialize all values to JSON-safe types
    safe_rows = []
    for row in rows:
        safe_rows.append([json_serializer(v) if not isinstance(v, (str, int, float, bool, type(None))) else v for v in row])

    return {
        "database": db_type,
        "query": query,
        "columns": columns,
        "rows": safe_rows,
        "row_count": row_count,
        "execution_time_ms": round(elapsed * 1000, 3),
        "error": error,
    }


# ─── Pydantic Models ──────────────────────────────────────────────────


class QueryRequest(BaseModel):
    query: str
    databases: list[str] = ["mysql", "postgres", "sqlite"]


# ─── API Routes ────────────────────────────────────────────────────────


@app.get("/api/health")
def health_check():
    """Check connectivity to all three databases."""
    status = {}

    try:
        with get_mysql_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
        status["mysql"] = {"status": "connected", "database": "Group_10DB"}
    except Exception as e:
        status["mysql"] = {"status": "error", "message": str(e)}

    try:
        with get_postgres_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
        status["postgres"] = {"status": "connected", "database": "GROUP_10DB"}
    except Exception as e:
        status["postgres"] = {"status": "error", "message": str(e)}

    try:
        with get_sqlite_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
        status["sqlite"] = {"status": "connected", "database": SQLITE_PATH}
    except Exception as e:
        status["sqlite"] = {"status": "error", "message": str(e)}

    return status


@app.get("/api/tables/{db_type}")
def list_tables(db_type: str):
    """List all tables in the specified database."""
    try:
        if db_type == "mysql":
            with get_mysql_conn() as conn:
                cursor = conn.cursor()
                cursor.execute("SHOW TABLES")
                tables = [t[0] for t in cursor]
                cursor.close()
                return {"database": db_type, "tables": tables}

        elif db_type == "postgres":
            with get_postgres_conn() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name"
                )
                tables = [t[0] for t in cursor]
                cursor.close()
                return {"database": db_type, "tables": tables}

        elif db_type == "sqlite":
            with get_sqlite_conn() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
                )
                tables = [t[0] for t in cursor]
                cursor.close()
                return {"database": db_type, "tables": tables}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

    return JSONResponse(
        status_code=400, content={"error": f"Unknown database type: {db_type}"}
    )


@app.post("/api/query")
def run_query(req: QueryRequest):
    """Execute a query against one or more databases and return compared results."""
    results = []
    for db in req.databases:
        if db in ("mysql", "postgres", "sqlite"):
            results.append(execute_query(db, req.query))
    return {"results": results}


@app.get("/api/schema/{db_type}/{table_name}")
def get_schema(db_type: str, table_name: str):
    """Get the schema of a specific table."""
    try:
        if db_type == "mysql":
            result = execute_query("mysql", f"DESCRIBE {table_name}")
        elif db_type == "postgres":
            result = execute_query(
                "postgres",
                f"SELECT column_name, data_type, is_nullable FROM information_schema.columns WHERE table_name='{table_name}' ORDER BY ordinal_position",
            )
        elif db_type == "sqlite":
            result = execute_query("sqlite", f"PRAGMA table_info({table_name})")
        else:
            return JSONResponse(
                status_code=400, content={"error": f"Unknown database: {db_type}"}
            )
        return result
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


# ─── Frontend ──────────────────────────────────────────────────────────


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    """Serve the main web UI."""
    html_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    with open(html_path, "r") as f:
        return HTMLResponse(content=f.read())


# ─── Main ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8005, reload=True)
