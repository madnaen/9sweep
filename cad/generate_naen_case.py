"""
Parametric custom tenting wedge generator for naen-sweep (Chocofi 36-key v1 case).

Slices the exact outer contour directly from cad/chocofi/bottom.stl (leaving the
upstream top.stl & bottom.stl 0.000 mm untouched for guaranteed PCB/switch fit).

Produces watertight, support-free FDM PETG cradle wedges in cad/naen-case-v1/:
- naen_wedge_10deg_LEFT.stl  / RIGHT.stl  (daily ergonomic sweet spot)
- naen_wedge_18deg_LEFT.stl  / RIGHT.stl  (deep coding session angle)

Each wedge features:
- Dead-flat Z=0 bottom for clean bed adhesion (zero supports needed).
- Exact Chocofi contour + 0.45 mm slip-fit pocket.
- 2.20 mm thick, 2.40 mm tall perimeter cradle rim so bottom.stl cannot slide off.
- Verified 2-manifold watertight mesh (every directed edge has exact opposite edge).
- Separate LEFT and RIGHT STL files so the print shop cannot accidentally skip mirroring.
"""

from __future__ import annotations

import argparse
import math
import pathlib
import struct
from typing import Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
BOTTOM_STL = ROOT / "chocofi" / "bottom.stl"
OUT_DIR = ROOT / "naen-case-v1"

Pt2 = Tuple[float, float]
Pt3 = Tuple[float, float, float]
Tri = Tuple[Pt3, Pt3, Pt3]


def slice_outer_loop(path: pathlib.Path, z_plane: float) -> List[Pt2]:
    data = path.read_bytes()
    n_tri = struct.unpack("<I", data[80:84])[0]
    segs: List[Tuple[Pt2, Pt2]] = []
    offset = 84
    for _ in range(n_tri):
        v = struct.unpack_from("<9f", data, offset + 12)
        offset += 50
        tri = ((v[0], v[1], v[2]), (v[3], v[4], v[5]), (v[6], v[7], v[8]))
        pts: List[Pt2] = []
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            za, zb = a[2] - z_plane, b[2] - z_plane
            if (za <= 0.0 < zb) or (zb <= 0.0 < za):
                t = -za / (zb - za)
                pts.append((round(a[0] + t * (b[0] - a[0]), 3), round(a[1] + t * (b[1] - a[1]), 3)))
        if len(pts) == 2 and pts[0] != pts[1]:
            segs.append((pts[0], pts[1]))

    snap = lambda p: (round(p[0], 2), round(p[1], 2))
    adj: Dict[Pt2, List[Pt2]] = {}
    for a, b in segs:
        ka, kb = snap(a), snap(b)
        if ka == kb:
            continue
        adj.setdefault(ka, []).append(kb)
        adj.setdefault(kb, []).append(ka)

    visited = set()
    loops: List[Tuple[float, float, List[Pt2]]] = []
    for start in adj:
        if start in visited:
            continue
        loop = [start]
        visited.add(start)
        prev = None
        cur = start
        while True:
            nxts = [p for p in adj.get(cur, []) if p != prev]
            if not nxts:
                break
            nxt = nxts[0]
            if nxt == start or nxt in visited:
                break
            loop.append(nxt)
            visited.add(nxt)
            prev, cur = cur, nxt
        if len(loop) >= 10:
            signed = sum(
                loop[i][0] * loop[(i + 1) % len(loop)][1] - loop[(i + 1) % len(loop)][0] * loop[i][1]
                for i in range(len(loop))
            ) / 2.0
            loops.append((abs(signed), signed, loop))

    loops.sort(key=lambda item: -item[0])
    _, signed, best = loops[0]
    if signed < 0:
        best.reverse()
    return best


def rdp(pts: List[Pt2], eps: float) -> List[Pt2]:
    if len(pts) <= 2:
        return pts
    ax, ay = pts[0]
    bx, by = pts[-1]
    dx, dy = bx - ax, by - ay
    denom = math.hypot(dx, dy)
    max_d = -1.0
    idx = 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        dist = math.hypot(px - ax, py - ay) if denom < 1e-9 else abs(dy * px - dx * py + bx * ay - by * ax) / denom
        if dist > max_d:
            max_d = dist
            idx = i
    if max_d > eps:
        return rdp(pts[: idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def simplify_closed(poly: List[Pt2], eps: float = 0.25) -> List[Pt2]:
    far = max(range(1, len(poly)), key=lambda i: (poly[i][0] - poly[0][0]) ** 2 + (poly[i][1] - poly[0][1]) ** 2)
    a = rdp(poly[: far + 1], eps)
    b = rdp(poly[far:] + [poly[0]], eps)
    return a[:-1] + b[:-1]


def offset_ccw(poly: List[Pt2], dist: float) -> List[Pt2]:
    n = len(poly)
    out: List[Pt2] = []
    for i in range(n):
        p_prev = poly[(i - 1) % n]
        p_cur = poly[i]
        p_next = poly[(i + 1) % n]
        e1x, e1y = p_cur[0] - p_prev[0], p_cur[1] - p_prev[1]
        e2x, e2y = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
        l1 = math.hypot(e1x, e1y) or 1.0
        l2 = math.hypot(e2x, e2y) or 1.0
        # Outward normal for CCW polygon edge (ex, ey) is (ey, -ex)
        n1x, n1y = e1y / l1, -e1x / l1
        n2x, n2y = e2y / l2, -e2x / l2
        bx, by = n1x + n2x, n1y + n2y
        bl = math.hypot(bx, by)
        if bl < 1e-6:
            out.append((p_cur[0] + n1x * dist, p_cur[1] + n1y * dist))
        else:
            bx /= bl
            by /= bl
            cos_h = max(0.35, bx * n1x + by * n1y)
            scale = min(dist / cos_h, dist * 2.2)
            out.append((p_cur[0] + bx * scale, p_cur[1] + by * scale))
    return out


def triangulate_ccw(poly: List[Pt2]) -> List[Tuple[int, int, int]]:
    def area2(a: Pt2, b: Pt2, c: Pt2) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p: Pt2, a: Pt2, b: Pt2, c: Pt2) -> bool:
        s1 = area2(a, b, p)
        s2 = area2(b, c, p)
        s3 = area2(c, a, p)
        return (s1 >= -1e-9 and s2 >= -1e-9 and s3 >= -1e-9)

    idxs = list(range(len(poly)))
    tris: List[Tuple[int, int, int]] = []
    guard = 0
    while len(idxs) > 3 and guard < 2000:
        guard += 1
        clipped = False
        m = len(idxs)
        for i in range(m):
            ia, ib, ic = idxs[(i - 1) % m], idxs[i], idxs[(i + 1) % m]
            a, b, c = poly[ia], poly[ib], poly[ic]
            if area2(a, b, c) <= 1e-6:
                continue
            if any(inside(poly[idxs[j]], a, b, c) for j in range(m) if idxs[j] not in (ia, ib, ic)):
                continue
            tris.append((ia, ib, ic))
            idxs.pop(i)
            clipped = True
            break
        if not clipped:
            raise RuntimeError("Ear-clipping failed on polygon")
    if len(idxs) == 3:
        tris.append((idxs[0], idxs[1], idxs[2]))
    return tris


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
        struct.pack_into("<12fH", buf, off, n[0], n[1], n[2], a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], 0)
        off += 50
    path.write_bytes(buf)


def build_wedge_mesh(
    inner_poly: List[Pt2],
    outer_poly: List[Pt2],
    angle_deg: float,
    min_h: float,
    rim_h: float,
    mirror_x: bool,
) -> List[Tri]:
    """
    Build a strictly watertight 2-manifold wedge mesh using matched vertex rings:
      - Bottom cap: outer_poly at Z = 0 (CW / normal -Z)
      - Outer vertical wall: outer_poly from Z = 0 to z_rim(x)
      - Rim top strip: outer_poly to inner_poly at z_rim(x)
      - Inner lip vertical wall: inner_poly from z_rim(x) down to z_seat(x)
      - Sloped cradle seat: inner_poly at z_seat(x) (CCW / normal +Z tilted)
    """
    assert len(inner_poly) == len(outer_poly)
    n = len(inner_poly)
    xs = [p[0] for p in outer_poly]
    min_x = min(xs)
    slope = math.tan(math.radians(angle_deg))

    z_seat = lambda x: min_h + (x - min_x) * slope
    z_rim = lambda x: z_seat(x) + rim_h

    # Center coordinates around (0, 0) cleanly for FDM slicer placement
    cx = (min(xs) + max(xs)) / 2.0
    ys = [p[1] for p in outer_poly]
    cy = (min(ys) + max(ys)) / 2.0

    def map_pt(p: Pt2, z: float) -> Pt3:
        x = -(p[0] - cx) if mirror_x else (p[0] - cx)
        return (round(x, 4), round(p[1] - cy, 4), round(z, 4))

    ob = [map_pt(p, 0.0) for p in outer_poly]
    ot = [map_pt(p, z_rim(p[0])) for p in outer_poly]
    it = [map_pt(p, z_rim(p[0])) for p in inner_poly]
    ib = [map_pt(p, z_seat(p[0])) for p in inner_poly]

    tris: List[Tri] = []

    def add_tri(a: Pt3, b: Pt3, c: Pt3) -> None:
        # Mirroring X flips winding; swap b/c to keep outward CCW normals
        tris.append((a, c, b) if mirror_x else (a, b, c))

    # Bottom flat face (outer_poly at Z=0, normal down -> reverse CCW)
    for i, j, k in triangulate_ccw(outer_poly):
        add_tri(ob[i], ob[k], ob[j])

    # Inner cradle sloped seat (inner_poly at z_seat, normal up/sloped -> CCW)
    for i, j, k in triangulate_ccw(inner_poly):
        add_tri(ib[i], ib[j], ib[k])

    # Perimeter strips sharing exact vertex indices (guarantees watertight manifold!)
    for i in range(n):
        j = (i + 1) % n
        # Outer wall (Z=0 -> z_rim)
        add_tri(ob[i], ob[j], ot[j])
        add_tri(ob[i], ot[j], ot[i])
        # Rim top ring (outer_poly -> inner_poly at z_rim)
        add_tri(ot[i], ot[j], it[j])
        add_tri(ot[i], it[j], it[i])
        # Inner lip wall (z_rim -> z_seat facing inward)
        add_tri(it[i], it[j], ib[j])
        add_tri(it[i], ib[j], ib[i])

    return tris


def check_manifold_and_volume(tris: List[Tri]) -> Tuple[int, float, Tuple[float, float, float]]:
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
    bad = 0
    for (u, v), cnt in edge_count.items():
        if cnt != 1 or edge_count.get((v, u), 0) != 1:
            bad += 1
    return bad, vol6 / 6.0 / 1000.0, (maxx - minx, maxy - miny, maxz - minz)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate watertight Chocofi tenting cradle wedges.")
    ap.add_argument("--angles", default="10,18", help="Comma-separated tenting angles in deg (default: 10,18)")
    ap.add_argument("--min-h", type=float, default=3.2, help="Minimum outer edge base height mm (default: 3.2)")
    ap.add_argument("--clearance", type=float, default=0.45, help="Slip-fit gap around bottom.stl mm (default: 0.45)")
    ap.add_argument("--rim-w", type=float, default=2.2, help="Cradle rim wall thickness mm (default: 2.2)")
    ap.add_argument("--rim-h", type=float, default=2.4, help="Cradle rim lip height above seat mm (default: 2.4)")
    ap.add_argument("--rate-petg", type=int, default=480, help="PETG price per gram IDR (default: 480)")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_loop = slice_outer_loop(BOTTOM_STL, -1.5)
    base_poly = simplify_closed(raw_loop, 0.25)
    inner_poly = offset_ccw(base_poly, args.clearance)
    outer_poly = offset_ccw(base_poly, args.clearance + args.rim_w)

    angles = [float(a.strip()) for a in args.angles.split(",") if a.strip()]
    print(f"Base contour: {len(base_poly)} pts (sliced from {BOTTOM_STL.name} @ z=-1.5mm)")
    print(f"Cradle clearance={args.clearance:.2f}mm, rim={args.rim_w:.2f}mm x {args.rim_h:.2f}mm, min_h={args.min_h:.2f}mm\n")

    for ang in angles:
        tag = f"{int(ang)}" if ang.is_integer() else str(ang).replace(".", "p")
        for side, mirror in (("LEFT", False), ("RIGHT", True)):
            fname = f"naen_wedge_{tag}deg_{side}.stl"
            tris = build_wedge_mesh(inner_poly, outer_poly, ang, args.min_h, args.rim_h, mirror)
            bad_edges, signed_vol_cm3, dims = check_manifold_and_volume(tris)
            assert bad_edges == 0, f"{fname}: non-manifold edges = {bad_edges}"
            assert signed_vol_cm3 > 0, f"{fname}: inverted normals (vol={signed_vol_cm3:.2f})"
            write_stl(OUT_DIR / fname, tris, f"naen-sweep wedge {tag}deg {side} (watertight PETG)")
            # Realistic PETG weight estimate @ 3 walls + 12% gyroid infill (~32% solid equivalent)
            est_g = signed_vol_cm3 * 1.27 * 0.30
            print(
                f"{fname:28s} | tris={len(tris):3d} | bad_edges={bad_edges} | "
                f"{dims[0]:.1f}x{dims[1]:.1f}x{dims[2]:.1f} mm | "
                f"solid={signed_vol_cm3:.1f} cm3 | est_PETG~{est_g:.0f}g (~Rp{est_g*args.rate_petg:,.0f})"
            )


if __name__ == "__main__":
    main()
