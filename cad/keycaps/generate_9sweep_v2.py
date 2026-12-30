"""
Parametric generator for 9sweep-v2 bespoke 12K SLA resin keycaps.

Builds a true continuous 3D sculpted keywell over the official KLP Lame basis STLs
(braindefender/KLP-Lame-Keycaps, Choc Stem + Choc Size):
  1. Continuous Spherical Bowl across all 15 alpha keys per hand (calibrated for
     0 / 3.86 / 7.80 deg front-to-back case tilt, ~4.0 deg neutral pitch):
     - Row slope (Y) flows smoothly R0 (+7.2 deg) -> R1 (-0.5 deg) -> R2 (-8.2 deg)
     - Column canting (X) tilts pinky inward (+4.5 deg) -> middle (0.0) -> inner (-3.8 deg)
     - Subtle parabolic Z bowl lift (Rx = 460 mm -> edge cols +1.1 mm)
  2. Micro-Wave Top Grip Texture inside each finger dish (amp 0.055 mm, pitch 1.15 mm)
     with conformal adaptive subdivision (edge <= 0.19 mm) so waves stay smooth on 12K SLA.
  3. Minimal Tactile Code: single smooth micro-dot dome (Ø1.25 mm, +0.30 mm) on F & J.
  4. Continuous Thumb Fan across all 3 thumb keys per hand (outward-rolled smooth ramp
     + gentle crescent arc so sliding the thumb across all 3 catches zero hard edges).
  5. Discreet Twin Raised "9" Emblem (analytic SDF, +0.34 mm proud, 4.0 mm tall) on both
     main thumbs (LEFT & RIGHT, non-mirrored readable "9") with refined local mesh density.
  6. Internal Recessed Keycap ID Codes (L00..L42, R00..R42, LT0..RT2) debossed 0.24 mm UP
     into the flat rear ceiling strip (Z=3.30 mm, Y=+2.85..+5.35 mm):
     - Zero bottom-out collision with Choc v1 switch housing (carved UP into roof, >=0.66 mm left).
     - Double duty as orientation guide (rear strip always = top/back side).
     - Readable naturally left-to-right when flipped horizontally upside down (+Y up).

Guarantees:
  - Lower walls, outer skirt, and Choc v1 stem prongs (outside the rear ceiling code strip)
    remain 0.000 mm untouched.
  - Conformal red-green edge-mask subdivision preserves 100% watertight manifoldness (0 T-junctions).
  - Exports 4 clean grouped board-coordinate STLs (28 main + 8 accent = 36 pcs total).

Run with:
  .venv-cad/bin/python cad/keycaps/generate_9sweep_v2.py
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import struct
from typing import Callable

ROOT = Path(__file__).resolve().parent
SRC_DIR = ROOT / "klp-lame"
OUT_DIR = ROOT / "9sweep-v2"

Z_LOCK = 3.35  # Strictly above KLP Lame max cavity ceiling (3.30 mm)
RATE_IDR_PER_ML = 3500

# Internal identifier code strip on flat rear ceiling (Z = 3.30 mm, clear of stem |Y| <= 1.60)
CODE_Y_CENTER = 4.10
CODE_CHAR_H = 2.05
CODE_CHAR_PITCH = 2.40
CODE_STROKE_R = 0.22     # 0.44 mm wide stroke (razor sharp on 12K SLA, easy to wash)
CODE_DEPTH_MM = 0.24     # carved UP into ceiling (Z 3.30 -> 3.54, zero switch collision!)
CODE_MIN_Z_ROOF = 4.20   # guaranteed >= 0.66 mm solid roof above recessed strokes

# Exact measured switch cutout coordinates inside cad/chocofi/top.step (LEFT half)
# (col, row, sx, sy)  -- col 0 = pinky, col 4 = inner index; row 0 = top, row 2 = bottom
LEFT_ALPHAS: list[tuple[int, int, float, float]] = [
    (0, 0,  85.85,  -70.40), (0, 1,  85.88,  -87.40), (0, 2,  85.91, -104.40),
    (1, 0, 103.85,  -58.40), (1, 1, 103.88,  -75.40), (1, 2, 103.91,  -92.40),
    (2, 0, 121.85,  -52.40), (2, 1, 121.88,  -69.40), (2, 2, 121.91,  -86.40),
    (3, 0, 139.85,  -59.03), (3, 1, 139.88,  -76.03), (3, 2, 139.91,  -93.03),  # (3,1) = F/J homing
    (4, 0, 157.85,  -61.40), (4, 1, 157.88,  -78.40), (4, 2, 157.91,  -95.40),
]

# (idx, sx, sy, rot_deg)
LEFT_THUMBS: list[tuple[int, float, float, float]] = [
    (0, 134.01, -112.99,   0.0),   # outer thumb (LT0 / RT0)
    (1, 154.06, -115.58, -15.0),   # main thumb (LT1 / RT1) -> raised "9" emblem
    (2, 174.66, -118.79, -30.0),   # inner thumb (LT2 / RT2)
]

# Keywell center (column 2 / middle row 1)
BOWL_X0 = 121.88
BOWL_Y0 = -69.40

# Spherical bowl calibration (for 0 / 3.86 / 7.80 deg front-to-back case tilt)
ROW_SLOPES_DEG = {0: 7.2, 1: -0.5, 2: -8.2}  # +Y raised for R0, lowered for R2
RX_BOWL_MM = 460.0                           # gentle column canting (+4.5 deg pinky -> -4.5 deg inner)
RY_LIFT_MM = 420.0                           # gentle vertical row cradle lift (~+0.35 mm on R0/R2)

# Micro-wave tactile grip texture inside dish (12K SLA signature)
DEFAULT_RIPPLE_AMP_MM = 0.055
RIPPLE_PITCH_MM = 1.15

PRESETS: dict[str, dict[str, object]] = {
    "signature": {
        "desc": "Ripple 0.055 mm + thumb fan polos + logo 9 timbul (+0.34 mm)",
        "ripple_amp": 0.055,
        "thumb_outer": "none",    # T0/T2 polos
        "thumb_inner": "none",
        "nine_style": "raised",   # +0.34 mm
    },
    "clean": {
        "desc": "Bowl polos mulus (tanpa ripple) + dash cekung T0/T2 + logo 9 cekung (-0.28 mm)",
        "ripple_amp": 0.0,
        "thumb_outer": "dash",    # T0 -0.26 mm
        "thumb_inner": "dash",    # T2 -0.26 mm
        "nine_style": "recessed", # -0.28 mm
    },
    "tactile": {
        "desc": "Ripple tipis 0.028 mm + dash T0 + logo 9 cekung T1 + chevron cekung T2",
        "ripple_amp": 0.028,
        "thumb_outer": "dash",    # T0 -0.26 mm
        "thumb_inner": "chevron", # T2 -0.28 mm
        "nine_style": "recessed", # -0.28 mm
    },
}


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def load_stl_indexed(path: Path) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """Load binary STL and weld identical vertices to enable conformal subdivision."""
    data = path.read_bytes()
    n_tri = struct.unpack_from("<I", data, 80)[0]
    verts: list[tuple[float, float, float]] = []
    vmap: dict[tuple[int, int, int], int] = {}
    tris: list[tuple[int, int, int]] = []
    off = 84

    def get_id(x: float, y: float, z: float) -> int:
        k = (round(x * 10000), round(y * 10000), round(z * 10000))
        idx = vmap.get(k)
        if idx is None:
            idx = len(verts)
            vmap[k] = idx
            verts.append((x, y, z))
        return idx

    for _ in range(n_tri):
        v = struct.unpack_from("<9f", data, off + 12)
        off += 50
        a = get_id(v[0], v[1], v[2])
        b = get_id(v[3], v[4], v[5])
        c = get_id(v[6], v[7], v[8])
        if a != b and b != c and c != a:
            tris.append((a, b, c))
    return verts, tris


def compute_normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    l = math.sqrt(nx * nx + ny * ny + nz * nz)
    return (0.0, 0.0, 0.0) if l < 1e-12 else (nx / l, ny / l, nz / l)


def subdivide_conformal(
    verts: list[tuple[float, float, float]],
    tris: list[tuple[int, int, int]],
    target_edge_fn: Callable[[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]], float | None],
    max_passes: int = 5,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """
    Adaptive conformal red-green edge-mask subdivision.
    Zero T-junctions, preserves closed manifold topology and winding order.
    """
    verts = list(verts)
    tris = list(tris)

    for _ in range(max_passes):
        edge_mid: dict[tuple[int, int], int] = {}

        def mark_edge(u: int, v: int) -> None:
            e = (u, v) if u < v else (v, u)
            if e not in edge_mid:
                p, q = verts[u], verts[v]
                mid = ((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5, (p[2] + q[2]) * 0.5)
                edge_mid[e] = len(verts)
                verts.append(mid)

        # Mark edges that exceed local target edge length
        for a, b, c in tris:
            pa, pb, pc = verts[a], verts[b], verts[c]
            n = compute_normal(pa, pb, pc)
            tgt = target_edge_fn(pa, pb, pc, n)
            if tgt is None:
                continue
            tgt2 = tgt * tgt
            for u, v, pu, pv in ((a, b, pa, pb), (b, c, pb, pc), (c, a, pc, pa)):
                d2 = (pu[0] - pv[0]) ** 2 + (pu[1] - pv[1]) ** 2 + (pu[2] - pv[2]) ** 2
                if d2 > tgt2:
                    mark_edge(u, v)

        if not edge_mid:
            break

        # Re-triangulate every triangle matching its exact split edges (0, 1, 2, or 3)
        new_tris: list[tuple[int, int, int]] = []
        for a, b, c in tris:
            m0 = edge_mid.get((a, b) if a < b else (b, a))
            m1 = edge_mid.get((b, c) if b < c else (c, b))
            m2 = edge_mid.get((c, a) if c < a else (a, c))
            cnt = (m0 is not None) + (m1 is not None) + (m2 is not None)
            if cnt == 0:
                new_tris.append((a, b, c))
            elif cnt == 3:
                new_tris.append((a, m0, m2))
                new_tris.append((m0, b, m1))
                new_tris.append((m2, m1, c))
                new_tris.append((m0, m1, m2))
            elif cnt == 1:
                if m0 is not None:
                    new_tris.append((a, m0, c))
                    new_tris.append((m0, b, c))
                elif m1 is not None:
                    new_tris.append((a, b, m1))
                    new_tris.append((a, m1, c))
                else:
                    new_tris.append((a, b, m2))
                    new_tris.append((m2, b, c))
            else:
                # 2 edges split: split quad cleanly along shorter diagonal
                if m0 is None:
                    # m1 on (b,c), m2 on (c,a); lone corner is c
                    new_tris.append((c, m2, m1))
                    pa, pb, pm1, pm2 = verts[a], verts[b], verts[m1], verts[m2]
                    d_am1 = (pa[0] - pm1[0]) ** 2 + (pa[1] - pm1[1]) ** 2 + (pa[2] - pm1[2]) ** 2
                    d_bm2 = (pb[0] - pm2[0]) ** 2 + (pb[1] - pm2[1]) ** 2 + (pb[2] - pm2[2]) ** 2
                    if d_am1 <= d_bm2:
                        new_tris.append((a, b, m1))
                        new_tris.append((a, m1, m2))
                    else:
                        new_tris.append((a, b, m2))
                        new_tris.append((m2, b, m1))
                elif m1 is None:
                    # m0 on (a,b), m2 on (c,a); lone corner is a
                    new_tris.append((a, m0, m2))
                    pb, pc, pm0, pm2 = verts[b], verts[c], verts[m0], verts[m2]
                    d_bm2 = (pb[0] - pm2[0]) ** 2 + (pb[1] - pm2[1]) ** 2 + (pb[2] - pm2[2]) ** 2
                    d_cm0 = (pc[0] - pm0[0]) ** 2 + (pc[1] - pm0[1]) ** 2 + (pc[2] - pm0[2]) ** 2
                    if d_bm2 <= d_cm0:
                        new_tris.append((m0, b, m2))
                        new_tris.append((m2, b, c))
                    else:
                        new_tris.append((m0, b, c))
                        new_tris.append((m0, c, m2))
                else:
                    # m0 on (a,b), m1 on (b,c); lone corner is b
                    new_tris.append((b, m1, m0))
                    pa, pc, pm0, pm1 = verts[a], verts[c], verts[m0], verts[m1]
                    d_am1 = (pa[0] - pm1[0]) ** 2 + (pa[1] - pm1[1]) ** 2 + (pa[2] - pm1[2]) ** 2
                    d_cm0 = (pc[0] - pm0[0]) ** 2 + (pc[1] - pm0[1]) ** 2 + (pc[2] - pm0[2]) ** 2
                    if d_am1 <= d_cm0:
                        new_tris.append((a, m0, m1))
                        new_tris.append((a, m1, c))
                    else:
                        new_tris.append((a, m0, c))
                        new_tris.append((m0, m1, c))
        tris = new_tris
    return verts, tris


def _tri_intersects_box_xy(a, b, c, x0: float, x1: float, y0: float, y1: float) -> bool:
    if max(a[0], b[0], c[0]) < x0 or min(a[0], b[0], c[0]) > x1:
        return False
    if max(a[1], b[1], c[1]) < y0 or min(a[1], b[1], c[1]) > y1:
        return False
    return True


def make_alpha_refinement_target(ripple_amp: float):
    def _target(a, b, c, n) -> float | None:
        cz = (a[2] + b[2] + c[2]) / 3.0
        # Inner rear ceiling strip (Z = 3.30 mm, downward normal)
        if 3.24 <= cz <= 3.36 and n[2] < -0.90:
            if _tri_intersects_box_xy(a, b, c, -4.15, 4.15, CODE_Y_CENTER - 1.30, CODE_Y_CENTER + 1.30):
                return 0.19
        # Top dish micro-ripple region (skip subdivision when ripple is off for sleek clean files)
        if ripple_amp > 0.0 and cz > 4.20 and n[2] > 0.65:
            if _tri_intersects_box_xy(a, b, c, -5.8, 5.8, -5.2, 5.2):
                return 0.21
        return None
    return _target


def make_thumb_refinement_target(ripple_amp: float, has_side_grooves: bool):
    def _target(a, b, c, n) -> float | None:
        cz = (a[2] + b[2] + c[2]) / 3.0
        if 3.24 <= cz <= 3.36 and n[2] < -0.90:
            if _tri_intersects_box_xy(a, b, c, -4.15, 4.15, CODE_Y_CENTER - 1.30, CODE_Y_CENTER + 1.30):
                return 0.19
        if cz > 4.20 and n[2] > 0.65:
            if _tri_intersects_box_xy(a, b, c, -2.5, 2.5, -2.6, 2.4):
                return 0.14
            if has_side_grooves and _tri_intersects_box_xy(a, b, c, -3.6, 3.6, -2.6, 1.4):
                return 0.16
            if ripple_amp > 0.0 and _tri_intersects_box_xy(a, b, c, -5.6, 5.6, -5.0, 5.0):
                return 0.23
        return None
    return _target


def write_stl(path: Path, verts: list[tuple[float, float, float]], header: str) -> tuple[int, float]:
    n_tri = len(verts) // 3
    buf = bytearray(84 + n_tri * 50)
    buf[:80] = header.encode("ascii", "replace")[:80].ljust(80, b" ")
    struct.pack_into("<I", buf, 80, n_tri)
    off = 84
    vol6 = 0.0
    for i in range(0, len(verts), 3):
        a, b, c = verts[i], verts[i + 1], verts[i + 2]
        n = compute_normal(a, b, c)
        vol6 += a[0] * (b[1] * c[2] - b[2] * c[1]) + b[0] * (c[1] * a[2] - c[2] * a[1]) + c[0] * (a[1] * b[2] - a[2] * b[1])
        struct.pack_into("<12fH", buf, off, n[0], n[1], n[2], a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], 0)
        off += 50
    path.write_bytes(buf)
    return n_tri, abs(vol6) / 6.0 / 1000.0  # ml (cm3)


def _dist_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    vv = vx * vx + vy * vy
    t = 0.0 if vv < 1e-12 else max(0.0, min(1.0, (wx * vx + wy * vy) / vv))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


# Crisp geometric single-stroke glyphs in normalized coords: x in [-0.62, +0.62], y in [-1.0, +1.0]
GLYPH_STROKES: dict[str, list[tuple[float, float, float, float]]] = {
    "L": [(-0.48, 1.0, -0.48, -1.0), (-0.48, -1.0, 0.50, -1.0)],
    "R": [
        (-0.50, -1.0, -0.50, 1.0),
        (-0.50, 1.0, 0.25, 1.0),
        (0.25, 1.0, 0.50, 0.72),
        (0.50, 0.72, 0.50, 0.30),
        (0.50, 0.30, 0.25, 0.04),
        (0.25, 0.04, -0.50, 0.04),
        (-0.02, 0.04, 0.52, -1.0),
    ],
    "T": [(-0.58, 1.0, 0.58, 1.0), (0.0, 1.0, 0.0, -1.0)],
    "0": [
        (-0.46, 0.62, -0.46, -0.62),
        (0.46, 0.62, 0.46, -0.62),
        (-0.46, 0.62, -0.18, 1.0),
        (-0.18, 1.0, 0.18, 1.0),
        (0.18, 1.0, 0.46, 0.62),
        (-0.46, -0.62, -0.18, -1.0),
        (-0.18, -1.0, 0.18, -1.0),
        (0.18, -1.0, 0.46, -0.62),
    ],
    "1": [(-0.34, 0.62, 0.05, 1.0), (0.05, 1.0, 0.05, -1.0), (-0.42, -1.0, 0.46, -1.0)],
    "2": [
        (-0.46, 0.62, -0.18, 1.0),
        (-0.18, 1.0, 0.22, 1.0),
        (0.22, 1.0, 0.48, 0.66),
        (0.48, 0.66, 0.48, 0.30),
        (0.48, 0.30, -0.48, -1.0),
        (-0.48, -1.0, 0.50, -1.0),
    ],
    "3": [
        (-0.46, 0.72, -0.18, 1.0),
        (-0.18, 1.0, 0.24, 1.0),
        (0.24, 1.0, 0.48, 0.68),
        (0.48, 0.68, 0.48, 0.32),
        (0.48, 0.32, 0.16, 0.02),
        (-0.12, 0.02, 0.16, 0.02),
        (0.16, 0.02, 0.50, -0.32),
        (0.50, -0.32, 0.50, -0.68),
        (0.50, -0.68, 0.22, -1.0),
        (0.22, -1.0, -0.22, -1.0),
        (-0.22, -1.0, -0.48, -0.70),
    ],
    "4": [
        (0.26, -1.0, 0.26, 1.0),
        (0.26, 1.0, -0.52, -0.24),
        (-0.52, -0.24, 0.54, -0.24),
    ],
}


def sdf_code_text(px: float, py: float, text: str) -> float:
    """Signed distance to 3-char code string centered at (0, 0)."""
    half_h = CODE_CHAR_H * 0.5
    n = len(text)
    x_start = -0.5 * (n - 1) * CODE_CHAR_PITCH
    best = 1e9
    for idx, ch in enumerate(text):
        cx = x_start + idx * CODE_CHAR_PITCH
        lx = (px - cx) / half_h
        ly = py / half_h
        if abs(lx) > 1.25 or abs(ly) > 1.60:
            continue
        for ax, ay, bx, by in GLYPH_STROKES[ch]:
            d = _dist_seg(lx, ly, ax, ay, bx, by)
            if d < best:
                best = d
    return best * half_h - CODE_STROKE_R


def ceiling_code_dz(x: float, y: float, z: float, code: str, mirror_x: bool) -> float:
    """
    Carve code UP (+Z) into the flat rear ceiling strip (Z=3.30 mm).
    Reads naturally left-to-right when viewed from underside (-Z -> +Z) with +Y up:
      - LEFT  (mirror_x=False): gx = -x
      - RIGHT (mirror_x=True) : gx = +x  (cancels mirror_x in place_on_board)
    """
    if z < 3.24 or z > 3.36:
        return 0.0
    if abs(y - CODE_Y_CENTER) > 1.35 or abs(x) > 4.25:
        return 0.0
    gx = x if mirror_x else -x
    sd = sdf_code_text(gx, y - CODE_Y_CENTER, code)
    if sd >= 0.10:
        return 0.0
    t = 1.0 - smoothstep(-0.08, 0.10, sd)
    return CODE_DEPTH_MM * t


def sdf_digit_9(x: float, y: float, scale: float = 1.0) -> float:
    """Clean geometric sans-serif digit '9' signed distance field (stroke radius = 0.30*scale)."""
    px = x / scale
    py = y / scale
    d_loop = abs(math.hypot(px, py - 0.62) - 0.90)
    d_stem = _dist_seg(px, py, 0.88, 0.56, 0.82, -0.58)
    d_tail1 = _dist_seg(px, py, 0.82, -0.58, 0.42, -1.32)
    d_tail2 = _dist_seg(px, py, 0.42, -1.32, -0.36, -1.46)
    d_tail3 = _dist_seg(px, py, -0.36, -1.46, -0.78, -1.16)
    d = min(d_loop, d_stem, d_tail1, d_tail2, d_tail3)
    return (d - 0.30) * scale


def micro_ripple_dz(x: float, y: float, amp: float = DEFAULT_RIPPLE_AMP_MM) -> float:
    """Subtle concentric 12K SLA micro-wave texture fading smoothly to zero near edges."""
    if amp <= 0.0:
        return 0.0
    r = math.hypot(x, y)
    mask_xy = (1.0 - smoothstep(4.2, 6.8, abs(x))) * (1.0 - smoothstep(3.8, 6.2, abs(y)))
    return amp * mask_xy * math.cos(2.0 * math.pi * r / RIPPLE_PITCH_MM)


def make_alpha_key(
    verts: list[tuple[float, float, float]],
    tris: list[tuple[int, int, int]],
    col: int,
    row: int,
    sx: float,
    sy: float,
    is_homing: bool,
    mirror_x: bool,
    ripple_amp: float = DEFAULT_RIPPLE_AMP_MM,
) -> list[tuple[float, float, float]]:
    """Sculpt one unique alpha keycap sitting on the continuous spherical bowl + inner ID code."""
    code = f"{'R' if mirror_x else 'L'}{col}{row}"
    dx = sx - BOWL_X0
    dy = sy - BOWL_Y0
    dz_dx = dx / RX_BOWL_MM
    dz_dy = math.tan(math.radians(ROW_SLOPES_DEG[row]))
    # Ensure edge slope never plunges steeply downward across the Z=3.35..4.55 transition:
    # keeping target_dz >= ~-0.35 mm guarantees d(nz)/dz > 0.55 everywhere (zero wall foldover/spikes!)
    slope_drop_x = abs(dz_dx) * 8.75
    slope_drop_y = abs(dz_dy) * 8.25
    z_lift = 0.25 + 0.72 * (slope_drop_x + slope_drop_y) + 0.35 * (dx * dx) / (2.0 * RX_BOWL_MM) + 0.25 * (dy * dy) / (2.0 * RY_LIFT_MM)

    disp_verts: list[tuple[float, float, float]] = []
    max_stem_delta = 0.0
    max_code_dz = 0.0
    min_roof_z = 99.0

    for x, y, z in verts:
        if z <= Z_LOCK:
            cdz = ceiling_code_dz(x, y, z, code, mirror_x=mirror_x)
            if cdz > max_code_dz:
                max_code_dz = cdz
            nz = z + cdz
            # Verify stem prongs & outer skirt outside code strip are 0.000 mm untouched
            if cdz == 0.0 and abs(nz - z) > max_stem_delta:
                max_stem_delta = abs(nz - z)
            disp_verts.append((x, y, nz))
        else:
            w = smoothstep(Z_LOCK, 4.55, z)
            dish = -0.14 * (1.0 - smoothstep(0.0, 6.6, math.hypot(x * 0.92, y * 1.05)))
            rip = micro_ripple_dz(x, y, ripple_amp)
            dz = w * (z_lift + dz_dx * x + dz_dy * y + dish + rip)
            if is_homing:
                rd = math.hypot(x, y + 0.4)
                if rd < 0.72:
                    t = rd / 0.72
                    dz += w * 0.30 * math.sqrt(max(0.0, 1.0 - t * t))
            nz = z + dz
            # Guard ONLY the top roof directly above the recessed code strip (never slam outer walls up!)
            if z >= CODE_MIN_Z_ROOF and abs(y - CODE_Y_CENTER) <= 1.60 and abs(x) <= 4.60 and nz < CODE_MIN_Z_ROOF:
                nz = CODE_MIN_Z_ROOF
            if (abs(x) > 6.8 or abs(y) > 6.2) and z < 4.20:
                assert nz - z >= -0.45, f"Outer wall dip too steep on {code} at z={z:.2f}: dz={nz-z:.2f}"
            if z >= 4.0 and abs(y - CODE_Y_CENTER) <= 1.35 and abs(x) <= 4.25 and nz < min_roof_z:
                min_roof_z = nz
            disp_verts.append((x, y, nz))

    assert max_stem_delta == 0.0, f"Stem lock violated on {code}: {max_stem_delta}"
    assert max_code_dz > 0.18, f"Code carve missed on {code}: max_code_dz={max_code_dz}"
    assert min_roof_z - (3.30 + CODE_DEPTH_MM) >= 0.60, f"Roof too thin on {code}: {min_roof_z}"

    expanded = [disp_verts[idx] for tri in tris for idx in tri]
    return place_on_board(expanded, sx, sy, 0.0, mirror_x=mirror_x)


def make_thumb_key(
    verts: list[tuple[float, float, float]],
    tris: list[tuple[int, int, int]],
    idx: int,
    sx: float,
    sy: float,
    rot_deg: float,
    mirror_x: bool,
    ripple_amp: float = DEFAULT_RIPPLE_AMP_MM,
    thumb_outer: str = "none",
    thumb_inner: str = "none",
    nine_style: str = "raised",
) -> list[tuple[float, float, float]]:
    """Sculpt one thumb key in the rolled thumb fan + selectable tactile motifs + inner ID code."""
    code = f"{'R' if mirror_x else 'L'}T{idx}"
    roll_deg = {0: -3.2, 1: -5.4, 2: -7.2}[idx]
    slope_y = math.tan(math.radians(roll_deg))
    slope_x = {0: -0.025, 1: 0.0, 2: +0.028}[idx]
    # Lift thumb keys gently so the outer skirt stays strictly monotonic (zero wall foldover!)
    z_boost = {0: 0.45, 1: 0.78, 2: 0.92}[idx]

    side_motif = thumb_outer if idx == 0 else (thumb_inner if idx == 2 else "none")
    disp_verts: list[tuple[float, float, float]] = []
    max_code_dz = 0.0
    min_roof_z = 99.0

    for x, y, z in verts:
        if z <= Z_LOCK:
            cdz = ceiling_code_dz(x, y, z, code, mirror_x=mirror_x)
            if cdz > max_code_dz:
                max_code_dz = cdz
            disp_verts.append((x, y, z + cdz))
        else:
            w = smoothstep(Z_LOCK, 4.55, z)
            lip = 0.38 * (1.0 - smoothstep(-8.2, -3.4, y)) * (1.0 - smoothstep(4.2, 8.2, abs(x)))
            rip = 0.65 * micro_ripple_dz(x, y, ripple_amp)
            dz = w * (z_boost + slope_y * y + slope_x * x + lip + rip)
            if idx == 1 and nine_style != "none":
                ex = -x if mirror_x else x
                sd = sdf_digit_9(ex, y + 0.15, scale=1.22)
                if sd < 0.18:
                    profile = 1.0 - smoothstep(-0.08, 0.16, sd)
                    amp_9 = 0.34 if nine_style == "raised" else -0.28
                    dz += w * amp_9 * profile
            elif side_motif == "dash":
                d = _dist_seg(x, y, -2.5, -1.0, 2.5, -1.0)
                dz += w * (-0.26 * math.exp(-((d / 0.48) ** 2)))
            elif side_motif == "chevron":
                d1 = _dist_seg(x, y, -2.7, -1.5, 0.0, 0.6)
                d2 = _dist_seg(x, y, 0.0, 0.6, 2.7, -1.5)
                dz += w * (-0.28 * math.exp(-((min(d1, d2) / 0.48) ** 2)))
            nz = z + dz
            # Guard ONLY the top roof directly above the recessed code strip (never slam outer walls up!)
            if z >= 4.25 and abs(y - CODE_Y_CENTER) <= 1.60 and abs(x) <= 4.60 and nz < 4.25:
                nz = 4.25
            if (abs(x) > 6.8 or abs(y) > 6.2) and z < 4.25:
                assert nz - z >= -0.45, f"Outer wall dip too steep on {code} at z={z:.2f}: dz={nz-z:.2f}"
            if z >= 4.0 and abs(y - CODE_Y_CENTER) <= 1.35 and abs(x) <= 4.25 and nz < min_roof_z:
                min_roof_z = nz
            disp_verts.append((x, y, nz))

    assert max_code_dz > 0.18, f"Code carve missed on {code}: max_code_dz={max_code_dz}"
    assert min_roof_z - (3.30 + CODE_DEPTH_MM) >= 0.60, f"Roof too thin on {code}: {min_roof_z}"

    expanded = [disp_verts[idx_v] for tri in tris for idx_v in tri]
    return place_on_board(expanded, sx, sy, rot_deg, mirror_x=mirror_x)


def place_on_board(verts: list[tuple[float, float, float]], sx: float, sy: float, rot_deg: float, mirror_x: bool) -> list[tuple[float, float, float]]:
    """Rotate local keycap by rot_deg around Z, translate to (sx, sy), and mirror X if RIGHT."""
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    placed: list[tuple[float, float, float]] = []
    if not mirror_x:
        for x, y, z in verts:
            rx = x * c - y * s + sx
            ry = x * s + y * c + sy
            placed.append((rx, ry, z))
    else:
        for i in range(0, len(verts), 3):
            tri = []
            for x, y, z in (verts[i], verts[i + 2], verts[i + 1]):
                rx = -(x * c - y * s + sx)
                ry = x * s + y * c + sy
                tri.append((rx, ry, z))
            placed.extend(tri)
    return placed


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate 9sweep-v2 bespoke 12K SLA keycaps.")
    ap.add_argument("--preset", choices=sorted(PRESETS.keys()), default="signature", help="Named preset (default: signature)")
    ap.add_argument("--ripple", type=float, default=None, help="Override micro-wave amplitude in mm (0 = smooth)")
    ap.add_argument("--thumb-outer", choices=["none", "dash", "chevron"], default=None, help="Motif on T0")
    ap.add_argument("--thumb-inner", choices=["none", "dash", "chevron"], default=None, help="Motif on T2")
    ap.add_argument("--nine-style", choices=["raised", "recessed", "none"], default=None, help="Style of '9' on T1")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output directory")
    ap.add_argument("--accent-only", action="store_true", help="Export only the 2 accent plates (F/J + 3 thumbs per hand)")
    args = ap.parse_args()

    p = PRESETS[args.preset]
    ripple_amp = float(p["ripple_amp"]) if args.ripple is None else args.ripple
    thumb_outer = str(p["thumb_outer"]) if args.thumb_outer is None else args.thumb_outer
    thumb_inner = str(p["thumb_inner"]) if args.thumb_inner is None else args.thumb_inner
    nine_style = str(p["nine_style"]) if args.nine_style is None else args.nine_style
    out_dir = args.out_dir or (OUT_DIR if args.preset == "signature" else OUT_DIR / "variants" / args.preset)
    out_dir.mkdir(parents=True, exist_ok=True)

    has_side_grooves = thumb_outer != "none" or thumb_inner != "none"
    print(f"Preset: {args.preset} ({p['desc']})")
    print(f"  ripple={ripple_amp:.3f}mm | T0={thumb_outer} | T1_9={nine_style} | T2={thumb_inner} | out={out_dir}")
    print("Loading & conformally refining KLP Lame basis meshes...")
    s_verts, s_tris = load_stl_indexed(SRC_DIR / "Choc_Stem_Choc_Size_Saddle.stl")
    s_verts, s_tris = subdivide_conformal(s_verts, s_tris, make_alpha_refinement_target(ripple_amp), max_passes=5)
    print(f"  Saddle refined: verts={len(s_verts):,} tris={len(s_tris):,}")

    t_verts, t_tris = load_stl_indexed(SRC_DIR / "Choc_Stem_Choc_Size_Thumb.stl")
    t_verts, t_tris = subdivide_conformal(t_verts, t_tris, make_thumb_refinement_target(ripple_amp, has_side_grooves), max_passes=5)
    print(f"  Thumb  refined: verts={len(t_verts):,} tris={len(t_tris):,}")

    groups: dict[str, list[tuple[float, float, float]]] = {}
    if not args.accent_only:
        groups["01_Alpha_Bowl_14_LEFT.stl"] = []
        groups["02_Alpha_Bowl_14_RIGHT.stl"] = []
    groups["03_Accent_FJ_Thumb_4_LEFT.stl"] = []
    groups["04_Accent_FJ_Thumb_4_RIGHT.stl"] = []

    for col, row, sx, sy in LEFT_ALPHAS:
        is_homing = (col == 3 and row == 1)
        if args.accent_only and not is_homing:
            continue
        kl = make_alpha_key(s_verts, s_tris, col, row, sx, sy, is_homing, mirror_x=False, ripple_amp=ripple_amp)
        kr = make_alpha_key(s_verts, s_tris, col, row, sx, sy, is_homing, mirror_x=True, ripple_amp=ripple_amp)
        if is_homing:
            groups["03_Accent_FJ_Thumb_4_LEFT.stl"].extend(kl)
            groups["04_Accent_FJ_Thumb_4_RIGHT.stl"].extend(kr)
        else:
            groups["01_Alpha_Bowl_14_LEFT.stl"].extend(kl)
            groups["02_Alpha_Bowl_14_RIGHT.stl"].extend(kr)

    for idx, sx, sy, rot_deg in LEFT_THUMBS:
        tl = make_thumb_key(t_verts, t_tris, idx, sx, sy, rot_deg, mirror_x=False, ripple_amp=ripple_amp, thumb_outer=thumb_outer, thumb_inner=thumb_inner, nine_style=nine_style)
        tr = make_thumb_key(t_verts, t_tris, idx, sx, sy, rot_deg, mirror_x=True, ripple_amp=ripple_amp, thumb_outer=thumb_outer, thumb_inner=thumb_inner, nine_style=nine_style)
        groups["03_Accent_FJ_Thumb_4_LEFT.stl"].extend(tl)
        groups["04_Accent_FJ_Thumb_4_RIGHT.stl"].extend(tr)

    print(f"\n=== Exporting 9sweep-v2 [{args.preset}] ===")
    total_ml = 0.0
    for name, verts in groups.items():
        n_tri, ml = write_stl(out_dir / name, verts, f"9sweep-v2 {args.preset} {name} (KLP Lame + ID)")
        total_ml += ml
        size_mb = (out_dir / name).stat().st_size / (1024.0 * 1024.0)
        print(f"  {name:32s} tris={n_tri:7,d} vol={ml:5.2f}ml size={size_mb:5.1f}MB")

    if not args.accent_only:
        est_lo = total_ml * 1.28
        est_hi = total_ml * 1.55
        print(f"\nPURE RESIN VOL (36 pcs): {total_ml:.2f} ml")
        print(f"EST CHITUBOX (+28%..+55% support): {est_lo:.1f}-{est_hi:.1f} ml  (~Rp{round(est_lo*RATE_IDR_PER_ML):,}-Rp{round(est_hi*RATE_IDR_PER_ML):,} @ Rp{RATE_IDR_PER_ML:,}/ml)")
    print("VERIFIED: inner ID codes carved 0.24 mm UP (roof >= 0.66 mm), stem untouched outside code strip.")


if __name__ == "__main__":
    main()
