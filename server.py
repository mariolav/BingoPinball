#!/usr/bin/env python3
"""
BingoPinball Web & Persistent SQLite API Server.

Serves static files from /app/www (or ./www locally) on port 80 and exposes
a lightweight JSON REST API backed by SQLite (/data/pinball.db) so custom
table layouts survive TerraMaster TOS upgrades and Docker image updates.
"""

import json
import mimetypes
import os
import sqlite3
import urllib.parse
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = int(os.environ.get("PORT", "80"))
BASE_DIR = Path(__file__).resolve().parent
WWW_DIR = Path(os.environ.get("WWW_DIR", str(BASE_DIR / "www")))
DATA_DIR = Path(os.environ.get("DATA_DIR", "/data" if Path("/data").exists() else str(BASE_DIR / "data")))
DB_PATH = DATA_DIR / "pinball.db"

# Ensure ES modules (.js) always serve with the proper JavaScript MIME type
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("application/javascript", ".mjs")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


def init_db() -> None:
    """Create persistent SQLite database and custom_tables schema if missing."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS custom_tables (
                id TEXT PRIMARY KEY,
                base_table_id TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                geometry_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    print(f"[SQLite] Persistent table database ready at: {DB_PATH}", flush=True)


def list_tables() -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, base_table_id, name, description, geometry_json, updated_at "
            "FROM custom_tables ORDER BY updated_at ASC"
        ).fetchall()
        out = []
        for r in rows:
            try:
                geom = json.loads(r["geometry_json"])
            except Exception:
                continue
            out.append(
                {
                    "id": r["id"],
                    "baseTableId": r["base_table_id"],
                    "name": r["name"],
                    "description": r["description"],
                    "geometry": geom,
                    "updatedAt": r["updated_at"],
                }
            )
        return out


def upsert_table(payload: dict) -> dict:
    table_id = str(payload.get("id", "")).strip()
    base_id = str(payload.get("baseTableId", table_id)).strip()
    name = str(payload.get("name", "CUSTOM TABLE")).strip()[:48]
    desc = str(payload.get("description", "Custom edited table saved in SQLite.")).strip()[:200]
    geometry = payload.get("geometry")

    if not table_id or not isinstance(geometry, dict):
        raise ValueError("Missing required 'id' or 'geometry' object.")

    now_iso = datetime.now(timezone.utc).isoformat()
    geom_str = json.dumps(geometry, separators=(",", ":"))

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO custom_tables (id, base_table_id, name, description, geometry_json, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                base_table_id = excluded.base_table_id,
                name = excluded.name,
                description = excluded.description,
                geometry_json = excluded.geometry_json,
                updated_at = excluded.updated_at
            """,
            (table_id, base_id, name, desc, geom_str, now_iso),
        )
        conn.commit()

    return {
        "ok": True,
        "id": table_id,
        "baseTableId": base_id,
        "name": name,
        "updatedAt": now_iso,
        "dbPath": str(DB_PATH),
    }


def delete_table(table_id: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("DELETE FROM custom_tables WHERE id = ?", (table_id,))
        conn.commit()
        return cur.rowcount > 0


class PinballRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WWW_DIR), **kwargs)

    def end_headers(self):
        # Prevent stale JS/CSS caching after Dockhand updates
        self.send_header("Cache-Control", "no-cache, must-revalidate")
        super().end_headers()

    def _send_json(self, data: dict, status: int = 200) -> None:
        raw = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/tables":
            try:
                self._send_json({"ok": True, "tables": list_tables(), "dbPath": str(DB_PATH)})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return
        if parsed.path == "/api/health":
            self._send_json({"ok": True, "dbPath": str(DB_PATH), "exists": DB_PATH.exists()})
            return
        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/tables":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 2_000_000:
                    self._send_json({"ok": False, "error": "Invalid payload size"}, status=400)
                    return
                body = self.rfile.read(length).decode("utf-8")
                payload = json.loads(body)
                result = upsert_table(payload)
                self._send_json(result, status=200)
            except ValueError as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=400)
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return
        self._send_json({"ok": False, "error": "Not found"}, status=404)

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/api/tables/"):
            table_id = urllib.parse.unquote(parsed.path[len("/api/tables/"):]).strip()
            if not table_id:
                self._send_json({"ok": False, "error": "Missing table id"}, status=400)
                return
            try:
                deleted = delete_table(table_id)
                self._send_json({"ok": True, "deleted": deleted, "id": table_id})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return
        self._send_json({"ok": False, "error": "Not found"}, status=404)

    def log_message(self, fmt, *args):
        # Keep container logs clean (only log API calls or errors)
        if "/api/" in self.path or (args and str(args[1]).startswith(("4", "5"))):
            super().log_message(fmt, *args)


def main() -> None:
    init_db()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), PinballRequestHandler)
    print(f"[BingoPinball] Serving {WWW_DIR} + SQLite API on http://0.0.0.0:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
