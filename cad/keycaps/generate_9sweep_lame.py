"""
Parametric geometry modifier for 9sweep-lame v1 (Chocofi 36-key Choc v1 keycaps).

Calibrated against measured official KLP Lame STLs (braindefender/KLP-Lame-Keycaps):
- Saddle.stl slope_Y        =  0.00 deg (avgZ 4.704 mm, crown +0.24 mm)
- Saddle_Tilted.stl slope_Y = +20.29 deg (avgZ 6.740 mm)

Default multi-level tenting sweet spot (for 0 / 10 / 18 deg case tenting, 0 deg pitch):
- R0 (Top Row)    = +8.5 deg (~42% of official 20.29 deg tilt)
- R1 (Home Row)   =  0.0 deg (preserves neutral saddle rest)
- R2 (Bottom Row) = -7.0 deg (~35% of official 20.29 deg tilt)

Guarantees:
- Lower body, inner ceiling, and Choc v1 stem (Z <= 3.35 mm) are 0.000 mm untouched.
- Outer X/Y footprint stays strictly <= 17.5 x 16.5 mm (safe for 18 x 17 mm Choc spacing).
- Top face sculpting uses C1 smoothstep masks and recomputes outward triangle normals.
"""

from __future__ import annotations

import argparse
import math
import pathlib
import struct
from typing import Callable, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
SRC_DIR = ROOT / "klp-lame"
OUT_DIR = ROOT / "9sweep-lame-v1"

Z_LOCK = 3.35  # Strictly above measured max_cavity_ceiling (3.30 mm)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def load_stl(path: pathlib.Path) -> List[Tuple[float, float, float]]:
    data = path.read_bytes()
    n_tri = struct.unpack("<I", data[80:84])[0]
    expected = 84 + n_tri * 50
    if len(data) != expected:
        raise ValueError(f"{path.name}: expected {expected} bytes, got {len(data)}")
    verts: List[Tuple[float, float, float]] = []
    offset = 84
    for _ in range(n_tri):
        v = struct.unpack_from("<9f", data, offset + 12)
        offset += 50
        verts.append((v[0], v[1], v[2]))
        verts.append((v[3], v[4], v[5]))
        verts.append((v[6], v[7], v[8]))
    return verts


def compute_normal(
    a: Tuple[float, float, float],
    b: Tuple[float, float, float],
    c: Tuple[float, float, float],
) -> Tuple[float, float, float]:
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    length = math.sqrt(nx * nx + ny * ny + nz * nz)
    if length < 1e-12:
        return (0.0, 0.0, 0.0)
    return (nx / length, ny / length, nz / length)


def write_stl(path: pathlib.Path, verts: List[Tuple[float, float, float]], header_text: str) -> None:
    header = header_text.encode("ascii", "replace")[:80].ljust(80, b" ")
    n_tri = len(verts) // 3
    buf = bytearray(84 + n_tri * 50)
    buf[:80] = header
    struct.pack_into("<I", buf, 80, n_tri)
    offset = 84
    for i in range(0, len(verts), 3):
        a, b, c = verts[i], verts[i + 1], verts[i + 2]
        n = compute_normal(a, b, c)
        struct.pack_into(
            "<12fH",
            buf,
            offset,
            n[0], n[1], n[2],
            a[0], a[1], a[2],
            b[0], b[1], b[2],
            c[0], c[1], c[2],
            0,
        )
        offset += 50
    path.write_bytes(buf)


def measure_stats(verts: List[Tuple[float, float, float]]) -> dict:
    minx = miny = minz = float("inf")
    maxx = maxy = maxz = float("-inf")
    vol6 = 0.0
    min_top_center = float("inf")
    max_ceil_center = float("-inf")
    for i in range(0, len(verts), 3):
        a, b, c = verts[i], verts[i + 1], verts[i + 2]
        n = compute_normal(a, b, c)
        for x, y, z in (a, b, c):
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
            if z < minz: minz = z
            if z > maxz: maxz = z
            if abs(x) < 3.5 and abs(y) < 3.5:
                if n[2] > 0.5 and z > 3.0 and z < min_top_center:
                    min_top_center = z
                if n[2] < -0.5 and z > 1.5 and z > max_ceil_center:
                    max_ceil_center = z
        vol6 += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            + b[0] * (c[1] * a[2] - c[2] * a[1])
            + c[0] * (a[1] * b[2] - a[2] * b[1])
        )
    return {
        "tris": len(verts) // 3,
        "dx": maxx - minx,
        "dy": maxy - miny,
        "dz": maxz - minz,
        "zmin": minz,
        "zmax": maxz,
        "wall": min_top_center - max_ceil_center,
        "ml": abs(vol6) / 6.0 / 1000.0,
    }


def apply_sculpt(
    src_verts: List[Tuple[float, float, float]],
    dz_fn: Callable[[float, float, float], float],
) -> Tuple[List[Tuple[float, float, float]], float]:
    out: List[Tuple[float, float, float]] = []
    max_stem_delta = 0.0
    for x, y, z in src_verts:
        if z <= Z_LOCK:
            out.append((x, y, z))
            continue
        w = smoothstep(Z_LOCK, 4.15, z)
        out.append((x, y, z + dz_fn(x, y, z) * w))
    for (_, _, oz), (_, _, nz) in zip(src_verts, out):
        if oz <= Z_LOCK:
            d = abs(nz - oz)
            if d > max_stem_delta:
                max_stem_delta = d
    return out, max_stem_delta


def radial_dish(x: float, y: float, depth: float, rx: float = 6.8, ry: float = 6.2) -> float:
    r2 = (x / rx) ** 2 + (y / ry) ** 2
    if r2 >= 1.0:
        return 0.0
    return -depth * ((1.0 - r2) ** 1.35)


def dist_to_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    abx, aby = bx - ax, by - ay
    denom = abx * abx + aby * aby
    t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / denom))
    return math.hypot(px - (ax + t * abx), py - (ay + t * aby))


def top_feature_mask(z: float) -> float:
    return smoothstep(4.25, 4.65, z)


def build_variant(
    name: str,
    src_name: str,
    qty: int,
    color_role: str,
    dz_fn: Callable[[float, float, float], float],
) -> dict:
    src_verts = load_stl(SRC_DIR / src_name)
    out_verts, max_stem_delta = apply_sculpt(src_verts, dz_fn)
    write_stl(OUT_DIR / name, out_verts, f"9sweep-lame v1 {name} (base: {src_name})")
    st = measure_stats(out_verts)
    assert max_stem_delta == 0.0, f"{name}: stem moved by {max_stem_delta}!"
    assert st["dx"] <= 17.55 and st["dy"] <= 16.55, f"{name}: oversized {st['dx']:.2f}x{st['dy']:.2f}"
    assert st["wall"] >= 1.05, f"{name}: wall too thin {st['wall']:.2f} mm"
    print(
        f"{name:32s} | x{qty:2d} ({color_role:6s}) | "
        f"{st['dx']:.2f}x{st['dy']:.2f}x{st['dz']:.2f} mm | "
        f"wall>={st['wall']:.2f}mm | {st['ml']:.2f} ml/pc | stem_delta={max_stem_delta:.3f}"
    )
    return {"name": name, "qty": qty, "color": color_role, **st}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Generate 9sweep-lame v1 calibrated Choc v1 keycap STLs.")
    ap.add_argument("--r0-deg", type=float, default=8.5, help="Top row tilt deg (default: 8.5, ~42%% of official 20.29 deg)")
    ap.add_argument("--r1-deg", type=float, default=0.0, help="Home row tilt deg (default: 0.0)")
    ap.add_argument("--r2-deg", type=float, default=-7.0, help="Bottom row tilt deg (default: -7.0, ~35%% of official 20.29 deg)")
    ap.add_argument("--case-pitch-deg", type=float, default=0.0, help="Front-back case pitch compensation deg (default: 0.0)")
    ap.add_argument("--dish", type=float, default=0.18, help="Home row extra saddle dish depth mm (default: 0.18)")
    ap.add_argument("--thumb-roll", type=float, default=0.20, help="Thumb front edge roll drop mm (default: 0.20)")
    ap.add_argument("--rate-idr", type=int, default=3500, help="Resin price per ml in IDR (default: 3500)")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Compensate row angles for front-back case pitch, safely clamped
    r0_eff = clamp(args.r0_deg - args.case_pitch_deg, -12.0, 14.0)
    r1_eff = clamp(args.r1_deg - args.case_pitch_deg, -12.0, 14.0)
    r2_eff = clamp(args.r2_deg - args.case_pitch_deg, -12.0, 14.0)

    # Auto lift keeps center wall thickness comfortably above 1.25 mm even at steeper tilts
    r0_lift = 0.35 + abs(math.tan(math.radians(r0_eff))) * 4.2
    r1_lift = 0.28 + abs(math.tan(math.radians(r1_eff))) * 4.0
    r2_lift = 0.35 + abs(math.tan(math.radians(r2_eff))) * 4.2

    print(
        f"Calibration: R0={r0_eff:+.2f} deg (lift +{r0_lift:.2f}), "
        f"R1={r1_eff:+.2f} deg (lift +{r1_lift:.2f}), "
        f"R2={r2_eff:+.2f} deg (lift +{r2_lift:.2f}), "
        f"case_pitch={args.case_pitch_deg:+.2f} deg"
    )

    results = []

    results.append(build_variant(
        "01_R0_TopRow_x12.stl",
        "Choc_Stem_Choc_Size_Saddle.stl",
        12,
        "ALPHA",
        lambda x, y, z: r0_lift + y * math.tan(math.radians(r0_eff)) + radial_dish(x, y, args.dish * 0.78),
    ))

    results.append(build_variant(
        "02_R1_HomeRow_x10.stl",
        "Choc_Stem_Choc_Size_Saddle.stl",
        10,
        "ALPHA",
        lambda x, y, z: r1_lift + y * math.tan(math.radians(r1_eff)) + radial_dish(x, y, args.dish),
    ))

    def homing_fj(x: float, y: float, z: float) -> float:
        dot = 0.42 * math.exp(-((x / 1.15) ** 2 + ((y + 0.6) / 1.05) ** 2))
        return r1_lift + y * math.tan(math.radians(r1_eff)) + radial_dish(x, y, args.dish * 0.88) + dot * top_feature_mask(z)

    results.append(build_variant(
        "03_R1_Homing_FJ_x2.stl",
        "Choc_Stem_Choc_Size_Saddle_Homing.stl",
        2,
        "ACCENT",
        homing_fj,
    ))

    results.append(build_variant(
        "04_R2_BotRow_x10.stl",
        "Choc_Stem_Choc_Size_Saddle.stl",
        10,
        "ALPHA",
        lambda x, y, z: r2_lift + y * math.tan(math.radians(r2_eff)) + radial_dish(x, y, args.dish * 0.78),
    ))

    def thumb_outer(x: float, y: float, z: float) -> float:
        roll = 0.35 - args.thumb_roll * smoothstep(-6.0, 2.0, -y)
        d = dist_to_segment(x, y, -2.6, -1.2, 2.6, -1.2)
        groove = -0.26 * math.exp(-((d / 0.52) ** 2))
        return roll + groove * top_feature_mask(z)

    results.append(build_variant(
        "05_Thumb_Outer_x4.stl",
        "Choc_Stem_Choc_Size_Thumb.stl",
        4,
        "ACCENT",
        thumb_outer,
    ))

    def thumb_chevron(x: float, y: float, z: float) -> float:
        roll = 0.35 - args.thumb_roll * smoothstep(-6.0, 2.0, -y)
        d1 = dist_to_segment(x, y, -3.2, -1.8, 0.0, 0.6)
        d2 = dist_to_segment(x, y, 0.0, 0.6, 3.2, -1.8)
        groove = -0.34 * math.exp(-((min(d1, d2) / 0.56) ** 2))
        return roll + groove * top_feature_mask(z)

    results.append(build_variant(
        "06_Thumb_Main_Chevron_x2.stl",
        "Choc_Stem_Choc_Size_Thumb.stl",
        2,
        "ACCENT",
        thumb_chevron,
    ))

    total_qty = sum(r["qty"] for r in results)
    pure_ml = sum(r["qty"] * r["ml"] for r in results)
    est_ml_low = pure_ml * 1.28
    est_ml_high = pure_ml * 1.55
    print(f"\nTOTAL: {total_qty} pcs | pure_vol={pure_ml:.2f} ml")
    print(f"EST CHITUBOX (+28%..+55% support): {est_ml_low:.1f} - {est_ml_high:.1f} ml")
    print(f"EST COST (@ Rp{args.rate_idr:,}/ml): Rp{est_ml_low*args.rate_idr:,.0f} - Rp{est_ml_high*args.rate_idr:,.0f}")


if __name__ == "__main__":
    main()
