import sqlite3
import time
import os

USE_MOCK = os.environ.get("USE_MOCK", "1") == "1"

DB_PATH = "weather.db"

def get_last_reading():
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT temperature, humidity, pressure FROM readings ORDER BY ts DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return row

def format_message(row):
    if row is None:
        return "Pas de données"
    temp, hum, pres = row
    return f"{temp:.1f}C  {hum:.0f}%  {pres:.0f}hPa"

if USE_MOCK:
    def display(msg):
        print(f"[LED MATRIX] {msg}")
else:
    from luma.core.interface.serial import spi, noop
    from luma.led_matrix.device import max7219
    from luma.core.legacy import show_message
    from luma.core.legacy.font import proportional, CP437_FONT

    serial = spi(port=0, device=0, gpio=noop())
    device = max7219(serial, cascaded=4, block_orientation=-90, rotate=0)
    device.contrast(10)

    def display(msg):
        show_message(device, msg, fill="white",
                     font=proportional(CP437_FONT), scroll_delay=0.05)

if __name__ == "__main__":
    while True:
        row = get_last_reading()
        msg = format_message(row)
        display(msg)
        time.sleep(5)
