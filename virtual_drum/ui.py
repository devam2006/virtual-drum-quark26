"""
User Interface & Visualizer Module.
Renders real-time audio waveforms, active drum kit indicators, and handles keyboard inputs
for local testing using Pygame.
"""

from typing import Tuple, Optional
import numpy as np
import pygame


class DrumVisualizer:
    """Renders real-time audio oscilloscopes, drum labels, and UI state using Pygame."""

    def __init__(self, width: int = 800, height: int = 400, sample_rate: int = 44100):
        self.width = width
        self.height = height
        self.sample_rate = sample_rate

        # Initialize Pygame Mixer with low latency buffer
        pygame.mixer.pre_init(sample_rate, -16, 1, 1024)
        pygame.init()

        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("AirDrums: Pro Signal Engine & Visualizer")
        self.font = pygame.font.SysFont("Arial", 22)
        self.clock = pygame.time.Clock()

        # UI State
        self.current_waveform: np.ndarray = np.zeros(1000, dtype=np.int16)
        self.waveform_color: Tuple[int, int, int] = (100, 100, 100)
        self.label_text: str = "Ready (A=Kick, S=Snare, F=ClosedHat, G=OpenHat)"
        self.active_mode: int = 0
        self.active_velocity: int = 200

    def update_waveform(self, waveform: np.ndarray, color: Tuple[int, int, int], label: str, mode: int):
        """Updates the visual waveform buffer and metadata for the oscilloscope display."""
        self.current_waveform = waveform
        self.waveform_color = color
        self.label_text = label
        self.active_mode = mode

    def process_events(self) -> Tuple[bool, Optional[Tuple[int, int, int]]]:
        """Processes Pygame system & keyboard events.

        :return: Tuple of (keep_running_bool, optional_keyboard_hit_tuple).
                 Keyboard hit tuple format: (stick_id, intensity, mode).
        """
        key_hit: Optional[Tuple[int, int, int]] = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False, None

            if event.type == pygame.KEYDOWN:
                # Key press intensity selector (Keys 1..9 scale intensity 28..255)
                if pygame.K_1 <= event.key <= pygame.K_9:
                    digit = event.key - pygame.K_0
                    self.active_velocity = int((digit / 9.0) * 255)
                    self.label_text = f"Selected Velocity: {self.active_velocity}/255"

                # Keyboard hotkey testing mappings
                elif event.key == pygame.K_a:  # Kick (Stick 1, Kit 0)
                    key_hit = (1, self.active_velocity, 0)
                elif event.key == pygame.K_s:  # Snare (Stick 2, Kit 0)
                    key_hit = (2, self.active_velocity, 0)
                elif event.key == pygame.K_f:  # Closed Hat (Stick 2, Kit 1)
                    key_hit = (2, self.active_velocity, 1)
                elif event.key == pygame.K_g:  # Open Hat (Stick 1, Kit 1)
                    key_hit = (1, self.active_velocity, 1)
                elif event.key == pygame.K_SPACE:  # Toggle Mode
                    self.active_mode = 1 if self.active_mode == 0 else 0
                    self.label_text = f"Switched to Kit Mode: {self.active_mode}"

        return True, key_hit

    def render(self):
        """Draws the oscilloscope waveform, telemetry metrics, and indicators to the screen."""
        self.screen.fill((15, 15, 22))

        # 1. Render Waveform Oscilloscope
        if np.any(self.current_waveform):
            num_points = min(len(self.current_waveform), 1000)
            pts = []
            for i in range(num_points):
                x = int(i * (self.width / num_points))
                # Normalize 16-bit PCM amplitude to screen height
                y = int(self.height / 2 + (self.current_waveform[i] / 32767.0) * 140)
                pts.append((x, y))

            if len(pts) > 1:
                pygame.draw.lines(self.screen, self.waveform_color, False, pts, 2)

        # 2. Render Text Overlay & Mode Indicators
        text_surface = self.font.render(self.label_text, True, self.waveform_color)
        self.screen.blit(text_surface, (20, 20))

        # Render Active Kit Mode Status Pill
        mode_str = "Kit: Acoustic (0)" if self.active_mode == 0 else "Kit: Cymbals (1)"
        mode_surface = self.font.render(mode_str, True, (200, 200, 200))
        self.screen.blit(mode_surface, (20, 50))

        # Render Active Velocity Selection Indicator
        vel_surface = self.font.render(f"Force: {self.active_velocity}", True, (150, 150, 150))
        self.screen.blit(vel_surface, (self.width - 140, 20))

        # Render Mode LED Indicator Dot
        led_color = (0, 255, 120) if self.active_mode == 1 else (255, 255, 255)
        pygame.draw.circle(self.screen, led_color, (self.width - 25, 30), 8)

        pygame.display.flip()
        self.clock.tick(60)

    def close(self):
        """Cleans up Pygame resources."""
        pygame.quit()
