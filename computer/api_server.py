#!/usr/bin/env python3
"""
Sensor API Server
==================
A lightweight HTTP server that reads from sensor_data.db (SQLite) and
serves the data as JSON to the HTML visualizer.

Also serves the sensor_visualizer.html file itself, so you only need
to run this one script — no separate web server needed.

Requirements:
    (only standard library — no pip installs needed)

Usage:
    python3 api_server.py
    Then open: http://localhost:8080 in internet browser at your computer.
"""

import json
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


# ─────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────
DB_FILE      = "sensor_data.db"
HTML_FILE    = "sensor_visualizer.html"
HOST         = "127.0.0.1"
PORT         = 8080
HISTORY_LIMIT = 200    # max points returned by /api/data


# ─────────────────────────────────────────────
#  DATABASE QUERIES
# ─────────────────────────────────────────────
def get_data() -> dict:
    """Read the latest reading and recent history from the SQLite DB."""
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row

        # Latest single reading
        latest_row = conn.execute(
            "SELECT x, y, timestamp FROM readings ORDER BY id DESC LIMIT 1"
        ).fetchone()

        # Recent history
        history_rows = conn.execute(
            "SELECT x, y, timestamp FROM readings ORDER BY id DESC LIMIT ?",
            (HISTORY_LIMIT,)
        ).fetchall()

        conn.close()

        if latest_row is None:
            return {"latest": None, "history": [], "count": 0}

        latest = {"x": latest_row["x"], "y": latest_row["y"],
                  "timestamp": latest_row["timestamp"]}

        # history comes back newest-first from the query; reverse for chronological order
        history = [
            {"x": r["x"], "y": r["y"], "timestamp": r["timestamp"]}
            for r in reversed(history_rows)
        ]

        # Total row count (for the stats panel)
        conn2 = sqlite3.connect(DB_FILE)
        total = conn2.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
        conn2.close()

        return {"latest": latest, "history": history, "count": total}

    except Exception as e:
        return {"error": str(e), "latest": None, "history": [], "count": 0}


# ─────────────────────────────────────────────
#  HTTP HANDLER
# ─────────────────────────────────────────────
class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Suppress per-request console spam; only print errors
        if int(args[1]) >= 400:
            super().log_message(format, *args)

    def do_GET(self):
        path = self.path.split("?")[0]   # strip query string

        if path in ("/", "/index.html", "/sensor_visualizer.html"):
            self._serve_file(HTML_FILE, "text/html")

        elif path == "/api/data":
            data = get_data()
            body = json.dumps(data).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type",  "application/json")
            self.send_header("Content-Length", len(body))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_error(404, "Not found")

    def _serve_file(self, filename: str, content_type: str):
        p = Path(filename)
        if not p.exists():
            self.send_error(404, f"{filename} not found in current directory")
            return
        body = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type",  content_type)
        self.send_header("Content-Length", len(body))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    if not Path(HTML_FILE).exists():
        print(f"[WARN] {HTML_FILE} not found in current directory — / will return 404")
    if not Path(DB_FILE).exists():
        print(f"[INFO] {DB_FILE} not found yet — waiting for mqtt_receiver.py to create it")

    server = HTTPServer((HOST, PORT), Handler)
    print(f"[HTTP] Serving on http://localhost:{PORT}")
    print(f"[HTTP] API endpoint: http://localhost:{PORT}/api/data")
    print("[HTTP] Press Ctrl+C to stop\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[HTTP] Stopped.")


if __name__ == "__main__":
    main()
