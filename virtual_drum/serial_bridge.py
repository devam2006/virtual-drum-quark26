"""
Hardware Telemetry & Serial Communication Module.
Handles PySerial telemetry reading from ESP-NOW receiver microcontrollers as well as
hardware-free mock simulation for testing/demonstration purposes.
"""

import time
import queue
import random
import threading
from typing import Tuple, Optional
import serial


class SerialBridge:
    """Thread-safe worker class that intercepts telemetry from ESP-NOW microcontrollers via PySerial."""

    def __init__(self, port: str = "/dev/ttyUSB0", baud_rate: int = 115200):
        self.port = port
        self.baud_rate = baud_rate
        self.queue: queue.Queue[Tuple[int, int, int]] = queue.Queue()
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self):
        """Starts the background thread listening for serial input."""
        self._running = True
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def stop(self):
        """Stops the serial listener worker thread."""
        self._running = False

    def _worker(self):
        """Background thread loop for PySerial decoding."""
        print(f"[SerialBridge] Connecting to {self.port} at {self.baud_rate} baud...")
        while self._running:
            try:
                with serial.Serial(self.port, self.baud_rate, timeout=0.1) as ser:
                    print(f"[SerialBridge] Connected to {self.port} successfully.")
                    while self._running:
                        try:
                            line = ser.readline().decode("utf-8", errors="ignore").strip()
                            if not line or line.count(":") != 2:
                                continue

                            # Packet format: "STICK_ID:INTENSITY:MODE"
                            sid, intensity, mode = map(int, line.split(":"))
                            self.queue.put((sid, intensity, mode))

                        except ValueError:
                            continue
                        except Exception as e:
                            print(f"[SerialBridge] Packet parse error: {e}")
                            time.sleep(0.01)

            except serial.SerialException as e:
                print(f"[SerialBridge] Serial port error ({self.port}): {e}")
                print("[SerialBridge] Retrying connection in 3 seconds...")
                time.sleep(3.0)


class MockSerialBridge:
    """Hardware-free mock simulation bridge. Generates synthetic telemetry events for testing and demos."""

    def __init__(self, auto_demo: bool = False):
        self.queue: queue.Queue[Tuple[int, int, int]] = queue.Queue()
        self.auto_demo = auto_demo
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self):
        """Starts the mock telemetry thread if auto_demo is enabled."""
        if self.auto_demo:
            self._running = True
            self._thread = threading.Thread(target=self._auto_demo_worker, daemon=True)
            self._thread.start()
        print("[MockSerialBridge] Initialized in Mock Hardware Mode.")

    def stop(self):
        """Stops the mock telemetry worker thread."""
        self._running = False

    def push_hit(self, stick_id: int, intensity: int, mode: int = 0):
        """Manually injects a simulated drum hit event into the queue."""
        self.queue.put((stick_id, intensity, mode))

    def _auto_demo_worker(self):
        """Background worker simulating realistic automated drum beats with varying velocities."""
        print("[MockSerialBridge] Starting automated drum beat demonstration...")

        # Pattern format: list of (stick_id, intensity, mode, delay_seconds)
        pattern = [
            (1, 240, 0, 0.4),  # Strong Kick (Kit 0)
            (2, 200, 1, 0.4),  # Closed Hat (Kit 1)
            (2, 220, 0, 0.4),  # Snare (Kit 0)
            (2, 160, 1, 0.2),  # Soft Closed Hat
            (1, 190, 1, 0.2),  # Open Hat
            (1, 250, 0, 0.4),  # Heavy Kick
            (2, 230, 0, 0.4),  # Snare accent
            (2, 140, 1, 0.4),  # Soft Closed Hat
        ]

        while self._running:
            for stick_id, intensity, mode, delay in pattern:
                if not self._running:
                    break
                # Add slight random jitter to velocity for realistic dynamic simulation
                jittered_intensity = max(50, min(255, intensity + random.randint(-15, 15)))
                self.queue.put((stick_id, jittered_intensity, mode))
                time.sleep(delay)
