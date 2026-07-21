# 🥁 Virtual Drumstick: Wireless Telemetry & Physical Audio Engine

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Pygame](https://img.shields.io/badge/Audio-Pygame-green.svg)](https://www.pygame.org/)
[![NumPy](https://img.shields.io/badge/DSP-NumPy-orange.svg)](https://numpy.org/)

An end-to-end, ultra-low latency virtual drum kit system that intercepts wireless motion telemetry from ESP32/ESP-NOW microcontrollers equipped with MPU6050 IMUs, synthesizes physical acoustic drum sounds in real-time using NumPy DSP algorithms, and renders a live oscilloscope waveform visualizer.

---

## 🌟 Key Architecture & Technical Highlights

- **Physics-Inspired Audio Synthesis (`NumPy`)**: Synthesizes authentic drum components (Snare, Kick, Closed & Open Hi-Hats) entirely from first principles using Karplus-Strong feedback loops, bandpass noise filtering, exponential pitch decay sweeps, and soft saturation curve shaping.
- **Thread-Safe Telemetry Bridge (`PySerial` + `Queue`)**: Non-blocking serial listener worker running on a daemon thread to intercept `ESP-NOW` wireless packets with zero audio latency or UI frame dropping.
- **Dynamic Velocity Scaling**: Non-linear amplitude curves mapping IMU jerk vectors to velocity dynamics ($V_{scaled} = (V_{raw} / 255)^{0.7}$).
- **Acoustic Choke Logic**: Real-time channel management automatically chokes ringing Open Hi-Hat waveforms when a Closed Hi-Hat trigger event is detected.
- **Oscilloscope Visualizer (`Pygame`)**: Real-time 60 FPS visual rendering of live PCM waveform oscillations and current drum kit states.
- **Hardware-Free Simulation Engine**: Built-in interactive mock testing and automated beat demo modes to run and inspect the project without microcontrollers attached.

---

## 🏛 Prior Art & Architectural Inspiration

This project was inspired by the **[Cornell ECE 5730 Final Project: Air Drums](https://ece4760.github.io/Projects/Fall2023/ds2392_kx74_ac2839/Air_Drum.html)** (by Ang Chen, Devin Singh, and Kaiyuan Xu). 

### How Our Implementation Evolves the Architecture:
| Feature | Cornell ECE 5730 Project | Our Virtual Drum Architecture |
| :--- | :--- | :--- |
| **Primary Platform** | Bare-metal **Embedded C** on Raspberry Pi Pico (RP2040) | Host-side **Python Engine** (`NumPy` + `Pygame`) |
| **Wireless Link** | Wired I2C & Physical DAC | **ESP-NOW 2.4GHz Wireless Telemetry** + `PySerial` Daemon Bridge |
| **Sound Synthesis** | Fixed Karplus-Strong memory buffers in C | Vectorized **NumPy** physical modeling with dynamic non-linear velocity scaling |
| **Audio Routing** | Hardcoded hardware DAC & analog OP-AMP speaker circuit | Multi-threaded **Pygame Audio Mixer** with real-time Hi-Hat choke logic |
| **Testing & Demo** | Physical hardware required | **Hardware-Free Simulation Engine** (`--mock` hotkeys & `--auto-demo`) |

---

## 🏗 System Architecture

```
                                WIRELESS TELEMETRY PIPELINE
 ┌─────────────────┐    ESP-NOW     ┌──────────────────┐    PySerial    ┌───────────────────────────┐
 │ ESP32 Drumstick │  ───────────►  │  ESP32 Receiver  │  ────────────►  │   SerialBridge (Daemon)   │
 │   + MPU6050     │   2.4GHz Wi-Fi │  (NodeMCU Base)  │   USB @ 115k   │   Thread-Safe Queue       │
 └─────────────────┘                └──────────────────┘                └─────────────┬─────────────┘
                                                                                      │
                                AUDIO SYNTHESIS & RENDERING                           │
 ┌─────────────────┐                ┌──────────────────┐                              │
 │ Pygame Display  │ ◄───────────── │ Pygame Mixer     │ ◄────────────────────────────┘
 │ Oscilloscope UI │   Live Wave    │ Sound Engine     │   Synthesized PCM Array
 └─────────────────┘                └──────────────────┘
```

---

## 🚀 Quick Start & Installation

### 1. Clone & Setup Virtual Environment
```bash
git clone https://github.com/your-username/virtual-drum.git
cd virtual-drum

python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

---

## 🧪 Hardware-Free Testing & Demonstration

You do **not** need physical ESP32 microcontrollers to test this project! The engine includes comprehensive hardware simulation modes:

### A. Interactive Keyboard Mode (`--mock`)
Run the app in interactive mock mode to trigger sounds and adjust velocity via hotkeys:
```bash
python main.py --mock
```
- **Hotkeys**:
  - `A`: Kick Drum
  - `S`: Snare Drum
  - `F`: Closed Hi-Hat
  - `G`: Open Hi-Hat
  - `Space`: Toggle Drum Kit Mode (Acoustic Kit vs Cymbal Kit)
- **Velocity Controls**:
  - Press keys `1` through `9` to adjust hit force/velocity (10% to 100% force) to test non-linear audio dynamic scaling and visualizer amplitude changes!

### B. Automated Rhythm Demonstration (`--auto-demo`)
Watch the audio engine and Pygame waveform visualizer play an automated drum pattern with varying velocities:
```bash
python main.py --auto-demo
```

---

## 🔌 Running with Real Hardware (ESP-NOW)

When connecting your ESP32 receiver base station over USB:

```bash
python main.py --port /dev/ttyUSB0 --baud 115200
```
*(On Windows, replace `/dev/ttyUSB0` with `COM3` or appropriate port)*.

### Microcontroller Setup
1. Flash `stick_2.ino` to the ESP32 handheld drumstick(s) wired with an MPU6050 IMU.
2. Flash `receiver.ino` to the base station ESP32 connected to your PC over USB.

---

## 📂 Project Structure

```
virtual-drum/
├── virtual_drum/
│   ├── __init__.py        # Package initialization
│   ├── sound_engine.py    # NumPy audio synthesis (Karplus-Strong, filtering, choke)
│   ├── serial_bridge.py   # PySerial listener & MockSerialBridge simulator
│   └── ui.py              # Pygame oscilloscope visualizer & hotkey handler
├── receiver.ino           # ESP-NOW base station receiver code
├── stick_1.ino            # MAC address hardware check utility
├── stick_2.ino            # Drumstick IMU motion detection & ESP-NOW sender
├── main.py                # Main CLI entry point
├── requirements.txt       # Dependencies
└── README.md              # Documentation
```

---

## Contributors 

**Devam Jatin Bhavsar**
- **Degree**: B.E. (Hons.), Mathematics and Computing | BITS Pilani, Goa Campus
- **GitHub**: [github.com/devam2006](https://github.com/devam2006)

**Aavishkar Kanani**
- **Degree**: B.E. (Hons.), Electrical and Electronics Engineering | BITS Pilani, Goa Campus
- **GitHub**: [github.com/Aavishkar331](https://github.com/Aavishkar331)


---

## 📄 License
Distributed under the MIT License. Developed by **Devam Jatin Bhavsar & Aavishkar Kanani**. Inspired by Cornell ECE 5730.