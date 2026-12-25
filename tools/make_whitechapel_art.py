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
    n = 0.45 * _noise(h, w, 70, rng) + 0.35 * _noise(h, w, 18, rng) + 0.20 * _noise(h, w, 5, rng)
    base = 36 + 18 * n
    rgb = np.dstack((base * 0.94, base * 0.96, base * 1.04))
    scratch = _noise(h, w, 3, rng)
    rgb += ((scratch > 0.82) * 10)[..., None]
    pit = _noise(h, w, 9, rng)
    rgb -= ((pit < 0.18) * 8)[..., None]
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
    mist = 0.34 * _noise(h, w, 92, rng) + 0.36 * _noise(h, w, 26, rng) + 0.30 * _noise(h, w, 8, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    # Uneven fogged glass: cloudy milk over a cooler grey, bright enough to read as the window.
    rgb[..., 0] = 118 + 62 * mist
    rgb[..., 1] = 124 + 60 * mist
    rgb[..., 2] = 128 + 58 * mist
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(240):
        cx, cy = rng.integers(12, w - 12), rng.integers(12, h - 12)
        rx, ry = rng.uniform(8, 42), rng.uniform(10, 56)
        blob = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
        lift = rng.uniform(10, 36)
        rgb += blob[..., None] * lift
    for _ in range(48):
        x = int(rng.integers(18, w - 18))
        width = int(rng.integers(2, 6))
        length = int(rng.integers(70, 300))
        y0 = int(rng.integers(8, h - length - 8))
        fade = np.linspace(0.08, 0.86, length)[:, None]
        rgb[y0 : y0 + length, x : x + width] += (18 * fade)[..., None]
        rgb[y0 : y0 + length, x : x + width, 2] += 6 * fade
    wipe = _noise(h, w, 54, rng)
    rgb += ((wipe - 0.5) * 36)[..., None]
    dirt_cloud = _noise(h, w, 18, rng)
    rgb -= ((dirt_cloud > 0.62) * 28)[..., None]
    sheen = np.clip(1.0 - ((xx - w * 0.34) ** 2 / (w * 0.28) ** 2 + (yy - h * 0.28) ** 2 / (h * 0.34) ** 2), 0, 1)
    rgb += sheen[..., None] * np.array([10, 12, 14], dtype=np.float32)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    grime = np.clip(1.0 - edge / 56.0, 0, 1)
    rgb *= (1.0 - 0.42 * grime)[..., None]
    dirt = _noise(h, w, 5, rng)
    rgb -= (dirt * 16)[..., None]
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


def aged_paper(seed: int, lines: int = 16) -> np.ndarray:
    rng = np.random.default_rng(seed)
    h, w = 768, 576
    stain = _noise(h, w, 48, rng)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 214 + 18 * stain
    rgb[..., 1] = 198 + 16 * stain
    rgb[..., 2] = 162 + 14 * stain
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    rgb *= (0.78 + 0.22 * np.clip(edge / 26.0, 0, 1))[..., None]
    blot = _noise(h, w, 90, rng)
    rgb -= ((blot > 0.78) * 18)[..., None]
    ink = np.array([28, 18, 12], dtype=np.float32)
    _stroke(rgb, 54, 58, w - 78, 56, ink, 4.0)
    _stroke(rgb, 54, 70, w - 140, 71, ink * 0.9, 2.2)
    for i in range(lines):
        y = 102 + i * ((h - 150) / max(1, lines - 1))
        x = 52 + rng.integers(0, 16)
        end = w - 48 - rng.integers(0, 40)
        while x < end:
            word = float(rng.integers(28, 78))
            x_word = min(end, x + word)
            while x < x_word:
                run = float(rng.integers(8, 18))
                x1 = min(x_word, x + run)
                mid = (x + x1) / 2
                amp = rng.uniform(3.2, 8.4)
                rise = rng.choice((-1.0, 1.0))
                _stroke(rgb, x, y + rng.uniform(-1.0, 1.0), mid, y + rise * amp, ink * rng.uniform(0.82, 1.05), 1.9)
                _stroke(rgb, mid, y + rise * amp, x1, y + rng.uniform(-1.2, 1.6), ink * rng.uniform(0.82, 1.05), 2.0)
                if rng.random() > 0.62:
                    _stroke(rgb, mid, y, mid + 1.5, y + rng.uniform(5, 12), ink, 1.15)
                x = x1 + float(rng.integers(1, 4))
            x = x_word + float(rng.integers(10, 22))
    for _ in range(18):
        cx, cy = int(rng.integers(40, w - 40)), int(rng.integers(90, h - 40))
        rgb[cy : cy + 2, cx : cx + 3] = ink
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
    rng = np.random.default_rng(seed)
    h, w = 920, 680
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    cx = w // 2
    rgba[8:46, cx - 22 : cx + 22] = (112, 84, 44, 255)
    rgba[40:78, cx - 12 : cx + 12] = (86, 62, 34, 255)
    rgba[28:40, cx - 28 : cx + 28] = (96, 70, 38, 255)
    stems = 28 if not seed_heads else 22
    for i in range(stems):
        spread = (i - (stems - 1) / 2) * rng.uniform(12.0, 18.0)
        x = cx + spread * 0.48 + rng.normal(0, 6)
        length = rng.uniform(560, 880)
        lean = spread * 0.55 + rng.uniform(-12, 12)
        steps = int(length)
        for s in range(steps):
            t = s / steps
            px = int(x + math.sin(t * 2.4 + i) * 8 + lean * t)
            py = int(62 + s)
            if 0 <= px < w - 2 and 0 <= py < h:
                tone = 78 + int(22 * t)
                rgba[py, px : px + 2] = (tone - 8, tone + 6, 42, 255)
        leaves = 22 if not seed_heads else 12
        for k in range(leaves):
            t = 0.08 + 0.86 * (k / max(1, leaves - 1)) + rng.uniform(-0.03, 0.03)
            px = x + math.sin(t * 2.4 + i) * 8 + lean * t
            py = 62 + t * length
            side = -1 if k % 2 == 0 else 1
            angle = 96 + side * rng.uniform(18, 58) + lean * 0.15
            if seed_heads:
                dried = (
                    int(rng.integers(86, 118)),
                    int(rng.integers(92, 124)),
                    int(rng.integers(42, 64)),
                )
                _stamp_leaf(rgba, px, py, rng.uniform(36, 68), rng.uniform(10, 18), angle, dried, rng)
                for b in range(22):
                    bx = int(px + rng.normal(0, 10))
                    by = int(py + 8 + rng.normal(0, 12))
                    if 1 <= bx < w - 3 and 1 <= by < h - 3:
                        col = (118 + int(rng.integers(0, 22)), 108 + int(rng.integers(0, 16)), 52, 255)
                        rgba[by : by + 3, bx : bx + 3] = col
            else:
                dried = (
                    int(rng.integers(72, 112)),
                    int(rng.integers(86, 124)),
                    int(rng.integers(38, 62)),
                )
                _stamp_leaf(
                    rgba,
                    px,
                    py,
                    rng.uniform(52, 108),
                    rng.uniform(16, 32),
                    angle,
                    dried,
                    rng,
                )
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
    write_png(ART / "herb_bunch.png", herb_sprite(3, False))
    write_png(ART / "herb_seed.png", herb_sprite(9, True))
    print(f"wrote textures in {ART}")


if __name__ == "__main__":
    main()
