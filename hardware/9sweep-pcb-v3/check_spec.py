"""Sanity-check 9sweep v3 spec.py geometry, keycap gaps, and pin uniqueness."""
import math
import sys
sys.path.insert(0, "/Users/mac/Developer/OpenSource/naen-sweep/hardware/9sweep-pcb-v3")
import spec

def rect(cx, cy, w, h, deg=0.0):
    a = math.radians(-deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + sx*ca - sy*sa, cy + sx*sa + sy*ca)
            for sx, sy in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]

def sat_gap(A, B):
    sep = -999.0
    for poly in (A, B):
        for k in range(len(poly)):
            x1, y1 = poly[k]
            x2, y2 = poly[(k+1) % len(poly)]
            nx, ny = -(y2-y1), (x2-x1)
            L = math.hypot(nx, ny)
            nx, ny = nx/L, ny/L
            ap = [p[0]*nx + p[1]*ny for p in A]
            bp = [p[0]*nx + p[1]*ny for p in B]
            sep = max(sep, max(min(bp)-max(ap), min(ap)-max(bp)))
    return sep

# 1. Verify pin uniqueness on MCU
seen_pins = {}
for pnum, lbl, net in spec.MCU_LEFT_ROW + spec.MCU_RIGHT_ROW:
    assert pnum not in seen_pins, f"Duplicate MCU pin {pnum}"
    seen_pins[pnum] = net
print(f"MCU pins assigned: {len(seen_pins)}/24 (all unique)")
non_gnd = [n for n in seen_pins.values() if n != "GND"]
assert len(non_gnd) == len(set(non_gnd)), "Duplicate non-GND MCU net!"
print(f"MCU non-GND nets:  {len(non_gnd)} (all unique)")

# 2. Verify all 18 matrix slots are unique
slots = [(k.row, k.col) for k in spec.KEYS]
assert len(slots) == 18 and len(set(slots)) == 18, "Duplicate matrix slot!"
print(f"Matrix switches:   {len(slots)} unique (row,col) slots")

# 3. Verify all component envelopes fit inside [0..BOARD_W, 0..BOARD_H] with zero overlap
items = [(k.name, rect(k.x, k.y, spec.KEYCAP_W, spec.KEYCAP_H, k.rot_deg)) for k in spec.KEYS]
extras = [
    ("MCU_BAY",  rect(spec.MCU_CX, spec.MCU_CY, 33.0, 19.4)),
    ("OLED_HDR", rect(spec.OLED_CX, spec.OLED_CY, 10.6, 3.0)),
    ("EXP_2x4",  rect(spec.EXP_CX, spec.EXP_CY, 10.8, 5.6)),
    ("ENC_EC11", rect(spec.ENC_CX, spec.ENC_CY, 14.0, 13.0)),
    ("BAT_PADS", rect(spec.BAT_CX, spec.BAT_CY, 9.0, 4.8)),
    ("RST_SW",   rect(spec.RST_CX, spec.RST_CY, 8.6, 4.0)),
    ("PWR_SW",   rect(spec.PWR_CX, spec.PWR_CY, 7.6, 3.8)),
    ("Q1_FET",   rect(spec.FET_CX, spec.FET_CY, 3.6, 3.2)),
    ("JP1_BYP",  rect(spec.JP_BYP_CX, spec.JP_BYP_CY, 3.2, 2.2)),
    ("R1_100K",  rect(spec.RPU_CX, spec.RPU_CY, 3.4, 2.0)),
    ("R2_SDA",   rect(spec.RSDA_CX, spec.RSDA_CY, 3.4, 2.0)),
    ("R3_SCL",   rect(spec.RSCL_CX, spec.RSCL_CY, 3.4, 2.0)),
    ("C1_100N",  rect(spec.CAP_CX, spec.CAP_CY, 3.4, 2.0)),
    ("JP2_O1",   rect(spec.JP_O1_CX, spec.JP_O1_CY, 4.0, 2.0)),
    ("JP3_O2",   rect(spec.JP_O2_CX, spec.JP_O2_CY, 4.0, 2.0)),
    ("TP_IRQ",   rect(spec.TP_IRQ_CX, spec.TP_IRQ_CY, 2.6, 2.6)),
    ("TP_BPLUS", rect(spec.TP_BPLUS_CX, spec.TP_BPLUS_CY, 2.6, 2.6)),
]
all_items = items + extras

# Check board bounds
oob = []
for name, poly in all_items:
    for x, y in poly:
        if x < 0.8 or x > spec.BOARD_W - 0.8 or y < 0.8 or y > spec.BOARD_H - 0.8:
            oob.append((name, round(x,2), round(y,2)))
            break
print(f"Board size: {spec.BOARD_W:.2f} x {spec.BOARD_H:.2f} mm (<=100x100: {spec.BOARD_W<=100 and spec.BOARD_H<=100})")
print(f"Out-of-bounds (<0.8mm margin): {oob}")

# Check overlaps
bad = []
min_gap = 999.0
for i in range(len(all_items)):
    for j in range(i+1, len(all_items)):
        g = sat_gap(all_items[i][1], all_items[j][1])
        if g < min_gap:
            min_gap = g
        if g < 0.45:
            bad.append((all_items[i][0], all_items[j][0], round(g, 2)))
print(f"Min pairwise gap: {min_gap:.2f} mm")
print(f"Clearance issues (<0.45mm): {bad}")

# Check mount holes vs all envelopes
hbad = []
for hn, hx, hy in spec.MOUNT_HOLES:
    hp = rect(hx, hy, 4.4, 4.4)
    for name, poly in all_items:
        g = sat_gap(hp, poly)
        if g < 0.0:
            hbad.append((hn, name, round(g, 2)))
print(f"Mount hole clearances (<0 vs 4.4mm boss): {hbad}")
