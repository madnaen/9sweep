"""
Parametric geometry modifier for naen-lame v1 (Chocofi 36-key Choc v1 keycaps).

Builds on official KLP Lame "Choc Stem + Choc Size" STLs (braindefender/KLP-Lame-Keycaps).
Guarantees:
- Lower body, inner ceiling, and fragile Choc v1 stem (Z <= 3.35 mm) are 0.000 mm untouched.
- Outer X/Y footprint stays strictly <= 17.5 x 16.5 mm (safe for 18 x 17 mm Choc spacing).
- Top face sculpting uses C1 smoothstep masks and recomputes outward triangle normals.
"""

from __future__ import annotations

import math
import pathlib
import struct
from typing import Callable, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
SRC_DIR = ROOT / "klp-lame"
OUT_DIR = ROOT / "naen-lame-v1"

Z_LOCK = 3.35  # Strictly above max_cavity_ceiling (3.30 mm)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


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
        dz = dz_fn(x, y, z) * w
        nz = z + dz
        out.append((x, y, nz))
    # Verify exact lock
    for (ox, oy, oz), (nx, ny, nz) in zip(src_verts, out):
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
    cx, cy = ax + t * abx, ay + t * aby
    return math.hypot(px - cx, py - cy)


def top_feature_mask(z: float) -> float:
    # Restrict fine tactile grooves/bumps strictly to outer upper face (far from cavity)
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
    out_path = OUT_DIR / name
    write_stl(out_path, out_verts, f"naen-lame v1 {name} (base: {src_name})")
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


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    # 1. R0 Top Row (10 active + 2 spare = 12 pcs): slopes toward user (-Y lower, +Y higher)
    results.append(build_variant(
        "01_R0_TopRow_x12.stl",
        "Choc_Stem_Choc_Size_Saddle.stl",
        12,
        "ALPHA",
        lambda x, y, z: 0.55 + y * math.tan(math.radians(5.5)) + radial_dish(x, y, 0.14),
    ))

    # 2. R1 Home Row (8 active + 2 spare = 10 pcs): neutral balanced saddle dish
    results.append(build_variant(
        "02_R1_HomeRow_x10.stl",
        "Choc_Stem_Choc_Size_Saddle.stl",
        10,
        "ALPHA",
        lambda x, y, z: 0.28 + radial_dish(x, y, 0.18),
    ))

    # 3. R1 Homing F & J (2 pcs): official KLP homing base + tactile dot bump enhanced
    def homing_fj(x: float, y: float, z: float) -> float:
        dot = 0.42 * math.exp(-((x / 1.15) ** 2 + ((y + 0.6) / 1.05) ** 2))
        return 0.28 + radial_dish(x, y, 0.16) + dot * top_feature_mask(z)

    results.append(build_variant(
        "03_R1_Homing_FJ_x2.stl",
        "Choc_Stem_Choc_Size_Saddle_Homing.stl",
        2,
        "ACCENT",
        homing_fj,
    ))

    # 4. R2 Bottom Row (10 pcs): slopes gently upward toward curled finger (-Y higher, +Y lower)
    results.append(build_variant(
        "04_R2_BotRow_x10.stl",
        "Choc_Stem_Choc_Size_Saddle.stl",
        10,
        "ALPHA",
        lambda x, y, z: 0.50 - y * math.tan(math.radians(5.0)) + radial_dish(x, y, 0.14),
    ))

    # 5. Thumb Outer (4 pcs): Thumb roll + minimal horizontal dash deboss
    def thumb_outer(x: float, y: float, z: float) -> float:
        roll = 0.35 - 0.18 * smoothstep(-6.0, 2.0, -y)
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

    # 6. Thumb Main Chevron (2 pcs, SPC & BSPC): signature naen-sweep tactile chevron deboss
    def thumb_chevron(x: float, y: float, z: float) -> float:
        roll = 0.35 - 0.18 * smoothstep(-6.0, 2.0, -y)
        d1 = dist_to_segment(x, y, -3.2, -1.8, 0.0, 0.6)
        d2 = dist_to_segment(x, y, 0.0, 0.6, 3.2, -1.8)
        d = min(d1, d2)
        groove = -0.34 * math.exp(-((d / 0.56) ** 2))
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
    print(f"EST COST (@ Rp3.500/ml): Rp{est_ml_low*3500:,.0f} - Rp{est_ml_high*3500:,.0f}")


if __name__ == "__main__":
    main()
