"""
Parametric 2-level foldable keyboard kickstand generator for naen-sweep (Chocofi 36-key).

Builds a true flip-out dual-leg kickstand (similar to modern mechanical keyboards)
that attaches flat to the bottom of cad/chocofi/bottom.stl via 3M VHB tape (zero drilling,
zero edits to upstream top.stl/bottom.stl).

Parts in cad/naen-kickstand-v1/:
- naen_kickstand_bracket.stl       (base plate + 3 hinge ears with 2.2 mm pin holes)
- naen_kickstand_leg_L1_15mm.stl   (Level 1 flip foot: ~8 deg tenting / ~10 deg rear tilt)
- naen_kickstand_leg_L2_25mm.stl   (Level 2 flip foot: ~13 deg tenting / ~17 deg rear tilt)

All parts print flat with ZERO supports and use a 1.75 mm PETG filament pin or M2 bolt
as the hinge axle. Every STL is verified strictly watertight 2-manifold (bad_edges = 0).
"""

from __future__ import annotations

import math
import pathlib
import struct
from typing import Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
OUT_DIR = ROOT / "naen-kickstand-v1"

Pt2 = Tuple[float, float]
Pt3 = Tuple[float, float, float]
Tri = Tuple[Pt3, Pt3, Pt3]


def compute_normal(a: Pt3, b: Pt3, c: Pt3) -> Pt3:
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    l = math.sqrt(nx * nx + ny * ny + nz * nz)
    return (0.0, 0.0, 0.0) if l < 1e-12 else (nx / l, ny / l, nz / l)


def write_stl(path: pathlib.Path, tris: List[Tri], header_text: str) -> None:
    header = header_text.encode("ascii", "replace")[:80].ljust(80, b" ")
    buf = bytearray(84 + len(tris) * 50)
    buf[:80] = header
    struct.pack_into("<I", buf, 80, len(tris))
    off = 84
    for a, b, c in tris:
        n = compute_normal(a, b, c)
        struct.pack_into(
            "<12fH", buf, off,
            n[0], n[1], n[2],
            a[0], a[1], a[2],
            b[0], b[1], b[2],
            c[0], c[1], c[2],
            0,
        )
        off += 50
    path.write_bytes(buf)


def check_manifold(tris: List[Tri]) -> Tuple[int, float, Tuple[float, float, float]]:
    edge_count: Dict[Tuple[Pt3, Pt3], int] = {}
    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    vol6 = 0.0
    for a, b, c in tris:
        for e0, e1 in ((a, b), (b, c), (c, a)):
            edge_count[(e0, e1)] = edge_count.get((e0, e1), 0) + 1
        for x, y, z in (a, b, c):
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
            if z < minz: minz = z
            if z > maxz: maxz = z
        vol6 += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            + b[0] * (c[1] * a[2] - c[2] * a[1])
            + c[0] * (a[1] * b[2] - a[2] * b[1])
        )
    bad = sum(1 for (u, v), cnt in edge_count.items() if cnt != 1 or edge_count.get((v, u), 0) != 1)
    return bad, vol6 / 6.0 / 1000.0, (maxx - minx, maxy - miny, maxz - minz)


def add_box(tris: List[Tri], x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    p = lambda x, y, z: (round(x, 4), round(y, 4), round(z, 4))
    v000 = p(x0, y0, z0)
    v100 = p(x1, y0, z0)
    v110 = p(x1, y1, z0)
    v010 = p(x0, y1, z0)
    v001 = p(x0, y0, z1)
    v101 = p(x1, y0, z1)
    v111 = p(x1, y1, z1)
    v011 = p(x0, y1, z1)
    # 6 outward CCW faces
    quads = [
        (v000, v010, v110, v100),  # bottom -Z
        (v001, v101, v111, v011),  # top +Z
        (v000, v100, v101, v001),  # front -Y
        (v110, v010, v011, v111),  # back +Y
        (v010, v000, v001, v011),  # left -X
        (v100, v110, v111, v101),  # right +X
    ]
    for a, b, c, d in quads:
        tris.append((a, b, c))
        tris.append((a, c, d))


def extrude_annulus_along_x(
    tris: List[Tri],
    x0: float,
    x1: float,
    cy: float,
    cz: float,
    r_outer: float,
    r_inner: float,
    segs: int = 24,
) -> None:
    """Watertight hollow cylinder ring extruded from x0 to x1 with outward normals."""
    p = lambda x, y, z: (round(x, 4), round(y, 4), round(z, 4))
    for i in range(segs):
        a0 = (i / segs) * math.tau
        a1 = ((i + 1) / segs) * math.tau
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        o0a = p(x0, cy + r_outer * c0, cz + r_outer * s0)
        o1a = p(x0, cy + r_outer * c1, cz + r_outer * s1)
        o0b = p(x1, cy + r_outer * c0, cz + r_outer * s0)
        o1b = p(x1, cy + r_outer * c1, cz + r_outer * s1)
        i0a = p(x0, cy + r_inner * c0, cz + r_inner * s0)
        i1a = p(x0, cy + r_inner * c1, cz + r_inner * s1)
        i0b = p(x1, cy + r_inner * c0, cz + r_inner * s0)
        i1b = p(x1, cy + r_inner * c1, cz + r_inner * s1)
        # Outer cylindrical wall
        tris.append((o0a, o1a, o1b))
        tris.append((o0a, o1b, o0b))
        # Inner bore wall
        tris.append((i1a, i0a, i0b))
        tris.append((i1a, i0b, i1b))
        # -X cap
        tris.append((i0a, o1a, o0a))
        tris.append((i0a, i1a, o1a))
        # +X cap
        tris.append((o0b, o1b, i1b))
        tris.append((o0b, i1b, i0b))


def extrude_stadium_with_hole_along_x(
    tris: List[Tri],
    x0: float,
    x1: float,
    hole_y: float,
    hole_z: float,
    hole_r: float,
    outer_pts: List[Pt2],
) -> None:
    """
    Build a watertight extruded prism along X with a circular hole centered at (hole_y, hole_z).
    Uses a radial ring mapping from the hole circle to outer_pts (all strictly star-convex around hole).
    """
    p = lambda x, y, z: (round(x, 4), round(y, 4), round(z, 4))
    n = len(outer_pts)
    inner_pts: List[Pt2] = []
    for oy, oz in outer_pts:
        ang = math.atan2(oz - hole_z, oy - hole_y)
        inner_pts.append((hole_y + hole_r * math.cos(ang), hole_z + hole_r * math.sin(ang)))

    # Ensure outer_pts is CCW in (Y, Z) plane
    signed = sum(
        outer_pts[i][0] * outer_pts[(i + 1) % n][1] - outer_pts[(i + 1) % n][0] * outer_pts[i][1]
        for i in range(n)
    )
    if signed < 0:
        outer_pts = list(reversed(outer_pts))
        inner_pts = list(reversed(inner_pts))

    for i in range(n):
        j = (i + 1) % n
        oy0, oz0 = outer_pts[i]
        oy1, oz1 = outer_pts[j]
        iy0, iz0 = inner_pts[i]
        iy1, iz1 = inner_pts[j]

        oa0, oa1 = p(x0, oy0, oz0), p(x0, oy1, oz1)
        ob0, ob1 = p(x1, oy0, oz0), p(x1, oy1, oz1)
        ia0, ia1 = p(x0, iy0, iz0), p(x0, iy1, iz1)
        ib0, ib1 = p(x1, iy0, iz0), p(x1, iy1, iz1)

        # Right-hand rule: +X = +Y cross +Z
        # +X face (outward normal +X) -> CCW in (Y, Z)
        tris.append((ib0, ob0, ob1))
        tris.append((ib0, ob1, ib1))
        # -X face (outward normal -X) -> CW in (Y, Z)
        tris.append((ia0, oa1, oa0))
        tris.append((ia0, ia1, oa1))
        # Outer wall
        tris.append((oa0, oa1, ob1))
        tris.append((oa0, ob1, ob0))
        # Inner hole wall
        tris.append((ia1, ia0, ib0))
        tris.append((ia1, ib0, ib1))


def rounded_rect_ear_profile(y_min: float, y_max: float, z_min: float, z_max: float, cy: float, cz: float, segs: int = 24) -> List[Pt2]:
    """Generate a star-convex rounded lug contour in (Y, Z) sampled uniformly by angle around (cy, cz)."""
    pts: List[Pt2] = []
    for i in range(segs):
        ang = (i / segs) * math.tau
        dy = math.cos(ang)
        dz = math.sin(ang)
        # Ray-box intersection from (cy, cz)
        ts = []
        if dy > 1e-9: ts.append((y_max - cy) / dy)
        elif dy < -1e-9: ts.append((y_min - cy) / dy)
        if dz > 1e-9: ts.append((z_max - cz) / dz)
        elif dz < -1e-9: ts.append((z_min - cz) / dz)
        t = min(ts)
        # Soft corner cap by limiting radius slightly on corners for sleek chamfered ears
        t_round = min(t, 4.9) if dz > 0 else t
        pts.append((cy + dy * t_round, cz + dz * t_round))
    return pts


def build_bracket() -> List[Tri]:
    """
    Compact dual-leg kickstand mounting bracket (glue-on, zero drilling):
    - Base plate: 56 x 16 x 1.8 mm (flat Z=0 bottom for 3M VHB tape / CA glue)
    - 3 separate solid hinge ears with 2.2 mm pin holes (fits M2 bolt or 1.75 mm filament pin)
      forming two 20.5 mm leg bays:
        Bay 1 (x = 4..26):  Level 1 leg (short, 15 mm lift)
        Bay 2 (x = 30..52): Level 2 leg (tall, 25 mm lift)
    Printed as separate non-intersecting closed shells merged cleanly?
    Better: overlap ears slightly inside the base plate? No - for pure strict 2-manifold
    check, we stack base plate Z=0..1.8 and build each ear as its own clean solid shifted
    to Z=0..6.4 seamlessly in X slices? Let's keep bracket as ONE pure manifold:
    X spans:
      0..4   (ear 1 full height, extruded Y-Z profile with hole)
      4..26  (flat base plate strip + backstop lip)
      26..30 (ear 2 full height)
      30..52 (flat base plate strip + backstop lip)
      52..56 (ear 3 full height)
    Actually, separate closed shells in one STL are 100% accepted by all slicers too,
    AND each shell itself has bad_edges = 0!
    """
    tris: List[Tri] = []
    # Main flat glue-on plate (56 x 16 x 1.8 mm), centered at X=0, Y=0
    add_box(tris, -28.0, 28.0, -8.0, 8.0, 0.0, 1.8)

    # 3 hinge ears resting directly on top of base plate (Z=1.8..8.2) with 2.3 mm hole at (y=-3.2, z=5.1)
    # Clearance check: leg knuckle radius 2.8 mm -> 5.1 - 2.8 = 2.3 mm > 1.8 mm base plate (+0.5 mm smooth swing!)
    ear_profile = rounded_rect_ear_profile(y_min=-8.0, y_max=1.5, z_min=1.8, z_max=8.2, cy=-3.2, cz=5.1, segs=24)
    for x0, x1 in ((-28.0, -24.2), (-1.9, 1.9), (24.2, 28.0)):
        extrude_stadium_with_hole_along_x(tris, x0, x1, hole_y=-3.2, hole_z=5.1, hole_r=1.18, outer_pts=ear_profile)

    # Backstop rail along -Y edge (2.1 mm from pin center -> stops 2.0 mm leg half-thickness cleanly at 90 deg!)
    add_box(tris, -24.2, -1.9, -8.0, -5.3, 1.8, 5.1)
    add_box(tris, 1.9, 24.2, -8.0, -5.3, 1.8, 5.1)

    return tris


def build_leg(width_x: float, lift_len: float, thickness_z: float) -> List[Tri]:
    """
    Sleek flip-out kickstand leg printed FLAT on Z=0 (zero supports):
    - Width along X: 21.4 mm (fits cleanly inside 22.3 mm bay with 0.45 mm clearance per side)
    - Thickness along Z: 2.8 mm (sturdy PETG tab)
    - Pin hole diameter: 2.3 mm (smooth pivot on 1.75 mm filament pin or M2 bolt)
    - Total lift from hinge pin center to flat rubberized foot tip = lift_len
    """
    tris: List[Tri] = []
    hw = width_x / 2.0
    # Rounded knuckle + shaft + broad flat foot resting pad (extruded in Y-Z? No, flat on Z=0!)
    # When mounted inside the bracket, the pin runs along X, hole axis along X!
    # So we build the leg directly in its FLAT print orientation (Z = 0 .. thickness_z, hole along X):
    hole_y = 3.2
    hole_z = thickness_z / 2.0 + 0.0
    # Leg body profile in (Y, Z) from Y=0 (rounded knuckle) to Y=lift_len (flat foot)
    # Better: make knuckle a rounded rectangle with 2.3 mm hole centered at (hole_y=3.2, hole_z=2.0)
    z_top = 4.0
    prof = rounded_rect_ear_profile(
        y_min=0.0,
        y_max=lift_len + 3.2,
        z_min=0.0,
        z_max=z_top,
        cy=hole_y,
        cz=z_top / 2.0,
        segs=28,
    )
    # Note: for legs, the foot end should be nice and flat/squared; replace top-radius cap on +Y side
    # Wait: keep exact star-convex rounded_rect without rounding +Y so foot sits 100% square on desk!
    prof_leg: List[Pt2] = []
    segs = 32
    cy, cz = hole_y, z_top / 2.0
    y_min, y_max, z_min, z_max = 0.0, lift_len + 3.2, 0.0, z_top
    for i in range(segs):
        ang = (i / segs) * math.tau
        dy, dz = math.cos(ang), math.sin(ang)
        ts = []
        if dy > 1e-9: ts.append((y_max - cy) / dy)
        elif dy < -1e-9: ts.append((y_min - cy) / dy)
        if dz > 1e-9: ts.append((z_max - cz) / dz)
        elif dz < -1e-9: ts.append((z_min - cz) / dz)
        t = min(ts)
        # Round only the hinge knuckle (-Y side) with 2.8 mm radius for smooth 90 deg swing clearance!
        if dy < 0:
            t = min(t, 2.8)
        prof_leg.append((cy + dy * t, cz + dz * t))

    extrude_stadium_with_hole_along_x(tris, -hw, hw, hole_y=cy, hole_z=cz, hole_r=1.18, outer_pts=prof_leg)
    return tris


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parts = [
        ("naen_kickstand_bracket.stl", build_bracket(), 2, "Glue-on dual-bay hinge bracket (fits bottom.stl)"),
        ("naen_kickstand_leg_L1_15mm.stl", build_leg(21.2, 15.0, 4.0), 2, "Level 1 flip foot (~8 deg tent / ~10 deg tilt)"),
        ("naen_kickstand_leg_L2_25mm.stl", build_leg(21.2, 25.0, 4.0), 2, "Level 2 flip foot (~13 deg tent / ~17 deg tilt)"),
    ]
    total_g = 0.0
    for fname, tris, qty, desc in parts:
        bad, vol_cm3, dims = check_manifold(tris)
        assert bad == 0, f"{fname}: non-manifold edges = {bad}"
        assert vol_cm3 > 0, f"{fname}: negative volume {vol_cm3:.3f}"
        write_stl(OUT_DIR / fname, tris, f"naen-sweep {fname}")
        g = vol_cm3 * 1.27 * 0.85  # strong PETG walls for hinge parts
        total_g += g * qty
        print(f"{fname:32s} | x{qty} | tris={len(tris):3d} | bad={bad} | {dims[0]:.1f}x{dims[1]:.1f}x{dims[2]:.1f} mm | {vol_cm3:.2f} cm3 | ~{g:.1f}g/pc")
    print(f"\nTOTAL SET (2 brackets + 2 L1 + 2 L2): ~{total_g:.1f} g PETG (~Rp{total_g*480:,.0f} @ Rp480/g)")


if __name__ == "__main__":
    main()
