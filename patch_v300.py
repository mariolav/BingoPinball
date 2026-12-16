#!/usr/bin/env python3
"""
v3.0.0 Patcher for BingoPinball — Visual Table Editor + Persistent SQLite Backend.

Creates & updates:
  1. server.py          Zero-dependency Python HTTP + SQLite API server (/api/tables)
  2. Dockerfile         Runs server.py on port 80 with persistent /data/pinball.db
  3. docker-compose.yml Mounts /Volume1/MNPpc/BingoPinball/data:/data
  4. www/js/ui/tableEditor.js  Full visual drag-and-drop Table Editor & SQLite sync
  5. Patches index.html, physics.js, renderer.js, input.js, and main.js for v3.0.0

Usage:
  python3 patch_v300.py
"""

import re
import sys
from pathlib import Path

PROJECT_DIR = Path("/Volume1/MNPpc/BingoPinball")
WWW_DIR = PROJECT_DIR / "www"


def read_text(path: Path) -> str:
    if not path.is_file():
        print(f"Error: Missing required file {path}", file=sys.stderr)
        sys.exit(1)
    return path.read_text(encoding="utf-8")


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {path}")


# =============================================================================
# 1. PERSISTENT SQLITE + STATIC WEB SERVER (server.py)
# =============================================================================
SERVER_PY = r'''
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
'''

# =============================================================================
# 2. UPDATED DOCKERFILE & DOCKER-COMPOSE.YML (Python + Persistent /data)
# =============================================================================
DOCKERFILE = r"""
FROM python:3.12-alpine

WORKDIR /app

COPY server.py /app/server.py
COPY www/ /app/www/

RUN mkdir -p /data && chmod -R a+rX /app/www

ENV PORT=80
ENV WWW_DIR=/app/www
ENV DATA_DIR=/data

EXPOSE 80
VOLUME ["/data"]

CMD ["python3", "/app/server.py"]
"""

DOCKER_COMPOSE_YML = r"""
services:
  bingo-pinball:
    image: ghcr.io/mariolav/bingo-pinball:latest
    container_name: bally-magic-lines-bingo
    restart: unless-stopped
    ports:
      - "8190:80"
    volumes:
      - /Volume1/MNPpc/BingoPinball/data:/data
"""

# =============================================================================
# 3. VISUAL TABLE EDITOR & SQLITE SYNC MODULE (www/js/ui/tableEditor.js)
# =============================================================================
TABLE_EDITOR_JS = r"""
/**
 * Visual Playfield Table Editor & Persistent SQLite Storage Manager.
 *
 * Allows operators to drag posts, pop bumpers, drop targets, saucers,
 * spinners, rollover lanes, outlanes, stars, and wall-segment endpoints,
 * add new parts or guide lines, drop a live test ball, and save directly
 * to SQLite (/api/tables) so customizations survive TOS & Docker updates.
 */

function deepClone(obj) {
  return JSON.parse(JSON.stringify(obj));
}

function distToSegment(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * vx + (py - y1) * vy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}

export function createTableEditor({
  state,
  tables,
  getActiveTable,
  audio,
  physics,
  renderer,
  backglass,
  onReloadTable,
  onSelectTable
}) {
  // Preserve factory defaults of built-in tables so Reset always works cleanly
  const factoryGeometries = new Map();
  const builtInIds = new Set();
  tables.forEach(t => {
    builtInIds.add(t.id);
    factoryGeometries.set(t.id, deepClone(t.geometry));
  });

  let activeTool = 'move'; // move | addRedPin | addYellowPin | addPop | addLine | delete | dropBall
  let selected = null;     // { kind, index, end? }
  let dragging = null;     // { kind, index, end?, offsetX, offsetY }
  let lineStart = null;    // { x, y } for addLine tool
  let pointerPt = { x: -999, y: -999 };
  let storageMode = 'sqlite';

  function getGeom() {
    return getActiveTable()?.geometry;
  }

  function syncLiveTable() {
    const t = getActiveTable();
    if (!t) return;
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    if (renderer.rebuildStatic) renderer.rebuildStatic();
  }

  // Hit-test editable playfield items (endpoints first, then parts, then wall lines)
  function hitTest(pt) {
    const g = getGeom();
    if (!g) return null;

    // 1. Wall line endpoints (priority so endpoints are easy to grab)
    const walls = g.wallSegments || [];
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (Math.hypot(pt.x - w.x1, pt.y - w.y1) <= 11) return { kind: 'wallEnd', index: i, end: 1 };
      if (Math.hypot(pt.x - w.x2, pt.y - w.y2) <= 11) return { kind: 'wallEnd', index: i, end: 2 };
    }

    // 2. Pop Bumpers
    const pops = g.popBumpers || [];
    for (let i = pops.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - pops[i].x, pt.y - pops[i].y) <= pops[i].r + 4) {
        return { kind: 'popBumper', index: i };
      }
    }

    // 3. Drop Targets
    const drops = g.dropTargets || [];
    for (let i = drops.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - drops[i].x, pt.y - drops[i].y) <= drops[i].r + 5) {
        return { kind: 'dropTarget', index: i };
      }
    }

    // 4. Kickout Saucer & Spinner
    if (g.saucer && Math.hypot(pt.x - g.saucer.x, pt.y - g.saucer.y) <= g.saucer.r + 5) {
      return { kind: 'saucer', index: 0 };
    }
    if (g.spinner && Math.hypot(pt.x - g.spinner.x, pt.y - g.spinner.y) <= 18) {
      return { kind: 'spinner', index: 0 };
    }

    // 5. Rollover Lanes & Outlanes
    const lanes = g.rolloverLanes || [];
    for (let i = lanes.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - lanes[i].x, pt.y - lanes[i].y) <= lanes[i].r + 4) {
        return { kind: 'rolloverLane', index: i };
      }
    }
    const ols = g.outlanes || [];
    for (let i = ols.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - ols[i].x, pt.y - ols[i].y) <= ols[i].r + 4) {
        return { kind: 'outlane', index: i };
      }
    }

    // 6. Star Targets
    const stars = g.starTargets || [];
    for (let i = stars.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - stars[i].x, pt.y - stars[i].y) <= stars[i].r + 4) {
        return { kind: 'starTarget', index: i };
      }
    }

    // 7. Rubber Posts / Pins
    const posts = g.posts || [];
    for (let i = posts.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - posts[i].x, pt.y - posts[i].y) <= Math.max(10, posts[i].r + 4)) {
        return { kind: 'post', index: i };
      }
    }

    // 8. Wall Segment Mid-Bodies (for selecting or deleting a line)
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8) {
        return { kind: 'wallLine', index: i };
      }
    }

    return null;
  }

  function clampPlayfield(x, y) {
    const g = getGeom();
    return {
      x: Math.round(Math.max(22, Math.min((g?.LANE_X || 412) - 4, x))),
      y: Math.round(Math.max(26, Math.min(716, y)))
    };
  }

  function setTool(tool) {
    activeTool = tool;
    lineStart = null;
    document.querySelectorAll('.editor-tool-btn').forEach(btn => {
      const isAct = btn.dataset.tool === tool;
      btn.classList.toggle('ring-2', isAct);
      btn.classList.toggle('ring-amber-300', isAct);
      btn.classList.toggle('bg-amber-500', isAct);
      btn.classList.toggle('text-stone-950', isAct);
    });
    const labels = {
      move: 'MOVE MODE: Drag any Pin, Bumper, Target, or Wall Endpoint.',
      addRedPin: 'ADD RED PIN: Click anywhere on the playfield to place a red rebound bumper.',
      addYellowPin: 'ADD YELLOW PIN: Click anywhere on the playfield to place a yellow guide pin.',
      addPop: 'ADD POP BUMPER: Click playfield to place an active 100-PT Pop Bumper.',
      addLine: 'DRAW GUIDE LINE: Click start point, then click end point.',
      delete: 'DELETE MODE: Click any Pin, Pop Bumper, Drop Target, or Guide Line to remove it.',
      dropBall: 'LIVE TEST DROP: Click playfield to drop a steel ball and test your edits!'
    };
    backglass.setStatus(`EDITOR — ${labels[tool] || ''}`);
  }

  function onPointerDown(pt) {
    pointerPt = pt;
    const g = getGeom();
    if (!g) return;
    const clamped = clampPlayfield(pt.x, pt.y);

    if (activeTool === 'dropBall') {
      if (physics.dropLiveTestBallAt) {
        physics.dropLiveTestBallAt(clamped.x, clamped.y);
      }
      return;
    }

    if (activeTool === 'addRedPin' || activeTool === 'addYellowPin') {
      if (!g.posts) g.posts = [];
      g.posts.push({
        x: clamped.x,
        y: clamped.y,
        r: activeTool === 'addRedPin' ? 7.8 : 5.6,
        color: activeTool === 'addRedPin' ? 'red' : 'yellow'
      });
      selected = { kind: 'post', index: g.posts.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus(`ADDED ${activeTool === 'addRedPin' ? 'RED' : 'YELLOW'} PIN AT (${clamped.x}, ${clamped.y}).`);
      return;
    }

    if (activeTool === 'addPop') {
      if (!g.popBumpers) g.popBumpers = [];
      g.popBumpers.push({
        id: `pb_custom_${Date.now()}`,
        x: clamped.x,
        y: clamped.y,
        r: 20,
        color: '#e62e24',
        cap: '#fff5c2',
        points: 100
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus(`ADDED POP BUMPER AT (${clamped.x}, ${clamped.y}).`);
      return;
    }

    if (activeTool === 'addLine') {
      if (!lineStart) {
        lineStart = { x: clamped.x, y: clamped.y };
        audio.playRelayClick(1.1);
        backglass.setStatus(`LINE START (${clamped.x}, ${clamped.y}) — CLICK END POINT.`);
      } else {
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: lineStart.x, y1: lineStart.y, x2: clamped.x, y2: clamped.y });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        lineStart = null;
        audio.playRelayClick(1.3);
        syncLiveTable();
        backglass.setStatus(`ADDED GUIDE WALL LINE! DRAG ENDPOINTS IN MOVE MODE TO FINE-TUNE.`);
      }
      return;
    }

    const hit = hitTest(pt);

    if (activeTool === 'delete') {
      if (!hit) return;
      if (hit.kind === 'post') g.posts.splice(hit.index, 1);
      else if (hit.kind === 'popBumper') g.popBumpers.splice(hit.index, 1);
      else if (hit.kind === 'dropTarget') g.dropTargets.splice(hit.index, 1);
      else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);
      else {
        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');
        return;
      }
      selected = null;
      audio.playRelayClick(0.8);
      syncLiveTable();
      backglass.setStatus('REMOVED ELEMENT FROM PLAYFIELD (CLICK SAVE TO PERSIST).');
      return;
    }

    // Default: MOVE / SELECT
    selected = hit;
    if (!hit) return;

    if (hit.kind === 'wallLine') {
      const w = g.wallSegments[hit.index];
      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };
    } else {
      dragging = { ...hit };
    }
    audio.playRelayClick(1.05);
  }

  function onPointerMove(pt) {
    pointerPt = pt;
    if (!dragging) return;
    const g = getGeom();
    if (!g) return;
    const c = clampPlayfield(pt.x, pt.y);

    if (dragging.kind === 'post') {
      g.posts[dragging.index].x = c.x;
      g.posts[dragging.index].y = c.y;
    } else if (dragging.kind === 'popBumper') {
      g.popBumpers[dragging.index].x = c.x;
      g.popBumpers[dragging.index].y = c.y;
    } else if (dragging.kind === 'dropTarget') {
      g.dropTargets[dragging.index].x = c.x;
      g.dropTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'saucer' && g.saucer) {
      g.saucer.x = c.x;
      g.saucer.y = c.y;
    } else if (dragging.kind === 'spinner' && g.spinner) {
      g.spinner.x = c.x;
      g.spinner.y = c.y;
    } else if (dragging.kind === 'rolloverLane') {
      g.rolloverLanes[dragging.index].x = c.x;
      g.rolloverLanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'outlane') {
      g.outlanes[dragging.index].x = c.x;
      g.outlanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'starTarget') {
      g.starTargets[dragging.index].x = c.x;
      g.starTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      if (dragging.end === 1) { w.x1 = c.x; w.y1 = c.y; }
      else { w.x2 = c.x; w.y2 = c.y; }
    } else if (dragging.kind === 'wallLine') {
      const w = g.wallSegments[dragging.index];
      const dx = Math.round(pt.x - dragging.startX);
      const dy = Math.round(pt.y - dragging.startY);
      w.x1 = dragging.orig.x1 + dx;
      w.y1 = dragging.orig.y1 + dy;
      w.x2 = dragging.orig.x2 + dx;
      w.y2 = dragging.orig.y2 + dy;
    }

    syncLiveTable();
  }

  function onPointerUp() {
    if (dragging) {
      dragging = null;
      backglass.setStatus('POSITION UPDATED — TEST WITH 🎱 DROP BALL OR CLICK 💾 SAVE!');
    }
  }

  // Render live visual editor grid, wall endpoints, selection rings & line preview
  function drawOverlay(ctx, g) {
    ctx.save();

    // Subtle alignment grid dots
    ctx.fillStyle = 'rgba(255, 245, 200, 0.14)';
    for (let x = 34; x < g.LANE_X - 6; x += 20) {
      for (let y = 40; y < 700; y += 20) {
        ctx.fillRect(x - 0.8, y - 0.8, 1.6, 1.6);
      }
    }

    // Wall segment draggable endpoint handles
    for (let i = 0; i < (g.wallSegments || []).length; i++) {
      const w = g.wallSegments[i];
      const isSel = selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        ctx.lineTo(w.x2, w.y2);
        ctx.stroke();
      }
      for (const [ex, ey] of [[w.x1, w.y1], [w.x2, w.y2]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ffcf54';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(ex, ey, 4.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // Highlight selected part with glowing cyan ring
    if (selected && selected.kind !== 'wallLine' && selected.kind !== 'wallEnd') {
      let sx = null, sy = null, sr = 14;
      if (selected.kind === 'post' && g.posts[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.posts[selected.index]);
      } else if (selected.kind === 'popBumper' && g.popBumpers[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.popBumpers[selected.index]);
      } else if (selected.kind === 'dropTarget' && g.dropTargets[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.dropTargets[selected.index]);
      } else if (selected.kind === 'saucer' && g.saucer) {
        ({ x: sx, y: sy, r: sr } = g.saucer);
      } else if (selected.kind === 'spinner' && g.spinner) {
        sx = g.spinner.x; sy = g.spinner.y; sr = 16;
      } else if (selected.kind === 'rolloverLane' && g.rolloverLanes[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.rolloverLanes[selected.index]);
      } else if (selected.kind === 'outlane' && g.outlanes[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.outlanes[selected.index]);
      } else if (selected.kind === 'starTarget' && g.starTargets[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.starTargets[selected.index]);
      }
      if (sx !== null) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 2.6;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.arc(sx, sy, sr + 6, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }

    // Live preview when drawing a new wall segment
    if (activeTool === 'addLine' && lineStart && pointerPt.x > 0) {
      const c = clampPlayfield(pointerPt.x, pointerPt.y);
      ctx.strokeStyle = '#42e87a';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(lineStart.x, lineStart.y);
      ctx.lineTo(c.x, c.y);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Top Editor Mode Banner
    ctx.fillStyle = 'rgba(12, 22, 34, 0.90)';
    ctx.strokeStyle = '#38e8ff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(38, 8, 352, 26, 6);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#8ef4ff';
    ctx.font = 'bold 11px Oswald, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(
      `TABLE EDITOR (${activeTool.toUpperCase()}) — ${storageMode === 'sqlite' ? 'SQLITE PERSISTENT' : 'LOCAL STORAGE'}`,
      214,
      21
    );

    ctx.restore();
  }

  // =========================================================================
  // SQLITE API PERSISTENCE (+ graceful localStorage fallback)
  // =========================================================================
  async function loadSavedTables() {
    let savedList = [];
    try {
      const res = await fetch('/api/tables', { cache: 'no-store' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data.ok && Array.isArray(data.tables)) {
        savedList = data.tables;
        storageMode = 'sqlite';
      }
    } catch (_) {
      storageMode = 'local';
      try {
        savedList = JSON.parse(localStorage.getItem('bingoPinballCustomTables') || '[]');
      } catch (__) {
        savedList = [];
      }
    }

    for (const item of savedList) {
      const existing = tables.find(t => t.id === item.id);
      if (existing) {
        existing.geometry = deepClone(item.geometry);
        existing.isModified = true;
      } else {
        const base = tables.find(t => t.id === item.baseTableId) || tables[0];
        if (!base) continue;
        const cloned = deepClone(base);
        cloned.id = item.id;
        cloned.baseTableId = item.baseTableId;
        cloned.name = item.name || 'CUSTOM TABLE';
        cloned.manufacturer = 'CUSTOM (SQLITE)';
        cloned.description = item.description || `Custom layout based on ${base.name}.`;
        cloned.geometry = deepClone(item.geometry);
        cloned.isCustom = true;
        tables.push(cloned);
      }
    }
  }

  async function saveTableRecord({ id, baseTableId, name, description, geometry }) {
    const payload = { id, baseTableId, name, description, geometry };
    try {
      const res = await fetch('/api/tables', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data.ok) {
        storageMode = 'sqlite';
        return { ok: true, mode: 'sqlite' };
      }
      throw new Error(data.error || 'Save failed');
    } catch (_) {
      storageMode = 'local';
      try {
        const list = JSON.parse(localStorage.getItem('bingoPinballCustomTables') || '[]');
        const idx = list.findIndex(x => x.id === id);
        if (idx >= 0) list[idx] = payload;
        else list.push(payload);
        localStorage.setItem('bingoPinballCustomTables', JSON.stringify(list));
        return { ok: true, mode: 'local' };
      } catch (err) {
        return { ok: false, error: String(err) };
      }
    }
  }

  async function deleteTableRecord(id) {
    try {
      const res = await fetch(`/api/tables/${encodeURIComponent(id)}`, { method: 'DELETE' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return true;
    } catch (_) {
      try {
        const list = JSON.parse(localStorage.getItem('bingoPinballCustomTables') || '[]');
        localStorage.setItem('bingoPinballCustomTables', JSON.stringify(list.filter(x => x.id !== id)));
        return true;
      } catch (__) {
        return false;
      }
    }
  }

  async function handleSaveCurrent() {
    const t = getActiveTable();
    if (!t) return;
    const res = await saveTableRecord({
      id: t.id,
      baseTableId: t.baseTableId || t.id,
      name: t.name,
      description: t.description,
      geometry: deepClone(t.geometry)
    });
    if (res.ok) {
      t.isModified = true;
      audio.playWinChime();
      backglass.setStatus(`SAVED "${t.name}" TO ${res.mode === 'sqlite' ? 'SQLITE (/data/pinball.db)' : 'BROWSER STORAGE'}!`);
    } else {
      backglass.setStatus(`SAVE ERROR: ${res.error}`);
    }
  }

  async function handleSaveAsNew(newName) {
    const clean = (newName || '').trim().toUpperCase().slice(0, 36);
    if (!clean) return;
    const src = getActiveTable();
    if (!src) return;
    const slug = clean.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'custom';
    const newId = `custom-${slug}-${Date.now().toString(36)}`;
    const baseId = src.baseTableId || src.id;
    const geomClone = deepClone(src.geometry);

    const res = await saveTableRecord({
      id: newId,
      baseTableId: baseId,
      name: clean,
      description: `Custom table based on ${src.name} (saved in SQLite).`,
      geometry: geomClone
    });

    if (res.ok) {
      const newTable = deepClone(src);
      newTable.id = newId;
      newTable.baseTableId = baseId;
      newTable.name = clean;
      newTable.manufacturer = 'CUSTOM (SQLITE)';
      newTable.description = `Custom table based on ${src.name} (saved in SQLite).`;
      newTable.geometry = geomClone;
      newTable.isCustom = true;
      tables.push(newTable);
      audio.playWinChime();
      onSelectTable(newId);
      backglass.setStatus(`CREATED & SAVED "${clean}" IN SQLITE! FIND IT ANYTIME IN TABLES.`);
    }
  }

  async function handleResetCurrent() {
    const t = getActiveTable();
    if (!t) return;
    await deleteTableRecord(t.id);

    if (builtInIds.has(t.id)) {
      t.geometry = deepClone(factoryGeometries.get(t.id));
      t.isModified = false;
      onReloadTable();
      audio.playRelayClick(0.9);
      backglass.setStatus(`RESET "${t.name}" TO FACTORY DEFAULT LAYOUT!`);
    } else {
      const idx = tables.findIndex(x => x.id === t.id);
      if (idx >= 0) tables.splice(idx, 1);
      audio.playRelayClick(0.8);
      onSelectTable(tables[0].id);
      backglass.setStatus(`DELETED CUSTOM TABLE "${t.name}" FROM SQLITE.`);
    }
  }

  function setEditMode(enabled) {
    state.editMode = Boolean(enabled);
    if (state.editMode && state.testMode) {
      state.testMode = false;
      state.heldBall = false;
    }
    selected = null;
    dragging = null;
    lineStart = null;

    const toolbar = document.getElementById('editorToolbar');
    if (toolbar) {
      toolbar.classList.toggle('hidden', !state.editMode);
      toolbar.classList.toggle('flex', state.editMode);
    }
    const btnEdit = document.getElementById('btnEditMode');
    if (btnEdit) {
      btnEdit.textContent = state.editMode ? '🛠️ EDITING' : '🛠️ EDIT';
      btnEdit.className = state.editMode
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-cyan-300 to-sky-500 text-stone-950 font-oswald font-bold text-[11px] border border-cyan-100 shadow ring-2 ring-cyan-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }

    if (state.editMode) {
      setTool('move');
    } else {
      backglass.setStatus('EXITED TABLE EDITOR — NORMAL PLAY RESUMED.');
    }
    backglass.updateUI();
  }

  function bindToolbarUI() {
    const btnEdit = document.getElementById('btnEditMode');
    if (btnEdit) {
      btnEdit.addEventListener('click', () => {
        audio.ensureContext();
        setEditMode(!state.editMode);
      });
    }

    document.querySelectorAll('.editor-tool-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        audio.ensureContext();
        setTool(btn.dataset.tool);
      });
    });

    const btnSave = document.getElementById('btnEditorSave');
    if (btnSave) btnSave.addEventListener('click', () => handleSaveCurrent());

    const btnSaveAs = document.getElementById('btnEditorSaveAs');
    if (btnSaveAs) {
      btnSaveAs.addEventListener('click', () => {
        const input = document.getElementById('saveTableNameInput');
        if (input) input.value = `${getActiveTable()?.name || 'CUSTOM'} MOD`;
        backglass.openModal('saveTableModal');
        if (input) setTimeout(() => input.focus(), 50);
      });
    }

    const btnReset = document.getElementById('btnEditorReset');
    if (btnReset) btnReset.addEventListener('click', () => handleResetCurrent());

    const btnConfirmSaveAs = document.getElementById('confirmSaveTableBtn');
    if (btnConfirmSaveAs) {
      btnConfirmSaveAs.addEventListener('click', () => {
        const input = document.getElementById('saveTableNameInput');
        const val = input ? input.value : '';
        if (val.trim()) {
          backglass.closeModal('saveTableModal');
          handleSaveAsNew(val);
        }
      });
    }
    const btnCloseSaveAs = document.getElementById('closeSaveTableBtn');
    if (btnCloseSaveAs) btnCloseSaveAs.addEventListener('click', () => backglass.closeModal('saveTableModal'));
    const btnCancelSaveAs = document.getElementById('cancelSaveTableBtn');
    if (btnCancelSaveAs) btnCancelSaveAs.addEventListener('click', () => backglass.closeModal('saveTableModal'));
  }

  // Expose lightweight global hooks for renderer & input modules
  window.__tableEditorDraw = (ctx, g) => drawOverlay(ctx, g);
  window.__tableEditorInput = {
    onDown: onPointerDown,
    onMove: onPointerMove,
    onUp: onPointerUp
  };

  bindToolbarUI();

  return {
    loadSavedTables,
    setEditMode
  };
}
"""


# =============================================================================
# 4. PATCH INDEX.HTML (Add 🛠️ EDIT button, Editor Toolbar & Save-As Modal)
# =============================================================================
EDITOR_TOOLBAR_HTML = r"""
      <!-- Visual Table Editor Toolbar (Shown when 🛠️ EDIT is active) -->
      <div id="editorToolbar" class="hidden flex-wrap items-center justify-between gap-1.5 rounded-xl bg-slate-950/95 border-2 border-cyan-400/80 p-1.5 shadow-lg shrink-0">
        <div class="flex flex-wrap items-center gap-1">
          <button data-tool="move" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-amber-100 border border-slate-600">✋ MOVE</button>
          <button data-tool="addRedPin" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-rose-300 border border-slate-600">🔴 +RED</button>
          <button data-tool="addYellowPin" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-amber-300 border border-slate-600">🟡 +YEL</button>
          <button data-tool="addPop" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-orange-300 border border-slate-600">💥 +POP</button>
          <button data-tool="addLine" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-cyan-200 border border-slate-600">📏 +LINE</button>
          <button data-tool="delete" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-red-300 border border-slate-600">🗑️ DEL</button>
          <button data-tool="dropBall" class="editor-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-slate-800 text-emerald-300 border border-slate-600">🎱 TEST BALL</button>
        </div>
        <div class="flex items-center gap-1">
          <button id="btnEditorSave" class="px-2.5 py-1 rounded text-[11px] font-oswald font-bold bg-emerald-500 hover:bg-emerald-400 text-stone-950 border border-emerald-200">💾 SAVE</button>
          <button id="btnEditorSaveAs" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-amber-400 hover:bg-amber-300 text-stone-950 border border-amber-100">SAVE AS</button>
          <button id="btnEditorReset" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-red-700 hover:bg-red-600 text-white border border-red-400">↺ RESET</button>
        </div>
      </div>
"""

SAVE_TABLE_MODAL_HTML = r"""
  <!-- MODAL 4: SAVE CUSTOM TABLE TO SQLITE -->
  <div id="saveTableModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-sm rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-cyan-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-cyan-500/40 pb-3 mb-4">
        <h2 class="font-oswald text-xl tracking-wider text-cyan-300">💾 SAVE CUSTOM TABLE</h2>
        <button id="closeSaveTableBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 font-bold text-sm">✕</button>
      </div>
      <p class="text-xs text-stone-300 mb-3">Give your custom pinball layout a name. It will be stored in persistent SQLite (<code>/data/pinball.db</code>) and appear in <strong>TABLES</strong> on all devices.</p>
      <input id="saveTableNameInput" type="text" maxlength="36" placeholder="e.g. ROYAL TIGER PRO"
        class="w-full rounded-lg bg-stone-950 border border-amber-400/70 px-3 py-2 text-sm font-oswald tracking-wider text-amber-100 focus:outline-none focus:border-cyan-300" />
      <div class="mt-4 flex justify-end gap-2">
        <button id="cancelSaveTableBtn" class="px-3 py-1.5 rounded bg-stone-800 hover:bg-stone-700 text-xs font-oswald text-stone-200">CANCEL</button>
        <button id="confirmSaveTableBtn" class="retro-btn px-4 py-1.5 text-xs bg-gradient-to-b from-emerald-400 to-emerald-600 text-stone-950 border border-emerald-200">SAVE TO SQLITE</button>
      </div>
    </div>
  </div>
"""


def patch_index_html() -> None:
    p = WWW_DIR / "index.html"
    html = read_text(p)

    # Bump version to v3.0.0
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.0.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.0.0", html)

    # Add 🛠️ EDIT button next to 🔧 TEST
    if 'id="btnEditMode"' not in html:
        edit_btn = (
            '          <button id="btnEditMode" title="Visual Table Editor (Move Pins, Bumpers & Lines + Save to SQLite)"\n'
            '            class="px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px">\n'
            '            🛠️ EDIT\n'
            '          </button>\n'
        )
        html = html.replace('          <button id="btnTestMode"', edit_btn + '          <button id="btnTestMode"', 1)

    # Insert Editor Toolbar right above flipperBar
    if 'id="editorToolbar"' not in html:
        html = html.replace('      <!-- Dedicated Flipper Bar', EDITOR_TOOLBAR_HTML.lstrip("\n") + '\n      <!-- Dedicated Flipper Bar', 1)

    # Insert Save Table Modal before main.js script tag
    if 'id="saveTableModal"' not in html:
        html = html.replace('  <script type="module" src="./js/main.js', SAVE_TABLE_MODAL_HTML.lstrip("\n") + '\n  <script type="module" src="./js/main.js', 1)

    write_file(p, html)


# =============================================================================
# 5. PATCH PHYSICS.JS (Expose reloadGeometry without losing active ball)
# =============================================================================
def patch_physics_js() -> None:
    p = WWW_DIR / "js/engine/physics.js"
    code = read_text(p)

    if "function reloadGeometry" not in code:
        reload_fn = r"""
  // Live-sync edited geometry from the Visual Table Editor without resetting active ball
  function reloadGeometry(nextTable) {
    table = nextTable;
    const g = table.geometry;
    posts.length = 0;
    wallSegments.length = 0;
    popBumpers.length = 0;
    dropTargets.length = 0;
    rolloverLanes.length = 0;
    outlanes.length = 0;
    starTargets.length = 0;

    for (const p of (g.posts || [])) posts.push({ ...p });
    for (const seg of (g.wallSegments || [])) wallSegments.push({ ...seg });
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });
    for (const st of (g.starTargets || [])) starTargets.push({ ...st, flash: 0, cooldown: 0 });
    if (g.saucer) saucer = { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 };
    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };
  }
"""
        code = code.replace("  function resetBalls() {", reload_fn + "\n  function resetBalls() {", 1)
        code = code.replace("loadTable,", "loadTable,\n    reloadGeometry,", 1)

    write_file(p, code)


# =============================================================================
# 6. PATCH RENDERER.JS (Expose rebuildStatic + draw editor overlay)
# =============================================================================
def patch_renderer_js() -> None:
    p = WWW_DIR / "js/engine/renderer.js"
    code = read_text(p)

    if "window.__tableEditorDraw" not in code:
        overlay_hook = """
    if (state.editMode && typeof window.__tableEditorDraw === 'function') {
      window.__tableEditorDraw(ctx, g, nowMs);
    }

    ctx.restore();
  }"""
        code = code.replace("\n    ctx.restore();\n  }\n\n  return {", "\n" + overlay_hook + "\n\n  return {", 1)

    if "rebuildStatic:" not in code:
        code = code.replace("loadTable,\n    resize,", "loadTable,\n    rebuildStatic: buildStaticCache,\n    resize,", 1)

    write_file(p, code)


# =============================================================================
# 7. PATCH INPUT.JS (Route pointer events to Visual Table Editor when active)
# =============================================================================
def patch_input_js() -> None:
    p = WWW_DIR / "js/engine/input.js"
    code = read_text(p)

    if "window.__tableEditorInput" not in code:
        code = code.replace(
            "  canvas.addEventListener('pointerdown', (e) => {\n    audio.ensureContext();\n    const pt = getLogicalPointer(e);",
            "  canvas.addEventListener('pointerdown', (e) => {\n    audio.ensureContext();\n    const pt = getLogicalPointer(e);\n\n    if (state.editMode && window.__tableEditorInput) {\n      window.__tableEditorInput.onDown(pt, e);\n      canvas.setPointerCapture(e.pointerId);\n      return;\n    }",
            1,
        )
        code = code.replace(
            "  canvas.addEventListener('pointermove', (e) => {\n    const pt = getLogicalPointer(e);",
            "  canvas.addEventListener('pointermove', (e) => {\n    const pt = getLogicalPointer(e);\n    if (state.editMode && window.__tableEditorInput) {\n      window.__tableEditorInput.onMove(pt, e);\n      canvas.style.cursor = 'crosshair';\n      return;\n    }",
            1,
        )
        code = code.replace(
            "  const endDrag = () => {",
            "  const endDrag = () => {\n    if (state.editMode && window.__tableEditorInput) {\n      window.__tableEditorInput.onUp();\n    }",
            1,
        )

    write_file(p, code)


# =============================================================================
# 8. PATCH MAIN.JS (Initialize Table Editor & Load SQLite Tables on Boot)
# =============================================================================
def patch_main_js() -> None:
    p = WWW_DIR / "js/main.js"
    code = read_text(p)

    if "createTableEditor" not in code:
        code = code.replace(
            "import { initTableSelector } from './ui/tableSelector.js';",
            "import { initTableSelector } from './ui/tableSelector.js';\nimport { createTableEditor } from './ui/tableEditor.js';",
            1,
        )

        editor_init = """
const tableEditor = createTableEditor({
  state,
  tables: TABLES,
  getActiveTable: () => activeTable,
  audio,
  physics,
  renderer,
  backglass,
  onReloadTable: () => loadActiveTable(activeTable.id),
  onSelectTable: (id) => loadActiveTable(id)
});
"""
        code = code.replace(
            "initTableSelector({",
            editor_init + "\ninitTableSelector({",
            1,
        )

        # Load SQLite custom tables asynchronously on boot before loading active table
        code = code.replace(
            "function boot() {\n  backglass.initCreditWheels();\n  backglass.applyInclination(state.inclinationDeg);\n  backglass.applyLeftRubber(Math.round(state.leftArchRubber * 100));\n  loadActiveTable(activeTable.id);",
            "async function boot() {\n  backglass.initCreditWheels();\n  backglass.applyInclination(state.inclinationDeg);\n  backglass.applyLeftRubber(Math.round(state.leftArchRubber * 100));\n  await tableEditor.loadSavedTables();\n  loadActiveTable(activeTable.id);",
            1,
        )

    write_file(p, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.0.0 — Visual Table Editor + Persistent SQLite Backend...")
    (PROJECT_DIR / "data").mkdir(parents=True, exist_ok=True)
    write_file(PROJECT_DIR / "server.py", SERVER_PY)
    write_file(PROJECT_DIR / "Dockerfile", DOCKERFILE)
    write_file(PROJECT_DIR / "docker-compose.yml", DOCKER_COMPOSE_YML)
    write_file(WWW_DIR / "js/ui/tableEditor.js", TABLE_EDITOR_JS)

    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_input_js()
    patch_main_js()

    print("\n✅ Updated to v3.0.0! Next steps:")
    print('  1. ./Deploy.sh push "v3.0.0: Visual Table Editor + Persistent SQLite backend"')
    print("  2. In Dockhand, add this volume mount to your bingo-pinball stack so SQLite survives TOS & image upgrades:")
    print("       volumes:")
    print("         - /Volume1/MNPpc/BingoPinball/data:/data")


if __name__ == "__main__":
    main()