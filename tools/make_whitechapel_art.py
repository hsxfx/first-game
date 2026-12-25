#!/usr/bin/env python3
"""Original Whitechapel plate textures: fogged glass, handwritten papers, herb bunches."""

from __future__ import annotations

import math
import struct
import subprocess
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "original" / "whitechapel"


def write_png(path: Path, rgba: np.ndarray) -> None:
    height, width = rgba.shape[:2]
    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(height))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def write_jpg(path: Path, rgb: np.ndarray) -> None:
    height, width = rgb.shape[:2]
    ppm = path.with_suffix(".ppm")
    ppm.write_bytes(f"P6\n{width} {height}\n255\n".encode() + rgb.astype(np.uint8).tobytes())
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ppm), "-q:v", "3", str(path)])
    ppm.unlink()


def _noise(h: int, w: int, scale: float, rng: np.random.Generator) -> np.ndarray:
    gh, gw = max(2, int(h / scale)), max(2, int(w / scale))
    grid = rng.random((gh, gw))
    ys = np.linspace(0, gh - 1, h)
    xs = np.linspace(0, gw - 1, w)
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    y1 = np.clip(y0 + 1, 0, gh - 1)
    x1 = np.clip(x0 + 1, 0, gw - 1)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    n00 = grid[y0][:, x0]
    n10 = grid[y1][:, x0]
    n01 = grid[y0][:, x1]
    n11 = grid[y1][:, x1]
    return (n00 * (1 - fy) + n10 * fy) * (1 - fx) + (n01 * (1 - fy) + n11 * fy) * fx


def worn_brass() -> np.ndarray:
    rng = np.random.default_rng(17)
    h = w = 512
    n = 0.5 * _noise(h, w, 48, rng) + 0.3 * _noise(h, w, 14, rng) + 0.2 * _noise(h, w, 4, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 118 + 36 * n
    rgb[..., 1] = 82 + 28 * n
    rgb[..., 2] = 32 + 16 * n
    scratch = _noise(h, w, 2.4, rng)
    rgb += ((scratch > 0.86)[..., None] * np.array([18, 14, 6], dtype=np.float32))
    tarnish = _noise(h, w, 22, rng)
    rgb -= ((tarnish < 0.22)[..., None] * np.array([16, 12, 6], dtype=np.float32))
    return np.clip(rgb, 0, 255).astype(np.uint8)


def soot_iron() -> np.ndarray:
    rng = np.random.default_rng(5)
    h = w = 768
    n = 0.25 * _noise(h, w, 28, rng) + 0.35 * _noise(h, w, 8, rng) + 0.40 * _noise(h, w, 2.4, rng)
    # Dull cast iron: fine casting grain, dark enough for soot, light enough for the body to read.
    base = 74 + 22 * n
    rgb = np.dstack((base * 0.93, base * 0.95, base * 1.01))
    scratch = _noise(h, w, 2.0, rng)
    rgb += ((scratch > 0.88) * 10)[..., None]
    pit = _noise(h, w, 4.5, rng)
    rgb -= ((pit < 0.14) * 12)[..., None]
    soot = _noise(h, w, 18, rng)
    rgb -= ((soot < 0.22) * 10)[..., None]
    return np.clip(rgb, 0, 255).astype(np.uint8)


def fog_pane() -> np.ndarray:
    rng = np.random.default_rng(11)
    h = w = 768
    n = 0.55 * _noise(h, w, 90, rng) + 0.30 * _noise(h, w, 36, rng) + 0.15 * _noise(h, w, 12, rng)
    base = 158 + 26 * n
    rgb = np.dstack((base * 0.96, base * 0.98, base * 1.02))
    return np.clip(rgb, 0, 255).astype(np.uint8)


def fogged_glass() -> np.ndarray:
    rng = np.random.default_rng(23)
    h = w = 768
    mist = 0.40 * _noise(h, w, 90, rng) + 0.35 * _noise(h, w, 28, rng) + 0.25 * _noise(h, w, 9, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    # Fogged pane only. Lead cames are geometry in front of this glass, not lines in the texture.
    rgb[..., 0] = 118 + 36 * mist
    rgb[..., 1] = 126 + 34 * mist
    rgb[..., 2] = 132 + 32 * mist
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(220):
        cx, cy = rng.integers(12, w - 12), rng.integers(12, h - 12)
        rx, ry = rng.uniform(14, 70), rng.uniform(16, 84)
        blob = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
        rgb += blob[..., None] * rng.uniform(-18, 22)
    for _ in range(48):
        x = int(rng.integers(18, w - 18))
        width = int(rng.integers(2, 6))
        length = int(rng.integers(90, 320))
        y0 = int(rng.integers(8, h - length - 8))
        fade = np.linspace(0.15, 0.85, length)[:, None]
        rgb[y0 : y0 + length, x : x + width] += (18 * fade)[..., None]
        rgb[y0 : y0 + length, x : x + width, 2] += 6 * fade
    wipe = _noise(h, w, 42, rng)
    rgb += ((wipe - 0.5) * 36)[..., None]
    dirt_cloud = _noise(h, w, 16, rng)
    rgb -= ((dirt_cloud > 0.62) * 22)[..., None]
    sheen = np.clip(1.0 - ((xx - w * 0.38) ** 2 / (w * 0.30) ** 2 + (yy - h * 0.30) ** 2 / (h * 0.36) ** 2), 0, 1)
    rgb += sheen[..., None] * np.array([10, 12, 14], dtype=np.float32)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    grime = np.clip(1.0 - edge / 56.0, 0, 1)
    rgb *= (1.0 - 0.34 * grime)[..., None]
    dirt = _noise(h, w, 4.5, rng)
    rgb -= (dirt * 12)[..., None]
    return np.clip(rgb, 0, 255).astype(np.uint8)


def _stroke(rgb: np.ndarray, x0: float, y0: float, x1: float, y1: float, ink, thickness: float) -> None:
    h, w = rgb.shape[:2]
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.6))
    rad = max(1, int(round(thickness)))
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        xi, yi = int(round(x)), int(round(y))
        rgb[max(0, yi - rad) : min(h, yi + rad + 1), max(0, xi - rad) : min(w, xi + rad + 1)] = ink


_HAND = {
    "a": (((0.15, 0.42), (0.55, 0.55), (0.82, 0.38), (0.70, 0.12), (0.28, 0.10), (0.18, 0.36), (0.78, 0.18)),),
    "b": (((0.18, 0.92), (0.16, 0.08), (0.18, 0.40), (0.62, 0.52), (0.78, 0.28), (0.58, 0.08), (0.20, 0.12)),),
    "c": (((0.78, 0.48), (0.52, 0.58), (0.22, 0.40), (0.28, 0.14), (0.62, 0.08), (0.80, 0.18)),),
    "d": (((0.78, 0.92), (0.74, 0.08), (0.70, 0.42), (0.32, 0.52), (0.16, 0.28), (0.34, 0.08), (0.72, 0.12)),),
    "e": (((0.20, 0.32), (0.74, 0.36), (0.62, 0.54), (0.28, 0.50), (0.22, 0.22), (0.48, 0.08), (0.78, 0.16)),),
    "f": (((0.62, 0.88), (0.40, 0.96), (0.28, 0.70), (0.30, 0.08)), ((0.16, 0.52), (0.58, 0.54))),
    "g": (((0.74, 0.48), (0.42, 0.56), (0.18, 0.36), (0.34, 0.12), (0.70, 0.16), (0.76, 0.42), (0.70, -0.18), (0.28, -0.22)),),
    "h": (((0.18, 0.94), (0.16, 0.08), (0.20, 0.42), (0.52, 0.52), (0.72, 0.34), (0.70, 0.08)),),
    "i": (((0.42, 0.52), (0.40, 0.10)), ((0.42, 0.70), (0.44, 0.74))),
    "j": (((0.52, 0.52), (0.50, 0.02), (0.28, -0.16)), ((0.52, 0.70), (0.54, 0.74))),
    "k": (((0.20, 0.94), (0.18, 0.08), (0.22, 0.36), (0.70, 0.54)), ((0.34, 0.34), (0.74, 0.08))),
    "l": (((0.42, 0.94), (0.36, 0.12), (0.52, 0.08)),),
    "m": (((0.12, 0.50), (0.14, 0.10), (0.16, 0.42), (0.36, 0.52), (0.48, 0.28), (0.50, 0.10), (0.52, 0.42), (0.74, 0.50), (0.86, 0.26), (0.84, 0.08)),),
    "n": (((0.16, 0.50), (0.18, 0.10), (0.20, 0.42), (0.50, 0.52), (0.70, 0.30), (0.68, 0.08)),),
    "o": (((0.48, 0.54), (0.22, 0.40), (0.24, 0.16), (0.50, 0.08), (0.76, 0.18), (0.74, 0.42), (0.48, 0.54)),),
    "p": (((0.20, 0.52), (0.18, -0.22), (0.22, 0.40), (0.58, 0.52), (0.76, 0.30), (0.58, 0.10), (0.22, 0.14)),),
    "q": (((0.70, 0.50), (0.68, -0.22), (0.66, 0.40), (0.32, 0.52), (0.16, 0.28), (0.34, 0.08), (0.68, 0.12)),),
    "r": (((0.20, 0.50), (0.22, 0.08), (0.24, 0.40), (0.52, 0.52), (0.70, 0.42)),),
    "s": (((0.72, 0.48), (0.40, 0.56), (0.22, 0.42), (0.40, 0.30), (0.68, 0.22), (0.58, 0.08), (0.24, 0.12)),),
    "t": (((0.40, 0.78), (0.36, 0.10), (0.56, 0.08)), ((0.18, 0.52), (0.64, 0.54))),
    "u": (((0.18, 0.52), (0.20, 0.18), (0.42, 0.08), (0.68, 0.18), (0.72, 0.52), (0.70, 0.10)),),
    "v": (((0.14, 0.52), (0.42, 0.08), (0.76, 0.52)),),
    "w": (((0.08, 0.52), (0.26, 0.10), (0.44, 0.40), (0.62, 0.10), (0.84, 0.52)),),
    "x": (((0.16, 0.52), (0.74, 0.08)), ((0.72, 0.52), (0.18, 0.08))),
    "y": (((0.16, 0.52), (0.40, 0.16), (0.74, 0.52), (0.46, 0.08), (0.28, -0.18)),),
    "z": (((0.18, 0.50), (0.74, 0.52), (0.20, 0.10), (0.76, 0.08)),),
    "0": (((0.48, 0.78), (0.22, 0.58), (0.24, 0.22), (0.50, 0.08), (0.76, 0.24), (0.74, 0.58), (0.48, 0.78)),),
    "1": (((0.30, 0.62), (0.46, 0.78), (0.44, 0.08)),),
    "2": (((0.22, 0.62), (0.42, 0.78), (0.70, 0.62), (0.28, 0.10), (0.76, 0.08)),),
    "3": (((0.24, 0.70), (0.62, 0.76), (0.70, 0.56), (0.42, 0.42), (0.72, 0.28), (0.58, 0.08), (0.24, 0.14)),),
    "4": (((0.62, 0.78), (0.22, 0.32), (0.78, 0.30), (0.64, 0.78), (0.62, 0.08)),),
    "5": (((0.70, 0.76), (0.26, 0.74), (0.24, 0.46), (0.62, 0.42), (0.72, 0.22), (0.48, 0.08), (0.22, 0.16)),),
    "6": (((0.66, 0.72), (0.32, 0.62), (0.22, 0.28), (0.46, 0.08), (0.72, 0.22), (0.58, 0.42), (0.26, 0.36)),),
    "7": (((0.20, 0.74), (0.76, 0.76), (0.40, 0.08)),),
    "8": (((0.48, 0.78), (0.26, 0.64), (0.46, 0.46), (0.70, 0.60), (0.50, 0.78)), ((0.46, 0.46), (0.24, 0.26), (0.48, 0.08), (0.74, 0.26), (0.50, 0.46))),
    "9": (((0.30, 0.16), (0.62, 0.28), (0.72, 0.56), (0.48, 0.78), (0.24, 0.60), (0.40, 0.42), (0.70, 0.50)),),
    ".": (((0.40, 0.10), (0.46, 0.12)),),
    ",": (((0.42, 0.12), (0.34, -0.08)),),
    "-": (((0.18, 0.32), (0.72, 0.34)),),
}


def _hand_char(rgb: np.ndarray, ch: str, x: float, y: float, size: float, ink, rng) -> float:
    if ch == " ":
        return size * rng.uniform(0.32, 0.42)
    strokes = _HAND.get(ch.lower())
    if not strokes:
        return size * 0.40
    lean = rng.uniform(-0.04, 0.05)
    for stroke in strokes:
        for i in range(len(stroke) - 1):
            x0 = x + (stroke[i][0] + lean * stroke[i][1]) * size
            y0 = y - stroke[i][1] * size
            x1 = x + (stroke[i + 1][0] + lean * stroke[i + 1][1]) * size
            y1 = y - stroke[i + 1][1] * size
            _stroke(rgb, x0, y0, x1, y1, ink, 2.3)
    return size * rng.uniform(0.54, 0.66)


def _write_line(rgb: np.ndarray, text: str, x: float, y: float, size: float, ink, rng) -> None:
    cursor = x
    for ch in text:
        cursor += _hand_char(rgb, ch, cursor, y + rng.uniform(-0.8, 0.8), size, ink * rng.uniform(0.90, 1.05), rng)


def _glyph(rgb: np.ndarray, x: float, y: float, size: float, kind: int, ink, rng) -> float:
    lean = rng.uniform(-0.18, 0.12)
    w = size * rng.uniform(0.55, 0.95)
    if kind % 7 == 0:
        _stroke(rgb, x, y + size * 0.15, x + w * 0.15, y - size * 0.85, ink, 1.35)
        _stroke(rgb, x + w * 0.15, y - size * 0.85, x + w, y + size * 0.10, ink, 1.25)
    elif kind % 7 == 1:
        _stroke(rgb, x, y - size * 0.15, x + w * 0.45, y - size * 0.70, ink, 1.3)
        _stroke(rgb, x + w * 0.45, y - size * 0.70, x + w, y - size * 0.10, ink, 1.25)
        _stroke(rgb, x + w, y - size * 0.10, x + w * 0.55, y + size * 0.20, ink, 1.2)
        _stroke(rgb, x + w * 0.55, y + size * 0.20, x + w * 0.08, y - size * 0.05, ink, 1.2)
    elif kind % 7 == 2:
        _stroke(rgb, x + w * 0.1, y + size * 0.15, x + w * 0.2, y - size * 0.95, ink, 1.35)
        _stroke(rgb, x + w * 0.2, y - size * 0.35, x + w * 0.85, y - size * 0.55, ink, 1.15)
    elif kind % 7 == 3:
        _stroke(rgb, x, y - size * 0.05, x + w * 0.5, y - size * 0.55, ink, 1.25)
        _stroke(rgb, x + w * 0.5, y - size * 0.55, x + w, y - size * 0.08, ink, 1.25)
        _stroke(rgb, x + w * 0.18, y - size * 0.22, x + w * 0.78, y - size * 0.22, ink, 1.1)
    elif kind % 7 == 4:
        _stroke(rgb, x + w * 0.15, y - size * 0.7, x + w * 0.9, y - size * 0.62, ink, 1.2)
        _stroke(rgb, x + w * 0.5, y - size * 0.7, x + w * 0.42, y + size * 0.25, ink, 1.3)
    elif kind % 7 == 5:
        _stroke(rgb, x, y + size * 0.1, x + w * 0.35, y - size * 0.55, ink, 1.25)
        _stroke(rgb, x + w * 0.35, y - size * 0.55, x + w * 0.7, y + size * 0.08, ink, 1.2)
        _stroke(rgb, x + w * 0.7, y + size * 0.08, x + w, y - size * 0.35, ink, 1.15)
    else:
        _stroke(rgb, x, y - size * 0.1, x + w, y - size * 0.18 + lean * size, ink, 1.25)
        _stroke(rgb, x + w * 0.15, y - size * 0.1, x + w * 0.2, y + size * 0.28, ink, 1.1)
    if rng.random() > 0.78:
        rgb[int(y - size * 1.05) : int(y - size * 1.05) + 2, int(x + w * 0.4) : int(x + w * 0.4) + 2] = ink
    return w + rng.uniform(1.5, 3.5)


_PAPER_NOTES = {
    7: (
        "shop ledger",
        "willow bark dried",
        "nettle leaf, tied",
        "laudanum, locked",
        "camphor jar, two",
        "mortar washed",
        "balance checked",
        "window fogged",
        "stove banked",
        "receipts filed",
    ),
    13: (
        "orders for the day",
        "fever tea, three",
        "liniment, small",
        "cough syrup",
        "senna pods",
        "alum and rose",
        "call after dusk",
        "leave by the sill",
    ),
    19: (
        "stock list",
        "amber bottles",
        "green bottles",
        "corks and labels",
        "paper, quires",
        "twine for herbs",
        "castor oil",
        "witch hazel",
    ),
    29: (
        "notes on the fog",
        "glass wiped once",
        "lead still sound",
        "sill damp again",
        "herbs hang dry",
        "keep the lamp low",
        "back room locked",
    ),
}


def aged_paper(seed: int, lines: int = 16) -> np.ndarray:
    rng = np.random.default_rng(seed)
    h, w = 768, 576
    stain = _noise(h, w, 48, rng)
    fiber = _noise(h, w, 3.5, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 208 + 16 * stain + 8 * fiber
    rgb[..., 1] = 192 + 14 * stain + 6 * fiber
    rgb[..., 2] = 154 + 12 * stain + 4 * fiber
    yy, xx = np.mgrid[0:h, 0:w]
    laid = 0.5 + 0.5 * np.sin(yy * 0.55)
    rgb -= (laid * 5)[..., None]
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    rgb *= (0.74 + 0.26 * np.clip(edge / 22.0, 0, 1))[..., None]
    blot = _noise(h, w, 90, rng)
    rgb -= ((blot > 0.80) * 16)[..., None]
    crease = np.exp(-((yy - h * 0.52) ** 2) / 18.0)
    rgb -= crease[..., None] * 10
    fox = _noise(h, w, 28, rng)
    rgb[..., 0] += (fox > 0.86) * 8
    rgb[..., 1] -= (fox > 0.86) * 6
    ink = np.array([32, 22, 16], dtype=np.float32)
    notes = _PAPER_NOTES.get(seed) or _PAPER_NOTES[7]
    _write_line(rgb, notes[0], 62, 78, 28, ink, rng)
    _stroke(rgb, 58, 92, w - 90, 88, ink * 0.7, 1.4)
    for i, line in enumerate(notes[1:]):
        y = 132 + i * 52
        if y > h - 70:
            break
        _write_line(rgb, line, 58 + float(rng.integers(0, 10)), y, 24, ink, rng)
    pin_x, pin_y = w // 2, 36
    rgb[pin_y - 7 : pin_y + 8, pin_x - 7 : pin_x + 8] *= 0.55
    rgb[pin_y - 4 : pin_y + 5, pin_x - 4 : pin_x + 5] = (118, 72, 38)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def bottle_glass() -> np.ndarray:
    rng = np.random.default_rng(53)
    h, w = 512, 256
    n = _noise(h, w, 18, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 148 + 22 * n
    rgb[..., 1] = 142 + 18 * n
    rgb[..., 2] = 128 + 16 * n
    yy, xx = np.mgrid[0:h, 0:w]
    highlight = np.exp(-((xx - w * 0.32) ** 2) / (2 * (w * 0.08) ** 2))
    shade = 0.72 + 0.28 * np.cos((xx / w - 0.5) * math.pi)
    rgb *= shade[..., None]
    rgb += highlight[..., None] * np.array([28, 26, 18], dtype=np.float32)
    rgb[int(h * 0.18) : int(h * 0.22), :] *= 0.92
    return np.clip(rgb, 0, 255).astype(np.uint8)


def bottle_label() -> np.ndarray:
    rng = np.random.default_rng(41)
    h, w = 256, 256
    stain = _noise(h, w, 28, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 214 + 12 * stain
    rgb[..., 1] = 200 + 10 * stain
    rgb[..., 2] = 164 + 10 * stain
    rgb[8:12, 16 : w - 16] = (92, 62, 36)
    rgb[h - 12 : h - 8, 16 : w - 16] = (92, 62, 36)
    rgb[16 : h - 16, 8:12] = (92, 62, 36)
    rgb[16 : h - 16, w - 12 : w - 8] = (92, 62, 36)
    ink = np.array([52, 38, 26], dtype=np.float32)
    rgb[40:52, 28 : w - 28] = (118, 78, 42)
    for i, y in enumerate((78, 108, 138, 168)):
        x = 32.0
        while x < w - 36:
            run = float(rng.integers(10, 26))
            _stroke(rgb, x, y, x + run, y + rng.uniform(-1.5, 1.5), ink, 1.3)
            x += run + float(rng.integers(4, 10))
    return np.clip(rgb, 0, 255).astype(np.uint8)


def _stamp_leaf(rgba: np.ndarray, cx: float, cy: float, length: float, width: float, angle: float, color, rng) -> None:
    h, w = rgba.shape[:2]
    rad = math.radians(angle)
    ca, sa = math.cos(rad), math.sin(rad)
    reach = int(length + width + 3)
    x0, x1 = max(0, int(cx - reach)), min(w, int(cx + reach))
    y0, y1 = max(0, int(cy - reach)), min(h, int(cy + reach))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx = xx - cx
    dy = yy - cy
    lx = dx * ca + dy * sa
    ly = -dx * sa + dy * ca
    taper = np.clip(1.0 - (ly / length), 0, 1)
    half = width * (0.16 + 0.84 * np.sin(np.clip(taper, 0, 1) * math.pi) ** 0.7)
    mask = (ly > 0) & (ly < length) & (np.abs(lx) < half)
    if not np.any(mask):
        return
    vein = np.abs(lx) < 0.7
    shade = 0.76 + 0.24 * (1.0 - np.abs(lx) / np.maximum(half, 1e-3))
    patch = rgba[y0:y1, x0:x1]
    for c in range(3):
        channel = color[c] * shade
        channel = np.where(vein, channel * 0.70, channel)
        patch[..., c] = np.where(mask, channel, patch[..., c])
    patch[..., 3] = np.where(mask, 255, patch[..., 3])
    edge = mask & (np.abs(lx) > half * 0.84) & (rng.random(mask.shape) > 0.62)
    patch[..., 3] = np.where(edge, 0, patch[..., 3])


def herb_sprite(seed: int, seed_heads: bool) -> np.ndarray:
    """One dried leaflet or seed cluster for small herb meshes, not a hanging card."""
    rng = np.random.default_rng(seed)
    h, w = 512, 512
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    if seed_heads:
        cx = w // 2
        rgba[70:210, cx - 6 : cx + 6] = (92, 70, 38, 255)
        for i in range(48):
            t = i / 47
            ang = rng.uniform(0, math.tau)
            rad = 16 + 70 * math.sin(t * math.pi)
            px = cx + math.cos(ang) * rad * 0.55
            py = 120 + t * 280
            dried = (
                int(rng.integers(128, 162)),
                int(rng.integers(108, 140)),
                int(rng.integers(54, 80)),
            )
            _stamp_leaf(rgba, px, py, rng.uniform(28, 48), rng.uniform(8, 14), math.degrees(ang) + 90, dried, rng)
            for _ in range(5):
                bx = int(px + rng.normal(0, 7))
                by = int(py + rng.normal(0, 8))
                if 2 <= bx < w - 3 and 2 <= by < h - 3:
                    rgba[by : by + 3, bx : bx + 3] = (
                        154 + int(rng.integers(0, 22)),
                        126 + int(rng.integers(0, 16)),
                        64,
                        255,
                    )
    else:
        dried = (
            int(rng.integers(78, 108)),
            int(rng.integers(86, 116)),
            int(rng.integers(38, 58)),
        )
        _stamp_leaf(rgba, w * 0.50, 70, 360, 92, 0, dried, rng)
        _stamp_leaf(rgba, w * 0.48, 150, 220, 58, 8, (dried[0] - 10, dried[1] - 8, dried[2] - 2), rng)
    return rgba


def main() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    write_jpg(ART / "soot_iron.jpg", soot_iron())
    write_jpg(ART / "worn_brass.jpg", worn_brass())
    write_jpg(ART / "fog_pane.jpg", fog_pane())
    write_jpg(ART / "fogged_glass.jpg", fogged_glass())
    write_jpg(ART / "aged_paper.jpg", aged_paper(7, 18))
    write_jpg(ART / "wall_paper_a.jpg", aged_paper(13, 15))
    write_jpg(ART / "wall_paper_b.jpg", aged_paper(19, 13))
    write_jpg(ART / "wall_paper_c.jpg", aged_paper(29, 16))
    write_jpg(ART / "bottle_label.jpg", bottle_label())
    write_jpg(ART / "bottle_glass.jpg", bottle_glass())
    write_png(ART / "herb_bunch.png", herb_sprite(3, False))
    write_png(ART / "herb_seed.png", herb_sprite(9, True))
    print(f"wrote textures in {ART}")


if __name__ == "__main__":
    main()
