#!/usr/bin/env python3
"""
MQTT Data Receiver  (SQLite edition)
=====================================
Subscribes to the MQTT broker, receives XY coordinate data published
by the RPi sensor script, and stores every reading in a SQLite database.

The companion api_server.py serves this data to the HTML visualizer.

Requirements:
    pip install paho-mqtt
    (sqlite3 is part of Python's standard library — no extra install needed)

Usage:
    python3 mqtt_receiver.py
"""

import json
import time
import signal
import sys
import sqlite3
import paho.mqtt.client as mqtt


# ─────────────────────────────────────────────
#  CONFIGURATION  ← match these with the publisher script
# ─────────────────────────────────────────────
BROKER_HOST = "10.111.34.203"       # same broker the RPi publishes to
BROKER_PORT = 1883
TOPIC       = "sensor/xy"       # same topic the RPi publishes to

DB_FILE     = "sensor_data.db"  # SQLite database file
MAX_ROWS    = 10_000            # keep only the most recent N rows in the DB


# ─────────────────────────────────────────────
#  DATABASE SETUP
# ─────────────────────────────────────────────
def init_db(conn: sqlite3.Connection):
    """Create the readings table if it does not exist yet."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            x         REAL    NOT NULL,
            y         REAL    NOT NULL,
            timestamp REAL    NOT NULL
        )
    """)
    conn.commit()


def insert_reading(conn: sqlite3.Connection, x: float, y: float, ts: float):
    """Insert one reading and prune old rows to stay within MAX_ROWS."""
    conn.execute(
        "INSERT INTO readings (x, y, timestamp) VALUES (?, ?, ?)",
        (x, y, ts)
    )
    # Delete oldest rows that exceed MAX_ROWS
    conn.execute("""
        DELETE FROM readings
        WHERE id NOT IN (
            SELECT id FROM readings ORDER BY id DESC LIMIT ?
        )
    """, (MAX_ROWS,))
    conn.commit()


def count_rows(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT COUNT(*) FROM readings").fetchone()
    return row[0] if row else 0


# ─────────────────────────────────────────────
#  MQTT CALLBACKS
# ─────────────────────────────────────────────
def make_on_message(conn: sqlite3.Connection):
    def on_message(client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))

            x  = float(payload["x"])
            y  = float(payload["y"])
            ts = float(payload.get("timestamp", time.time()))

            insert_reading(conn, x, y, ts)
            n = count_rows(conn)
            print(f"[DATA] x={x:8.3f}  y={y:8.3f}  (rows in DB: {n})")

        except (KeyError, ValueError, json.JSONDecodeError) as e:
            print(f"[WARN] Could not parse message: {e}  raw={msg.payload}")

    return on_message


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print(f"[MQTT] Connected to {BROKER_HOST}:{BROKER_PORT}")
        client.subscribe(TOPIC, qos=1)
        print(f"[MQTT] Subscribed to topic '{TOPIC}'")
    else:
        print(f"[MQTT] Connection failed, reason code: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties):
    print("[MQTT] Disconnected from broker")


# ─────────────────────────────────────────────
#  GRACEFUL SHUTDOWN
# ─────────────────────────────────────────────
def make_exit_handler(conn: sqlite3.Connection):
    def handle_exit(sig, frame):
        print("\n[INFO] Closing database and exiting …")
        conn.close()
        sys.exit(0)
    return handle_exit


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    init_db(conn)
    print(f"[DB]   Opened {DB_FILE}  (existing rows: {count_rows(conn)})")

    signal.signal(signal.SIGINT,  make_exit_handler(conn))
    signal.signal(signal.SIGTERM, make_exit_handler(conn))

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = make_on_message(conn)
    client.on_disconnect = on_disconnect

    print(f"[MQTT] Connecting to {BROKER_HOST}:{BROKER_PORT} …")
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)

    print("[INFO] Waiting for messages …  (Ctrl+C to stop)")
    client.loop_forever()


if __name__ == "__main__":
    main()
