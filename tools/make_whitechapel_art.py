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
HAND_FONT = Path("/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf")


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
    rgb[..., 0] = 148 + 58 * mist
    rgb[..., 1] = 156 + 54 * mist
    rgb[..., 2] = 162 + 50 * mist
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
    rad = max(1.15, float(thickness))
    pad = int(math.ceil(rad + 1.5))
    xa, xb = max(0, int(min(x0, x1) - pad)), min(w, int(max(x0, x1) + pad) + 1)
    ya, yb = max(0, int(min(y0, y1) - pad)), min(h, int(max(y0, y1) + pad) + 1)
    if xa >= xb or ya >= yb:
        return
    yy, xx = np.mgrid[ya:yb, xa:xb]
    vx, vy = x1 - x0, y1 - y0
    span = vx * vx + vy * vy
    if span < 1e-6:
        dist = np.hypot(xx - x0, yy - y0)
    else:
        t = np.clip(((xx - x0) * vx + (yy - y0) * vy) / span, 0.0, 1.0)
        dist = np.hypot(xx - (x0 + t * vx), yy - (y0 + t * vy))
    cover = np.clip(rad + 0.65 - dist, 0.0, 1.0)
    patch = rgb[ya:yb, xa:xb]
    ink_rgb = np.asarray(ink, dtype=np.float32)
    patch[:] = patch * (1.0 - cover[..., None]) + ink_rgb * cover[..., None]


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
            _stroke(rgb, x0, y0, x1, y1, ink, 3.2)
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
        "pestle dried",
        "scale at rest",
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
        "lamp oil, one tin",
        "paid in coin",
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
        "empty jars, six",
        "labels gummed",
    ),
    29: (
        "notes on the fog",
        "glass wiped once",
        "lead still sound",
        "sill damp again",
        "herbs hang dry",
        "keep the lamp low",
        "back room locked",
        "sill wiped again",
        "fog on the glass",
    ),
}


def aged_paper(seed: int, lines: int = 16) -> np.ndarray:
    rng = np.random.default_rng(seed)
    h, w = 768, 576
    stain = _noise(h, w, 48, rng)
    fiber = _noise(h, w, 3.5, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 198 + 12 * stain + 6 * fiber
    rgb[..., 1] = 182 + 10 * stain + 5 * fiber
    rgb[..., 2] = 142 + 8 * stain + 4 * fiber
    yy, xx = np.mgrid[0:h, 0:w]
    laid = 0.5 + 0.5 * np.sin(yy * 0.55)
    rgb -= (laid * 5)[..., None]
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    rgb *= (0.74 + 0.26 * np.clip(edge / 22.0, 0, 1))[..., None]
    blot = _noise(h, w, 90, rng)
    rgb -= ((blot > 0.88) * 10)[..., None]
    crease = np.exp(-((yy - h * 0.52) ** 2) / 18.0)
    rgb -= crease[..., None] * 10
    fox = _noise(h, w, 28, rng)
    rgb[..., 0] += (fox > 0.86) * 8
    rgb[..., 1] -= (fox > 0.86) * 6
    ink = np.array([28, 18, 12], dtype=np.float32)
    notes = _PAPER_NOTES.get(seed) or _PAPER_NOTES[7]
    _stroke(rgb, 40, 118, w - 42, 114, ink * 0.45, 1.6)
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
    ink = np.array([42, 28, 18], dtype=np.float32)
    rgb[40:52, 28 : w - 28] = (118, 78, 42)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def _drawtext_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")


def ink_sheet(path: Path, rgb: np.ndarray, lines: tuple[str, ...], title_size: int, body_size: int, top: int, step: int) -> None:
    """Print real letterforms onto aged paper. Stroke scribbles read as cards."""
    tmp = path.with_suffix(".base.jpg")
    write_jpg(tmp, rgb)
    filters = []
    rng = np.random.default_rng(sum(path.name.encode("utf-8")))
    y = top
    for i, line in enumerate(lines):
        size = title_size if i == 0 else body_size
        x = 34 + int(rng.integers(0, 8))
        filters.append(
            "drawtext="
            f"fontfile={HAND_FONT}:text='{_drawtext_escape(line)}':"
            f"fontsize={size}:fontcolor=0x1c120c:x={x}:y={y}"
        )
        y += step if i else step + 8
    subprocess.check_call(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-vf", ",".join(filters), "-q:v", "3", str(path)]
    )
    tmp.unlink()


def herb_leaf(seed: int, seed_heads: bool) -> np.ndarray:
    """Opaque dried-leaf colour for solid leaflets. Silhouette comes from the mesh."""
    rng = np.random.default_rng(seed)
    h = w = 512
    vein = _noise(h, w, 6, rng)
    mottle = _noise(h, w, 22, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    if seed_heads:
        rgb[..., 0] = 132 + 24 * mottle + 8 * vein
        rgb[..., 1] = 112 + 18 * mottle + 6 * vein
        rgb[..., 2] = 62 + 12 * mottle
    else:
        rgb[..., 0] = 78 + 22 * mottle + 6 * vein
        rgb[..., 1] = 74 + 18 * mottle + 6 * vein
        rgb[..., 2] = 42 + 10 * mottle
    yy, xx = np.mgrid[0:h, 0:w]
    mid = np.exp(-((xx - w * 0.5) ** 2) / (2 * 7.0 ** 2))
    rgb *= (0.78 + 0.22 * (1.0 - mid))[..., None]
    side = 0.5 + 0.5 * np.sin((xx / w) * math.pi)
    rgb *= (0.88 + 0.12 * side)[..., None]
    speck = _noise(h, w, 3.2, rng)
    rgb -= ((speck > 0.78) * 16)[..., None]
    return np.clip(rgb, 0, 255).astype(np.uint8)


def main() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    write_jpg(ART / "soot_iron.jpg", soot_iron())
    write_jpg(ART / "worn_brass.jpg", worn_brass())
    write_jpg(ART / "fog_pane.jpg", fog_pane())
    write_jpg(ART / "fogged_glass.jpg", fogged_glass())
    ink_sheet(ART / "aged_paper.jpg", aged_paper(7, 18), _PAPER_NOTES[7][:8], 54, 40, 56, 78)
    ink_sheet(ART / "wall_paper_a.jpg", aged_paper(13, 15), _PAPER_NOTES[13][:8], 52, 40, 56, 78)
    ink_sheet(ART / "wall_paper_b.jpg", aged_paper(19, 13), _PAPER_NOTES[19][:8], 52, 40, 56, 78)
    ink_sheet(ART / "wall_paper_c.jpg", aged_paper(29, 16), _PAPER_NOTES[29][:8], 52, 40, 56, 78)
    ink_sheet(ART / "bottle_label.jpg", bottle_label(), ("tincture", "whitechapel", "chest draught"), 28, 22, 58, 52)
    write_jpg(ART / "bottle_glass.jpg", bottle_glass())
    write_jpg(ART / "herb_leaf.jpg", herb_leaf(3, False))
    write_jpg(ART / "herb_seed.jpg", herb_leaf(9, True))
    print(f"wrote textures in {ART}")


if __name__ == "__main__":
    main()
