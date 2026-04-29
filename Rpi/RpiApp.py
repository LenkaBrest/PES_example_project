#!/usr/bin/env python3
"""
MQTT Sensor Data Publisher - Example Script
============================================
This script simulates reading XY coordinate data from a sensor
and publishing it to an MQTT broker.

STUDENT TASK:
    Replace the `read_sensor()` function with your actual sensor reading code.
    You may also want to adjust the MQTT topic, broker address, and publish interval.

Requirements:
    pip install paho-mqtt
"""

import json
import time
import random
import math
import paho.mqtt.client as mqtt


# ─────────────────────────────────────────────
#  CONFIGURATION  ← adjust these as needed
# ─────────────────────────────────────────────
BROKER_HOST   = "10.111.34.203"   # MQTT broker address (you will get this by entering ifconfig/ipconfig in computer terminal)
BROKER_PORT   = 1883          # default MQTT port
TOPIC         = "sensor/xy"   # topic to publish data to
PUBLISH_EVERY = 1.0           # seconds between each publish


# ─────────────────────────────────────────────
#  SENSOR READING  ← students modify this
# ─────────────────────────────────────────────
def read_sensor() -> tuple[float, float]:
    """
    Read XY coordinates from the sensor.

    TODO (students): Replace the body of this function with code that reads
    real data from your sensor (e.g. serial port, GPIO, I2C, USB, etc.)
    and returns a tuple of (x, y) values.

    Returns:
        (x, y) - a tuple of two float values representing the coordinates
    """

    # ── SIMULATED DATA (remove this when using a real sensor) ──
    t = time.time()
    x = round(50.0 * math.sin(t * 0.5) + random.uniform(-1.0, 1.0), 3)
    y = round(50.0 * math.cos(t * 0.3) + random.uniform(-1.0, 1.0), 3)
    return x, y
    # ────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────
#  MQTT CALLBACKS
# ─────────────────────────────────────────────
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print(f"[MQTT] Connected to broker at {BROKER_HOST}:{BROKER_PORT}")
    else:
        print(f"[MQTT] Connection failed, reason code: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties):
    print("[MQTT] Disconnected from broker")


def on_publish(client, userdata, mid, reason_code, properties):
    print(f"[MQTT] Message delivered (mid={mid})")


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    # Create MQTT client
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect    = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish    = on_publish

    # Connect to broker
    print(f"[MQTT] Connecting to {BROKER_HOST}:{BROKER_PORT} ...")
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    client.loop_start()   # run network loop in background thread

    print(f"[INFO] Publishing to topic '{TOPIC}' every {PUBLISH_EVERY}s  (Ctrl+C to stop)\n")

    try:
        while True:
            # 1. Read sensor data
            x, y = read_sensor()

            # 2. Build a JSON payload
            payload = json.dumps({
                "x": x,
                "y": y,
                "timestamp": time.time()
            })

            # 3. Publish to MQTT broker
            result = client.publish(TOPIC, payload, qos=1)
            print(f"[DATA] x={x:8.3f}  y={y:8.3f}  →  topic='{TOPIC}'")

            # 4. Wait before next reading
            time.sleep(PUBLISH_EVERY)

    except KeyboardInterrupt:
        print("\n[INFO] Stopped by user.")

    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()