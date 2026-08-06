# Weather Station — Raspberry Pi 1

A lightweight weather station built on an original Raspberry Pi 1 (single-core ARM11). It reads temperature, humidity, and atmospheric pressure from a BME280 sensor, stores readings in a local SQLite database, and displays the latest values on a MAX7219 LED dot-matrix display.

The project is built with hardware constraints in mind: no heavy frameworks, no async complexity, minimal dependencies — just enough to run comfortably on a 256/512 MB, single-core board.

## Features

- Periodic sensor readings (temperature, humidity, pressure) via I2C
- Persistent local storage in SQLite
- Scrolling text display of the latest reading on an LED matrix via SPI
- Decoupled architecture: the reader and the display never talk to each other directly — they only share the database
- Mock sensor module so the whole pipeline can be developed and tested without any physical hardware

## Hardware

| Component | Interface | Purpose |
|---|---|---|
| Raspberry Pi 1 (Model A/B) | — | Host |
| BME280 sensor | I2C | Temperature / humidity / pressure |
| MAX7219 LED matrix (8x32, 4-in-1 cascaded) | SPI | Display |

### Wiring — BME280 (I2C)

| BME280 pin | Raspberry Pi pin |
|---|---|
| VIN | Pin 1 (3.3V) |
| GND | Pin 6 (GND) |
| SCL | Pin 5 (GPIO3 / SCL) |
| SDA | Pin 3 (GPIO2 / SDA) |

### Wiring — MAX7219 (SPI)

| MAX7219 pin | Raspberry Pi pin |
|---|---|
| VCC | Pin 2 (5V) |
| GND | Pin 6 (GND) |
| DIN | Pin 19 (GPIO10 / MOSI) |
| CS | Pin 24 (GPIO8 / CE0) |
| CLK | Pin 23 (GPIO11 / SCLK) |

## Software requirements

- Raspberry Pi OS Lite (32-bit) — officially supports the Pi 1 (armv6)
- Python 3
- I2C and SPI interfaces enabled via `raspi-config` (Interface Options → I2C / SPI → Enable)

## Project structure

```
weather-station/
├── .gitignore
├── requirements.txt
├── README.md
└── src/
    ├── mock_bme280.py      # Fake sensor for development without hardware
    ├── weather_read.py     # Reads the sensor and writes to SQLite
    └── weather_display.py  # Reads SQLite and shows the latest value on the LED matrix
```

## How it works

`weather_read.py` and `weather_display.py` never communicate directly. They only share the SQLite file (`weather.db`):

```
BME280 sensor → weather_read.py → weather.db → weather_display.py → LED matrix
```

This decoupling means each script can be started, stopped, or restarted independently, and any future consumer (a web dashboard, an alert script, etc.) can read the same database without touching the existing code.

### `weather_read.py`

- Initializes the SQLite table `readings` (columns: `ts`, `temperature`, `humidity`, `pressure`) if it doesn't exist yet
- Every 60 seconds, samples the BME280 and inserts a new row
- Prints each reading to stdout for live monitoring

### `weather_display.py`

- Every 5 seconds, fetches the most recent row from `weather.db`
- Formats it into a short string (e.g. `21.4C  55%  1013hPa`)
- Scrolls it across the MAX7219 LED matrix

### `mock_bme280.py`

A drop-in replacement for the real `bme280` library. It exposes the same function signatures (`sample()`, `load_calibration_params()`) but returns randomized values instead of talking to real hardware — this lets the entire pipeline be developed and tested on a regular machine (e.g. via WSL) before any physical wiring exists.

## Mock mode

Both scripts respect the `USE_MOCK` environment variable:

- `USE_MOCK=1` (default) — uses `mock_bme280` and prints display output to the console. No hardware required.
- `USE_MOCK=0` — uses the real `smbus2`/`bme280` libraries and the real MAX7219 display. Requires the Raspberry Pi with sensors wired.

```bash
# Development, no hardware needed
USE_MOCK=1 python weather_read.py
USE_MOCK=1 python weather_display.py

# Production, on the Raspberry Pi with hardware connected
USE_MOCK=0 python weather_read.py
USE_MOCK=0 python weather_display.py
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/weather-station.git
cd weather-station
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> Note: `luma.led_matrix` depends on SPI/GPIO libraries that are only meaningful on actual Raspberry Pi hardware. Installing it on a non-Pi machine (e.g. under WSL for local development) may fail or behave as a no-op; this is expected and only matters if you're running in real (non-mock) mode.

### 3. Enable I2C and SPI on the Raspberry Pi

```bash
sudo raspi-config
# Interface Options → I2C → Enable
# Interface Options → SPI → Enable
sudo reboot
```

### 4. Verify the sensor is detected

```bash
sudo apt install i2c-tools -y
i2cdetect -y 1
```
Confirm the BME280 address shown (typically `0x76` or `0x77`) matches the `ADDRESS` constant in `weather_read.py`.

### 5. Run

```bash
cd src
USE_MOCK=0 python weather_read.py &
USE_MOCK=0 python weather_display.py &
```

## Roadmap / possible extensions

- Run both scripts as `systemd` services so they start automatically on boot and restart on failure
- Add a small web dashboard reading from the same SQLite database
- Add historical charts (temperature/humidity/pressure over time)
- Add threshold-based alerts (e.g. frost warning) via email or messaging
- Add a DS3231 RTC module to keep accurate timestamps even without network access at boot

## License

Personal / educational project — no license specified yet.
