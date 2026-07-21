#!/usr/bin/env python3
"""
Virtual Drumstick - Real-Time Wireless Telemetry & Audio Engine Entry Point.

Engineered by Devam Jatin Bhavsar.
"""

import sys
import argparse
from typing import Union
from virtual_drum.sound_engine import SoundEngine
from virtual_drum.serial_bridge import SerialBridge, MockSerialBridge
from virtual_drum.ui import DrumVisualizer


def parse_args():
    parser = argparse.ArgumentParser(
        description="AirDrums: Real-time wireless telemetry bridge and DSP audio synthesis engine."
    )
    parser.add_argument(
        "--port",
        type=str,
        default="/dev/ttyUSB0",
        help="Serial port path for ESP-NOW receiver (default: /dev/ttyUSB0).",
    )
    parser.add_argument(
        "--baud",
        type=int,
        default=115200,
        help="Baud rate for serial telemetry (default: 115200).",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run in mock mode without requiring microcontrollers (interactive keyboard testing).",
    )
    parser.add_argument(
        "--auto-demo",
        action="store_true",
        help="Enable automated drum rhythm playback demonstration.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 60)
    print("      AIR DRUMS: Real-Time Audio Synthesis & Telemetry")
    print("=" * 60)

    # 1. Initialize Sound Engine
    sound_engine = SoundEngine()

    # 2. Initialize Telemetry Listener (Real Serial vs Mock Simulation)
    bridge: Union[SerialBridge, MockSerialBridge]
    if args.mock or args.auto_demo:
        bridge = MockSerialBridge(auto_demo=args.auto_demo)
    else:
        bridge = SerialBridge(port=args.port, baud_rate=args.baud)

    bridge.start()

    # 3. Initialize Pygame UI Visualizer
    visualizer = DrumVisualizer()

    print("\n[Application] Engine initialized successfully.")
    if args.mock or args.auto_demo:
        print("[Controls] Hotkeys: 'A' = Kick | 'S' = Snare | 'F' = Closed Hat | 'G' = Open Hat")
        print("[Controls] Keys 1..9: Adjust hit velocity/force | Space: Toggle Kit Mode\n")

    running = True

    try:
        while running:
            # A. Process UI & Keyboard Events
            running, key_hit = visualizer.process_events()

            if key_hit is not None:
                # User pressed keyboard hotkey in mock testing mode
                stick_id, intensity, mode = key_hit
                wf, color, name = sound_engine.play_sound(stick_id, intensity, mode)
                visualizer.update_waveform(
                    wf, color, f"KEYBOARD TEST: {name} (Vel: {intensity})", mode
                )

            # B. Process Microcontroller Telemetry Queue
            while not bridge.queue.empty():
                stick_id, intensity, mode = bridge.queue.get()
                wf, color, name = sound_engine.play_sound(stick_id, intensity, mode)
                visualizer.update_waveform(
                    wf, color, f"KIT {mode}: {name} (Vel: {intensity})", mode
                )

            # C. Render Oscilloscope Frame
            visualizer.render()

    except KeyboardInterrupt:
        print("\n[Application] Shutting down gracefully...")

    finally:
        bridge.stop()
        visualizer.close()
        print("[Application] Goodbye!")


if __name__ == "__main__":
    main()
