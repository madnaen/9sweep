"""Validate 9sweep v3 MX spec: bounds, clearances, pin uniqueness, matrix integrity."""

import math
import sys
import spec


def corners(cx: float, cy: float, w: float, h: float, deg: float):
    # KiCad Y-down CCW rotation convention: x' = x*cos + y*sin, y' = -x*sin + y*cos
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [
        (cx + dx * ca + dy * sa, cy - dx * sa + dy * ca)
        for dx, dy in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    ]


def sat_gap(c1, c2) -> float:
    best = -1e9
    for poly in (c1, c2):
        for i in range(4):
            p1, p2 = poly[i], poly[(i + 1) % 4]
            nx, ny = -(p2[1] - p1[1]), (p2[0] - p1[0])
            ln = math.hypot(nx, ny)
            nx, ny = nx / ln, ny / ln
            s1 = [p[0] * nx + p[1] * ny for p in c1]
            s2 = [p[0] * nx + p[1] * ny for p in c2]
            best = max(best, max(min(s2) - max(s1), min(s1) - max(s2)))
    return best


def main():
    pins = spec.MCU_LEFT_ROW + spec.MCU_RIGHT_ROW
    pnums = [p[0] for p in pins]
    assert len(pnums) == 24 and len(set(pnums)) == 24, "MCU pins not unique 24/24"
    print(f"MCU pins assigned: {len(pnums)}/24 (all unique)")
    non_gnd = [p[2] for p in pins if p[2] != "GND"]
    assert len(non_gnd) == len(set(non_gnd)), "Duplicate MCU non-GND nets"
    print(f"MCU non-GND nets:  {len(non_gnd)} (all unique)")

    rc = [(k.row, k.col) for k in spec.KEYS]
    assert len(rc) == 18 and len(set(rc)) == 18
    print(f"Matrix switches:   {len(rc)} unique (row,col) slots")

    print(f"Board size: {spec.BOARD_W:.2f} x {spec.BOARD_H:.2f} mm (<=100x100: {spec.BOARD_W <= 100 and spec.BOARD_H <= 100})")

    oob = []
    for k in spec.KEYS:
        for x, y in corners(k.x, k.y, 14.0, 14.0, k.rot_deg):
            if x < 0.8 or x > spec.BOARD_W - 0.8 or y < 0.8 or y > spec.BOARD_H - 0.8:
                oob.append((k.name, round(x, 2), round(y, 2)))
    print("Cutout out-of-bounds (<0.8mm margin):", oob)

    min_gap = 1e9
    issues = []
    for i in range(len(spec.KEYS)):
        for j in range(i + 1, len(spec.KEYS)):
            k1, k2 = spec.KEYS[i], spec.KEYS[j]
            g = sat_gap(
                corners(k1.x, k1.y, spec.KEYCAP_W, spec.KEYCAP_H, k1.rot_deg),
                corners(k2.x, k2.y, spec.KEYCAP_W, spec.KEYCAP_H, k2.rot_deg),
            )
            min_gap = min(min_gap, g)
            if g < 0.45:
                issues.append((k1.name, k2.name, round(g, 3)))
    print(f"Min pairwise keycap gap (18.0x18.0): {min_gap:.3f} mm")
    print("Clearance issues (<0.45mm):", issues)

    mh_issues = []
    for hname, hx, hy in spec.MOUNT_HOLES:
        for k in spec.KEYS:
            for x, y in corners(k.x, k.y, 14.0, 14.0, k.rot_deg):
                d = math.hypot(hx - x, hy - y)
                if d < 2.2:
                    mh_issues.append((hname, k.name, round(d, 2)))
    print("Mount hole vs cutout issues (<2.2mm):", mh_issues)

    # Check M0 cap top vs top SMD zone
    m0 = [k for k in spec.KEYS if k.name == "M0"][0]
    print(f"M0 cap top Y: {m0.y - spec.KEYCAP_H/2:.2f} mm (support SMD y=11.8 max)")
    if oob or issues or mh_issues or spec.BOARD_W > 100 or spec.BOARD_H > 100:
        sys.exit(1)


if __name__ == "__main__":
    main()
