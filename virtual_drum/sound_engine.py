"""
Audio Synthesis Engine module.
Synthesizes physical drum components (Snare, Kick, Hi-Hats) using NumPy DSP algorithms.
"""

from typing import Dict, Tuple, Optional
import numpy as np
import pygame


def generate_punchy_snare(sample_rate: int = 44100) -> np.ndarray:
    """Synthesizes a high-impact Snare with shell body, snap transient, and snare wire sizzle.

    :param sample_rate: Audio sampling frequency in Hz.
    :return: 16-bit PCM audio numpy array.
    """
    n_samples = int(sample_rate * 0.45)
    t = np.linspace(0, n_samples / sample_rate, n_samples)

    # 1. Shell Pitch Sweep (Pop)
    freq_env = 180 + 220 * np.exp(-150 * t)
    phase = 2 * np.pi * np.cumsum(freq_env) / sample_rate
    pop = np.sin(phase) * np.exp(-30 * t)

    # 2. Stick Impact Snap
    snap = np.random.uniform(-1, 1, n_samples) * np.exp(-800 * t)

    # 3. Snare Wire Sizzle (High-Pass Filtered Noise)
    noise = np.random.uniform(-1, 1, n_samples)
    wire_envelope = np.exp(-15 * t)
    sizzle = np.zeros(n_samples)
    sizzle[1:] = (noise[1:] - noise[:-1]) * wire_envelope[1:]

    # Mix components & apply soft saturation
    combined = (pop * 0.4) + (snap * 0.2) + (sizzle * 0.4)
    combined = np.tanh(combined * 1.5)

    # Normalize to 16-bit int range
    max_val = np.max(np.abs(combined))
    if max_val == 0:
        return np.zeros(n_samples, dtype=np.int16)
    return (combined / max_val * 32767 * 0.9).astype(np.int16)


def generate_pro_kick(sample_rate: int = 44100) -> np.ndarray:
    """Synthesizes a deep sub-bass Kick drum using Karplus-Strong feedback & LPF convolution.

    :param sample_rate: Audio sampling frequency in Hz.
    :return: 16-bit PCM audio numpy array.
    """
    length = int(sample_rate * 0.45)
    wavetable = np.random.uniform(-1, 1, 150).astype(np.float32)
    wavetable *= 1.0 - (np.arange(150) / 150.0) * 0.3

    raw = np.zeros(length, dtype=np.float32)
    buf = list(wavetable)
    for i in range(length):
        raw[i] = buf[0]
        avg = 0.5 * (buf[0] + buf[1])
        if np.random.randint(0, 2):
            avg = -avg
        buf.pop(0)
        buf.append(avg * 0.995)

    window = np.ones(120) / 120.0
    final = np.convolve(raw, window, mode="same")

    max_val = np.max(np.abs(final))
    if max_val == 0:
        return np.zeros(length, dtype=np.int16)
    return (final / max_val * 32767 * 0.95).astype(np.int16)


def generate_closed_hat(sample_rate: int = 44100) -> np.ndarray:
    """Synthesizes a tight metallic Closed Hi-Hat.

    :param sample_rate: Audio sampling frequency in Hz.
    :return: 16-bit PCM audio numpy array.
    """
    duration = 0.08
    n_samples = int(sample_rate * duration)
    t = np.linspace(0, duration, n_samples)

    # Metallic Cluster (9-11 kHz Inharmonic Frequencies)
    metallic_freqs = [
        (9400, 0.35),
        (9700, 0.40),
        (10100, 0.50),
        (10400, 0.45),
        (10700, 0.38),
        (11200, 0.25),
    ]
    metal = np.zeros(n_samples, dtype=np.float32)
    for freq, amp in metallic_freqs:
        detune = 1.0 + np.random.uniform(-0.002, 0.002)
        phase = np.random.uniform(0, 2 * np.pi)
        metal += amp * np.sin(2 * np.pi * freq * detune * t + phase)

    # High-pass noise
    noise = np.random.uniform(-1, 1, n_samples).astype(np.float32)
    hp_noise = np.zeros(n_samples)
    hp_noise[1:] = noise[1:] - 0.75 * noise[:-1]

    # Transient Click
    click = np.zeros(n_samples)
    click_len = min(80, n_samples)
    click_env = np.exp(-np.linspace(0, 10, click_len))
    click[:click_len] = np.random.uniform(-1, 1, click_len) * click_env

    envelope = np.exp(-400 * t) * 0.85 + np.exp(-60 * t) * 0.15
    combined = (metal * 0.50 + hp_noise * 0.25 + click * 0.40) * envelope

    # High-Pass Clean & Saturation
    hp = np.zeros(n_samples)
    hp[1:] = combined[1:] - 0.985 * combined[:-1]
    hp = np.tanh(hp * 1.4)

    max_val = np.max(np.abs(hp))
    if max_val == 0:
        return np.zeros(n_samples, dtype=np.int16)
    return (hp / max_val * 32767 * 0.8).astype(np.int16)


def generate_open_hat(sample_rate: int = 44100) -> np.ndarray:
    """Synthesizes a shimmering Open Hi-Hat wash.

    :param sample_rate: Audio sampling frequency in Hz.
    :return: 16-bit PCM audio numpy array.
    """
    duration = 0.6
    n_samples = int(sample_rate * duration)
    t = np.linspace(0, duration, n_samples)
    buffer_lengths = [31, 47, 61, 89, 113]

    combined = np.zeros(n_samples, dtype=np.float32)
    for b_len in buffer_lengths:
        ring_buf = list(np.random.uniform(-1, 1, b_len))
        layer = np.zeros(n_samples)
        for j in range(n_samples):
            layer[j] = ring_buf[0]
            new_val = -ring_buf[0] * 0.996
            ring_buf.pop(0)
            ring_buf.append(new_val)
        combined += layer * 0.2

    out = np.zeros(n_samples)
    shimmer = 1.0 + 0.2 * np.sin(2 * np.pi * 10 * t)
    out[1:] = (combined[1:] - 0.9 * combined[:-1]) * np.exp(-6 * t[1:]) * shimmer[1:]

    max_val = np.max(np.abs(out))
    if max_val == 0:
        return np.zeros(n_samples, dtype=np.int16)
    return (out / max_val * 32767 * 0.8).astype(np.int16)


class SoundEngine:
    """Manages sound generation, kit mappings, Pygame audio mixer playback, and hi-hat choke logic."""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.open_hat_channel: Optional[pygame.mixer.Channel] = None

        print("[SoundEngine] Synthesizing physical drum sounds...")
        # Kit 0: Standard Acoustic Kit (1: Kick, 2: Snare)
        # Kit 1: Cymbal Kit (1: Open Hat, 2: Closed Hat)
        self.kits: Dict[int, Dict[int, Tuple[np.ndarray, Tuple[int, int, int], str]]] = {
            0: {
                1: (generate_pro_kick(sample_rate), (255, 80, 80), "KICK"),
                2: (generate_punchy_snare(sample_rate), (80, 255, 150), "SNARE"),
            },
            1: {
                1: (generate_open_hat(sample_rate), (255, 200, 0), "OPEN HAT"),
                2: (generate_closed_hat(sample_rate), (255, 255, 100), "CLOSED HAT"),
            },
        }
        print("[SoundEngine] Audio synthesis complete.")

    def play_sound(self, stick_id: int, intensity: int, mode: int = 0) -> Tuple[np.ndarray, Tuple[int, int, int], str]:
        """Plays the designated drum sound based on stick ID, velocity, and kit mode. Handles Hi-Hat choking.

        :param stick_id: Microcontroller stick identifier (1 or 2).
        :param intensity: Impact force/velocity (0 to 255).
        :param mode: Kit selection index (0 or 1).
        :return: Tuple of (waveform_data, color_tuple, drum_name).
        """
        if mode not in self.kits or stick_id not in self.kits[mode]:
            # Default fallback to Kick if unmapped
            mode = 0
            stick_id = 1

        raw_data, color, name = self.kits[mode][stick_id]

        # Non-linear velocity scaling for realistic acoustic dynamic response
        vol = (max(10, min(255, intensity)) / 255.0) ** 0.7

        snd = pygame.sndarray.make_sound(raw_data)
        snd.set_volume(vol)

        # Choke Logic: Closed Hat cuts off ringing Open Hat
        if "CLOSED HAT" in name or "CH" in name:
            if self.open_hat_channel is not None:
                self.open_hat_channel.stop()

        channel = snd.play()

        if "OPEN HAT" in name or "OH" in name:
            self.open_hat_channel = channel

        scaled_waveform = (raw_data[:1000] * vol).astype(np.int16)
        return scaled_waveform, color, name
