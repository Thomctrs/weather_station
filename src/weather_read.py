import sqlite3
import time
from datetime import datetime
import os

USE_MOCK = os.environ.get("USE_MOCK", "1") == "1"

if USE_MOCK:
    import mock_bme280 as bme280
    bus = None
else:
    import smbus2
    import bme280
    bus = smbus2.SMBus(1)

ADDRESS = 0x76  # ou 0x77, à vérifier avec i2cdetect sur la vraie Pi
DB_PATH = "weather.db"

if not USE_MOCK:
    calibration_params = bme280.load_calibration_params(bus, ADDRESS)
else:
    calibration_params = None

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            ts TEXT PRIMARY KEY,
            temperature REAL,
            humidity REAL,
            pressure REAL
        )
    """)
    conn.commit()
    conn.close()

def read_and_store():
    data = bme280.sample(bus, ADDRESS, calibration_params)
    ts = datetime.now().isoformat(timespec="seconds")
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO readings VALUES (?, ?, ?, ?)",
        (ts, data.temperature, data.humidity, data.pressure)
    )
    conn.commit()
    conn.close()
    print(f"{ts} | {data.temperature:.1f}°C | {data.humidity:.1f}% | {data.pressure:.0f}hPa")
    return data

if __name__ == "__main__":
    init_db()
    while True:
        read_and_store()
        time.sleep(60)
