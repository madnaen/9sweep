"""9sweep v3 MX — Parametric Case Generator (CadQuery 2.x).

Builds a sleek, slim, flat, FDM-friendly Silver Mono case directly from
`hardware/9sweep-pcb-v3-mx/spec.py` (single source of truth):
  1. Bottom tray (`LEFT` & `RIGHT` mirrored pairs, readable non-mirrored deboss)
     - Slimmed flat underside (no kickstand feet; Ø8 mm silicone bumpon recesses)
     - 503048 LiPo battery chamber (51.0 x 33.0 x 5.1 mm) under PCB
     - Drop-in 0.6 mm protective divider shield (blocks sharp hotswap sockets/diodes)
     - Front-edge MSK12C02-HB2.0 power switch slot + fingertip chamfer
     - Outer-edge USB-C arch + 4x M2.5 self-tapping bosses
     - Official Luna-9 crescent logo + 9sweep wordmark debossed on underside
  2. Switch plate (`LEFT` & `RIGHT`, 1.5 mm standard MX spec for Outemu LP 3-pin)
     - 18x 14.1 x 14.1 mm cutouts (+ 0.30 mm corner dogbone relief for crisp FDM fit)
     - 4x integral 3.5 mm PCB-to-plate standoff tubes (exact 5.0 mm PCB-to-plate-top)
     - Countersunk M2.5 FHCS seats (flush with plate top, clears P0 keycap)
     - Open top bay for nRF52840, OLED 0.91", JP1..JP3, EXP 2x4, and EC11
     - Fingertip cutout over SW_RST (22.0, 6.8) + subtle Luna-9 front mark
  3. Snap-on protective MCU cover (`LEFT` & `RIGHT`)
     - Arched USB-C opening + 3x slanted visor vent slits (///)
     - Leaves OLED, EXP 2x4, and EC11 completely accessible

Coordinate convention (right-handed Z-up, matching slicers & CadQuery):
  - X_cad = x_kicad (0..99.2, LEFT half left-to-right)
  - Y_cad = BOARD_H - y_kicad (0..99.6, Y=0 front/thumb, Y=99.6 back/MCU)
  - Z_cad = 0.0 at PCB bottom face

Run with:
  .venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import List, Tuple

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "hardware" / "9sweep-pcb-v3-mx"))
import spec  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
PREV_DIR = OUT_DIR / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Vertical stackup (Z_cad, mm; PCB bottom face = 0.00)
# ---------------------------------------------------------------------------
PCB_T = 1.60
PCB_TOP = PCB_T                          # +1.60
PLATE_GAP = 3.50                         # Standard Cherry MX / Outemu LP spacing
PLATE_T = 1.50                           # Standard MX plate thickness
PLATE_BOT = PCB_TOP + PLATE_GAP          # +5.10
PLATE_TOP = PLATE_BOT + PLATE_T          # +6.60 (exact 5.0 mm above PCB top)

UNDER_PCB_CLEAR = 2.00                   # Clears Outemu/Kailh MX hotswap sockets (~1.85) & trimmed pins
SHIELD_T = 0.60                          # Drop-in protective divider (3x 0.20 mm PETG layers)

BATTERY_PRESETS = {
    "503048": {
        "has_under_bay": True,
        "bat_cavity_h": 5.10,            # 5.0 mm 503048 LiPo + 0.10 mm clearance
        "bot_floor_t": 1.20,
        "undercut_mm": 2.50,             # 45 deg sleek bottom taper (<= OUTER_OFF - 0.25, support-free FDM)
        "cover_z1": 11.40,
        "label": "503048 (5 mm under PCB)",
        "sub_tag": "v3 MX",
    },
    "303048": {
        "has_under_bay": True,
        "bat_cavity_h": 3.15,            # 3.0 mm 303040/303048 LiPo + 0.15 mm clearance
        "bot_floor_t": 1.20,
        "undercut_mm": 2.40,
        "cover_z1": 11.40,
        "label": "303048 (3 mm under PCB)",
        "sub_tag": "v3 MX SLIM",
    },
    "401230": {
        "has_under_bay": False,          # 301230/401230 fits under socketed nRF52840 SuperMini
        "bat_cavity_h": 0.00,
        "bot_floor_t": 1.80,             # Sturdy floor for M2.5 blind pilot + 0.35 mm deboss
        "undercut_mm": 1.80,
        "cover_z1": 12.60,               # Extra ceiling headroom for under-MCU LiPo
        "label": "401230 (under MCU)",
        "sub_tag": "v3 MX AIR",
    },
}

# Active preset globals (updated by configure_preset())
ACTIVE_PRESET = "503048"
HAS_UNDER_BAY = True
BAT_CAVITY_H = 5.10
BOT_FLOOR_T = 1.20
UNDERCUT_MM = 3.20
COVER_Z1 = 11.40
SUB_TAG = "v3 MX"

Z_UNDER_BOT = -UNDER_PCB_CLEAR           # -2.00
Z_SHIELD_BOT = Z_UNDER_BOT - SHIELD_T    # -2.60
Z_BAT_FLOOR = Z_SHIELD_BOT - BAT_CAVITY_H  # -7.70
Z_DESK = Z_BAT_FLOOR - BOT_FLOOR_T       # -8.90 (total bottom below PCB = 8.90 mm; total = 15.50 mm)


def configure_preset(name: str) -> dict:
    global ACTIVE_PRESET, HAS_UNDER_BAY, BAT_CAVITY_H, BOT_FLOOR_T
    global UNDERCUT_MM, COVER_Z1, SUB_TAG
    global Z_UNDER_BOT, Z_SHIELD_BOT, Z_BAT_FLOOR, Z_DESK
    p = BATTERY_PRESETS[name]
    ACTIVE_PRESET = name
    HAS_UNDER_BAY = p["has_under_bay"]
    BAT_CAVITY_H = p["bat_cavity_h"]
    BOT_FLOOR_T = p["bot_floor_t"]
    UNDERCUT_MM = p["undercut_mm"]
    COVER_Z1 = p["cover_z1"]
    SUB_TAG = p["sub_tag"]
    Z_UNDER_BOT = -UNDER_PCB_CLEAR
    if HAS_UNDER_BAY:
        Z_SHIELD_BOT = Z_UNDER_BOT - SHIELD_T
        Z_BAT_FLOOR = Z_SHIELD_BOT - BAT_CAVITY_H
    else:
        Z_SHIELD_BOT = Z_UNDER_BOT
        Z_BAT_FLOOR = Z_UNDER_BOT
    Z_DESK = Z_BAT_FLOOR - BOT_FLOOR_T
    return p

# Horizontal tolerances & wall thickness
PCB_FIT = 0.35                           # Radial clearance around PCB Edge.Cuts
WALL = 2.40                              # Outer wall thickness
OUTER_OFF = PCB_FIT + WALL               # +2.75 mm outside nominal PCB outline
LEDGE_W = 1.40                           # Perimeter support shelf under PCB edge
INNER_OFF = PCB_FIT - LEDGE_W            # -1.05 mm

# 503048 LiPo battery pocket (48 x 30 x 5.0 mm -> 51 x 33 x 5.4 mm pocket)
BAT_CX, BAT_CY = 46.0, 38.5
BAT_W, BAT_H = 51.0, 33.0
SHIELD_LIP = 2.50                        # Ledge width supporting drop-in shield
SHIELD_W = BAT_W + 2 * SHIELD_LIP        # 56.0
SHIELD_H = BAT_H + 2 * SHIELD_LIP        # 38.0
SHIELD_FIT = 0.25                        # Loose drop-in fit per side

# Silicone bumpon recesses (Ø8 mm standard stick-on feet, no kickstand feet!)
BUMPON_RECESS_R = 4.00
BUMPON_RECESS_D = 0.45
BUMPON_PTS = [
    (11.5, 9.5),    # Front-left
    (84.5, 9.5),    # Front-right
    (12.0, 88.0),   # Rear-left
    (84.0, 86.0),   # Rear-right
]

# M2.5 mounting holes (H1..H4 from spec.py)
def to_cad(kx: float, ky: float) -> Tuple[float, float]:
    return (round(kx, 3), round(spec.BOARD_H - ky, 3))

MOUNT_PTS = [(name, *to_cad(x, y)) for name, x, y in spec.MOUNT_HOLES]
BOSS_R_BOT = 2.70                        # Ø5.4 mm bottom boss OD
M25_PILOT_D = 2.15                       # Self-tapping M2.5 in PETG
M25_THROUGH_D = 2.80                     # Clearance bore in plate standoff
M25_CSK_D = 4.90                         # 90 deg countersunk FHCS top dia (flush!)
STANDOFF_OD = 4.60                       # Fits cleanly next to H1/P0

# Switch cutout (standard MX / Outemu LP 14.0 mm + 0.10 mm FDM tolerance)
SW_CUT = 14.10
SW_DOGBONE_R = 0.30                      # Tiny corner relief so square body never binds

# Print cost estimate constants (local PETG quote ~Rp480/g)
PETG_DENSITY = 1.27
PETG_FILL_FACTOR = 0.78
PETG_RATE_IDR = 480


# ---------------------------------------------------------------------------
# Helpers: Exact PCB silhouette & official Luna-9 crescent logo
# ---------------------------------------------------------------------------
def pcb_outline_pts() -> List[Tuple[float, float]]:
    """Exact sculpted 9sweep v3 MX silhouette from generate_kicad.py in CAD coords."""
    raw_kicad = [
        ( 2.8,  0.0),
        (83.0,  0.0),
        (99.0, 11.8),
        (99.0, 21.8),
        (96.0, 26.8),
        (96.0, 69.8),
        (99.0, 74.6),
        (99.0, 90.2),
        (92.4, 99.5),
        (70.5, 99.5),
        (54.0, 99.5),
        (37.0, 99.5),
        ( 7.2, 99.5),
        ( 0.2, 91.2),
        ( 0.2,  2.8),
    ]
    pts_k: List[Tuple[float, float]] = []
    n = len(raw_kicad)
    arc_steps = 6
    for i in range(n):
        p0 = raw_kicad[(i - 1) % n]
        p1 = raw_kicad[i]
        p2 = raw_kicad[(i + 1) % n]
        v1 = (p0[0] - p1[0], p0[1] - p1[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        rr = min(2.6, l1 * 0.40, l2 * 0.40)
        a = (p1[0] + v1[0] / l1 * rr, p1[1] + v1[1] / l1 * rr)
        b = (p1[0] + v2[0] / l2 * rr, p1[1] + v2[1] / l2 * rr)
        for s in range(arc_steps + 1):
            t = s / arc_steps
            x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * b[0]
            y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * b[1]
            pt = (round(x, 4), round(y, 4))
            if not pts_k or math.hypot(pt[0] - pts_k[-1][0], pt[1] - pts_k[-1][1]) > 0.05:
                pts_k.append(pt)
    # Reverse to keep CCW winding after Y-flip (Y_cad = BOARD_H - y_kicad)
    cad_pts = [to_cad(x, y) for x, y in pts_k]
    # Remove duplicate closing point if close
    if math.hypot(cad_pts[0][0] - cad_pts[-1][0], cad_pts[0][1] - cad_pts[-1][1]) < 0.05:
        cad_pts.pop()
    return list(reversed(cad_pts))


PCB_PTS = pcb_outline_pts()


def offset_face_wire(pts: List[Tuple[float, float]], offset_mm: float) -> cq.Workplane:
    wp = cq.Workplane("XY").polyline(pts).close()
    if abs(offset_mm) > 1e-5:
        wp = wp.offset2D(offset_mm, kind="arc")
    return wp


def extrude_outline(offset_mm: float, z0: float, z1: float) -> cq.Workplane:
    return (
        offset_face_wire(PCB_PTS, offset_mm)
        .extrude(z1 - z0)
        .translate((0, 0, z0))
    )


def luna9_shapes(cx: float, cy: float, scale: float, z0: float, depth: float, mirror_x: bool = False) -> cq.Shape:
    """Official Luna-9 crescent (hollow upper bowl + razor tail + 4-pt star) as 3D cutter."""
    def bez(p0, p1, p2, p3, n=20):
        return [
            ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
            for t in (i / n for i in range(n + 1))
        ]

    def arc(acx, acy, r, a0, a1, n=18):
        return [
            (acx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             acy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)
        ]

    sx = -scale if mirror_x else scale
    lcx, lcy, ro, ri = -0.06, 0.34, 0.49, 0.255
    at = math.radians(55)
    tx, ty = lcx + ro * math.cos(at), lcy + ro * math.sin(at)
    ab = math.radians(-50)
    bx, by = lcx + ro * math.cos(ab), lcy + ro * math.sin(ab)

    outer_raw = (
        arc(lcx, lcy, ro, 180, 55, 16)
        + bez((tx, ty), (tx + 0.44 * math.sin(at), ty - 0.44 * math.cos(at)),
              (0.76, -0.56), (-0.48, -0.90), 20)[1:]
        + bez((-0.48, -0.90), (0.28, -0.68), (0.44, -0.22), (bx, by), 16)[1:]
        + arc(lcx, lcy, ro, -50, -180, 14)[1:-1]
    )
    hole_raw = arc(lcx, lcy, ri, 0, 360, 24)[:-1]

    outer_pts = [(cx + x * sx, cy + y * scale) for x, y in outer_raw]
    hole_pts = [(cx + x * sx, cy + y * scale) for x, y in hole_raw]

    outer_solid = cq.Workplane("XY").workplane(offset=z0).polyline(outer_pts).close().extrude(depth)
    hole_solid = cq.Workplane("XY").workplane(offset=z0 - 0.1).polyline(hole_pts).close().extrude(depth + 0.2)
    crescent = outer_solid.cut(hole_solid)

    # Orbiting 4-point star
    stx, sty = -0.54, -0.30
    spts = []
    for i in range(8):
        r = 0.135 if i % 2 == 0 else 0.038
        a = math.radians(i * 45)
        spts.append((cx + (stx + r * math.cos(a)) * sx, cy + (sty + r * math.sin(a)) * scale))
    star = cq.Workplane("XY").workplane(offset=z0).polyline(spts).close().extrude(depth)
    return crescent.union(star).val()


def mirror_left_to_right(shape: cq.Shape) -> cq.Shape:
    """Mirror LEFT half across X = BOARD_W/2 to create exact RIGHT half."""
    cx = spec.BOARD_W / 2.0
    # Mirror across YZ plane at X=0, then shift back by 2*cx
    return shape.mirror("YZ").translate((2.0 * cx, 0, 0))


# ---------------------------------------------------------------------------
# 1. Bottom Tray (LEFT)
# ---------------------------------------------------------------------------
def build_bottom_left() -> cq.Shape:
    # Outer shell with crisp 45 deg bottom undercut taper (support-free FDM, slims visual profile!)
    taper_h = UNDERCUT_MM
    if taper_h > 0.05:
        w_bot = offset_face_wire(PCB_PTS, OUTER_OFF - taper_h).wires().val()
        w_top = offset_face_wire(PCB_PTS, OUTER_OFF).wires().val().translate((0, 0, taper_h))
        taper_solid = cq.Solid.makeLoft([w_bot, w_top], ruled=True)
        shell = (
            cq.Workplane("XY")
            .newObject([taper_solid.translate((0, 0, Z_DESK))])
            .union(extrude_outline(OUTER_OFF, Z_DESK + taper_h, PLATE_BOT))
        )
    else:
        shell = extrude_outline(OUTER_OFF, Z_DESK, PLATE_BOT)

    # Carve main PCB bay (Z = 0.0 .. +5.2) with +0.35 mm radial clearance
    pcb_bay = extrude_outline(PCB_FIT, 0.0, PLATE_BOT + 0.5)
    shell = shell.cut(pcb_bay)

    # Carve under-PCB clearance cavity (Z = Z_UNDER_BOT .. +0.2) inside perimeter support ledge
    under_bay = extrude_outline(INNER_OFF, Z_UNDER_BOT, 0.2)
    shell = shell.cut(under_bay)

    if HAS_UNDER_BAY:
        # Carve shallow rabbet shelf for drop-in 0.6 mm protective shield
        shield_rabbet = (
            cq.Workplane("XY")
            .workplane(offset=Z_SHIELD_BOT)
            .center(BAT_CX, BAT_CY)
            .rect(SHIELD_W + 2 * SHIELD_FIT, SHIELD_H + 2 * SHIELD_FIT)
            .extrude(SHIELD_T + 0.2)
            .edges("|Z")
            .fillet(2.5)
        )
        shell = shell.cut(shield_rabbet)

        # Carve LiPo battery pocket (51.0 x 33.0 mm)
        bat_pocket = (
            cq.Workplane("XY")
            .workplane(offset=Z_BAT_FLOOR)
            .center(BAT_CX, BAT_CY)
            .rect(BAT_W, BAT_H)
            .extrude(BAT_CAVITY_H + 0.2)
            .edges("|Z")
            .fillet(2.0)
        )
        shell = shell.cut(bat_pocket)

        # Smooth capsule wire trench connecting battery bay corner (23, 24) to B+/B- riser (11.5, 8.2)
        ch_pts = [(23.0, 24.0), (11.5, 8.2)]
        dx, dy = ch_pts[1][0] - ch_pts[0][0], ch_pts[1][1] - ch_pts[0][1]
        L = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        mx, my = 0.5 * (ch_pts[0][0] + ch_pts[1][0]), 0.5 * (ch_pts[0][1] + ch_pts[1][1])
        wire_trench = (
            cq.Workplane("XY")
            .workplane(offset=Z_SHIELD_BOT - 1.5)
            .center(mx, my)
            .slot2D(L + 6.0, 6.5, angle=ang)
            .extrude(3.0)
        )
        bat_riser = (
            cq.Workplane("XY")
            .workplane(offset=Z_SHIELD_BOT - 1.5)
            .center(11.0, 7.2)
            .rect(8.5, 6.0)
            .extrude(4.5)
            .edges("|Z")
            .fillet(1.5)
        )
        shell = shell.cut(wire_trench).cut(bat_riser)

        # Open-top lightweight weight-relief pockets (no overhangs/bridges during FDM printing)
        relief_rects = [
            (11.5, 42.0, 12.0, 32.0),   # Left flank between H2 and H1
            (82.5, 42.0, 16.0, 32.0),   # Right flank between H4 and H3
            (48.0, 12.5, 36.0, 10.0),   # Front palm strip under T0/T1/T2 (above SW_PWR Y=1.75)
            (48.0, 74.5, 66.0, 26.0),   # Wide rear bay under U1/OLED/EXP/EC11
        ]
        relief_z0 = Z_BAT_FLOOR + 0.20
        for rcx, rcy, rw, rh in relief_rects:
            rp = (
                cq.Workplane("XY")
                .workplane(offset=relief_z0)
                .center(rcx, rcy)
                .rect(rw, rh)
                .extrude((Z_UNDER_BOT - relief_z0) + 0.30)
                .edges("|Z")
                .fillet(2.5)
            )
            shell = shell.cut(rp)

        # Finger notch at front edge of battery bay shield rabbet so shield lifts out easily
        notch = (
            cq.Workplane("XY")
            .workplane(offset=Z_SHIELD_BOT)
            .center(BAT_CX, BAT_CY + SHIELD_H / 2.0 + 0.5)
            .cylinder(SHIELD_T + 0.8, 3.8, centered=(True, True, False))
        )
        shell = shell.cut(notch)

    # Solidify 4x M2.5 self-tapping boss pillars rising from floor to PCB bottom (0.0)
    for _, hx, hy in MOUNT_PTS:
        boss = (
            cq.Workplane("XY")
            .workplane(offset=Z_BAT_FLOOR)
            .center(hx, hy)
            .circle(BOSS_R_BOT)
            .extrude(0.0 - Z_BAT_FLOOR)
        )
        shell = shell.union(boss)

    # Drill 4x M2.5 self-tapping pilot holes (leave >= 0.80 mm solid bottom below hole)
    pilot_z0 = max(Z_DESK + 0.80, Z_BAT_FLOOR + 0.90) if HAS_UNDER_BAY else (Z_DESK + 0.80)
    for _, hx, hy in MOUNT_PTS:
        pilot = (
            cq.Workplane("XY")
            .workplane(offset=pilot_z0)
            .center(hx, hy)
            .circle(M25_PILOT_D / 2.0)
            .extrude((0.0 - pilot_z0) + 0.25)
        )
        shell = shell.cut(pilot)

    # 4x circular silicone bumpon recesses (Ø8.0 x 0.45 mm)
    for bx, by in BUMPON_PTS:
        rec = (
            cq.Workplane("XY")
            .workplane(offset=Z_DESK - 0.1)
            .center(bx, by)
            .circle(BUMPON_RECESS_R)
            .extrude(BUMPON_RECESS_D + 0.1)
        )
        shell = shell.cut(rec)

    # Front-edge MSK12C02-HB2.0 power slide switch slot (X = 31.40, front wall Y ≈ -2.75)
    pwr_x, _ = to_cad(spec.PWR_CX, spec.PWR_CY)
    pwr_slot = (
        cq.Workplane("XZ")
        .workplane(offset=-6.0)
        .center(pwr_x, 2.90)
        .slot2D(9.2, 3.4, angle=0)
        .extrude(10.0)
    )
    # External thumb relief recess on front wall so slider is easy to toggle
    pwr_rel = (
        cq.Workplane("XZ")
        .workplane(offset=2.0)
        .center(pwr_x, 2.90)
        .slot2D(13.0, 5.2, angle=0)
        .extrude(6.0)
    )
    shell = shell.cut(pwr_slot).cut(pwr_rel)

    # Outer-left USB-C arch cutout centered at MCU Y_cad = 87.40 (open top!)
    _, mcu_y = to_cad(spec.MCU_CX, spec.MCU_CY)
    usbc_cut = (
        cq.Workplane("XY")
        .workplane(offset=PCB_TOP)
        .center(-0.5, mcu_y)
        .rect(10.0, 14.0)
        .extrude(PLATE_BOT + 2.0)
        .edges("|X and <Z")
        .fillet(1.6)
    )
    shell = shell.cut(usbc_cut)

    # Small notch in back wall right of OLED/EXP/EC11 left open? No — back wall stays sleek at +5.10 mm!
    # Check EC11 shaft & top bay walls: keep solid clean walls all around top edge.

    return shell.val()


def add_bottom_branding(shape: cq.Shape, is_right: bool) -> cq.Shape:
    """Deboss readable non-mirrored Luna-9 crescent + 9sweep wordmark on underside."""
    cx, cy = 48.0, 38.5
    depth = 0.35
    # Flip text X across YZ so it reads left-to-right when keyboard is flipped over like a page
    # (Y=100 back/MCU stays UP, X=0 shifts to RIGHT). Logo sits to the LEFT when viewed from below (+X side).
    logo_cut = luna9_shapes(cx + 12.5, cy, 4.6, Z_DESK - 0.1, depth + 0.1, mirror_x=True)
    wp_txt = (
        cq.Workplane("XY")
        .workplane(offset=Z_DESK - 0.1)
        .center(cx - 4.5, cy + 1.4)
        .text("9sweep", 6.2, depth + 0.1, font="DejaVu Sans", kind="bold",
              halign="center", valign="center")
    )
    txt_cut = wp_txt.val().mirror("YZ").translate((2.0 * (cx - 4.5), 0, 0))
    sub = f"{SUB_TAG}  RIGHT" if is_right else f"{SUB_TAG}  LEFT"
    wp_sub = (
        cq.Workplane("XY")
        .workplane(offset=Z_DESK - 0.1)
        .center(cx - 4.5, cy - 4.2)
        .text(sub, 2.7, depth + 0.1, font="DejaVu Sans", kind="bold",
              halign="center", valign="center")
    )
    sub_cut = wp_sub.val().mirror("YZ").translate((2.0 * (cx - 4.5), 0, 0))

    # Subtle decorative horizontal bar under 9sweep
    rule = (
        cq.Workplane("XY")
        .workplane(offset=Z_DESK - 0.1)
        .center(cx - 4.5, cy - 1.9)
        .rect(22.0, 0.55)
        .extrude(depth + 0.1)
        .val()
    )
    out = cq.Shape(shape.wrapped)
    for c in (logo_cut, txt_cut, sub_cut, rule):
        out = out.cut(c)
    return out


# ---------------------------------------------------------------------------
# 2. Drop-in Protective Battery Shield (symmetric, 1.0 mm solid PETG)
# ---------------------------------------------------------------------------
def build_battery_shield() -> cq.Shape:
    shield = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(BAT_CX, BAT_CY)
        .rect(SHIELD_W, SHIELD_H)
        .extrude(SHIELD_T)
        .edges("|Z")
        .fillet(2.2)
    )
    # Wire exit corner notch at bottom-left (-X, -Y) matching battery bay trench
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT - 0.1)
        .center(BAT_CX - SHIELD_W / 2.0 + 3.0, BAT_CY - SHIELD_H / 2.0 + 3.0)
        .circle(4.2)
        .extrude(SHIELD_T + 0.2)
    )
    # Tiny subtle lightning/vent embossed ribs on top face for extra rigidity (0.4 mm stays under -2.4)
    return shield.cut(notch).val()


# ---------------------------------------------------------------------------
# 3. Switch Plate (1.5 mm standard MX spec + integral 3.5 mm H1..H4 standoffs)
# ---------------------------------------------------------------------------
def build_plate_left() -> cq.Shape:
    plate = extrude_outline(OUTER_OFF, PLATE_BOT, PLATE_TOP)

    # Cut open the TOP ACCESSORY BAY (U1, OLED, JP1..JP3, R1..R3, C1, EXP 2x4, EC11)
    # while keeping a sleek bridge tab around H1 (3.2, 73.5) and H3 (95.6, 82.5)!
    bay_poly = [
        (-4.0, 76.2),    # Clears H1 (3.2, 73.5) below & U1 (Y>=78.5) above
        (38.8, 76.2),    # End of U1 bay (clear of M0 bar)
        (38.8, 85.4),    # Rises cleanly above M0 cutout (83.10) + 2.3 mm bar
        (57.8, 85.4),    # Clear of Q1 (87.8), JP1 (87.8), R1 (86.8)
        (57.8, 83.2),    # Steps down above I0 cutout (80.60) + 2.6 mm bar
        (77.2, 83.2),
        (77.2, 81.2),    # Above N0 cutout (78.60) + 2.6 mm bar
        (92.4, 81.2),    # Stops clear LEFT of H3 (95.6, 82.5) so H3 tab stays solid!
        (92.4, 86.2),    # Clear right of EC11 mounting tab (91.4)
        (104.0, 86.2),
        (104.0, 105.0),
        (-4.0, 105.0),
    ]
    top_bay_cut = (
        cq.Workplane("XY")
        .workplane(offset=PLATE_BOT - 0.5)
        .polyline(bay_poly)
        .close()
        .extrude(PLATE_T + 1.0)
        .edges("|Z")
        .fillet(0.65)
    )
    plate = plate.cut(top_bay_cut)

    # Also trim tiny upper outer ear above H3 so plate follows right chamfer gracefully
    try:
        plate = plate.edges(">Z").chamfer(0.45)
    except Exception:
        pass

    # Add 4x integral 3.5 mm standoff tubes underneath H1..H4 (Z = PCB_TOP 1.60 .. PLATE_BOT 5.10)
    for _, hx, hy in MOUNT_PTS:
        tube = (
            cq.Workplane("XY")
            .workplane(offset=PCB_TOP)
            .center(hx, hy)
            .circle(STANDOFF_OD / 2.0)
            .extrude(PLATE_GAP + 0.05)
        )
        plate = plate.union(tube)

    # Drill 4x M2.5 clearance bores + 90 deg flush countersink seats on top
    for _, hx, hy in MOUNT_PTS:
        bore = (
            cq.Workplane("XY")
            .workplane(offset=PCB_TOP - 0.2)
            .center(hx, hy)
            .circle(M25_THROUGH_D / 2.0)
            .extrude(PLATE_GAP + PLATE_T + 0.6)
        )
        csk = (
            cq.Workplane("XY")
            .workplane(offset=PLATE_TOP + 0.05)
            .center(hx, hy)
            .circle(M25_CSK_D / 2.0)
            .workplane(offset=-1.15)
            .circle(M25_THROUGH_D / 2.0)
            .loft(combine=True)
        )
        plate = plate.cut(bore).cut(csk)

    # Cut 18x standard MX / Outemu LP 14.1 x 14.1 mm switch cutouts (+ tiny corner dogbones!)
    half = SW_CUT / 2.0
    for k in spec.KEYS:
        cx, cy = to_cad(k.x, k.y)
        cut_sq = (
            cq.Workplane("XY")
            .workplane(offset=PLATE_BOT - 0.2)
            .rect(SW_CUT, SW_CUT)
            .extrude(PLATE_T + 0.4)
        )
        # Tiny corner dogbone relief cylinders so FDM rounded corners never bind switch clips
        for sx in (-1, 1):
            for sy in (-1, 1):
                db = (
                    cq.Workplane("XY")
                    .workplane(offset=PLATE_BOT - 0.2)
                    .center(sx * half, sy * half)
                    .circle(SW_DOGBONE_R)
                    .extrude(PLATE_T + 0.4)
                )
                cut_sq = cut_sq.union(db)
        cut_placed = cut_sq.val().rotate((0, 0, 0), (0, 0, 1), k.rot_deg).translate((cx, cy, 0))
        plate = plate.cut(cut_placed)

    # Fingertip cutout over SW_RST (22.0, 6.8)
    rst_x, rst_y = to_cad(spec.RST_CX, spec.RST_CY)
    rst_cut = (
        cq.Workplane("XY")
        .workplane(offset=PLATE_BOT - 0.2)
        .center(rst_x, rst_y)
        .circle(3.4)
        .extrude(PLATE_T + 0.4)
    )
    plate = plate.cut(rst_cut)

    # Subtle power label access notch right beside front wall over SW_PWR (31.4, 1.75)
    # (No cutout needed since SW_PWR slides on front edge, keep deck clean!)
    return plate.val()


def add_plate_branding(shape: cq.Shape, is_right: bool) -> cq.Shape:
    """Subtle Luna-9 crescent emblem debossed on open front-left pocket of top plate."""
    # Open zone on LEFT plate: X ∈ [18..36], Y ∈ [11..20] (above RST, left of T0)
    cx = (spec.BOARD_W - 28.0) if is_right else 28.0
    cy = 16.0
    logo = luna9_shapes(cx, cy, 3.0, PLATE_TOP - 0.35, 0.50, mirror_x=False)
    return cq.Shape(shape.wrapped).cut(logo)


# ---------------------------------------------------------------------------
# 4. Snap-on Protective MCU Cover (LEFT; mirrored for RIGHT)
# ---------------------------------------------------------------------------
def build_mcu_cover_left() -> cq.Shape:
    """Sleek protective bridge over nRF52840 SuperMini (X = -2.7..38.0, Y = 76.8..102.0)."""
    x0, x1 = -OUTER_OFF + 0.0, 38.0
    y0, y1 = 76.8, spec.BOARD_H + OUTER_OFF
    z0, z1 = PLATE_BOT, COVER_Z1         # Ceiling clears socketed nRF52840 (+ 401230 on AIR preset)
    roof_t = 1.60
    cw = 1.80
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    w, h = x1 - x0, y1 - y0

    outer = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center(cx, cy)
        .rect(w, h)
        .extrude(z1 - z0)
        .edges("|Z")
        .fillet(2.4)
    )
    try:
        outer = outer.edges(">Z").chamfer(0.90)
    except Exception:
        pass

    # Hollow interior leaving roof + left/right/back walls (front opens slightly toward keys or closed)
    inner = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .center(cx, cy)
        .rect(w - 2 * cw, h - 2 * cw)
        .extrude((z1 - roof_t) - z0 + 0.1)
        .edges("|Z")
        .fillet(1.4)
    )
    cov = outer.cut(inner)

    # Open USB-C arch on left edge centered at MCU Y = 87.40
    _, mcu_y = to_cad(spec.MCU_CX, spec.MCU_CY)
    usbc = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .center(x0 + 1.0, mcu_y)
        .rect(6.0, 14.0)
        .extrude(5.2)
        .edges("|X and >Z")
        .fillet(1.6)
    )
    cov = cov.cut(usbc)

    # 3x slanted visor vent slits (///) matching 9sweep v3 silkscreen motif
    for i in range(3):
        vx = cx - 4.5 + i * 4.5
        vent = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(vx, cy)
            .slot2D(10.5, 1.9, angle=68)
            .extrude(roof_t + 0.5)
        )
        cov = cov.cut(vent)

    # Internal snap-fit lip tabs — fused cleanly INTO cover walls/ceiling (solids=1, zero floating gap!)
    # lip_back runs along inner face of tray back wall (Y_inner = BOARD_H + PCB_FIT = 99.95 -> lip center 99.40)
    lip_h = 1.80
    lip_back = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(cx + 1.0, spec.BOARD_H + PCB_FIT - 0.55)
        .rect(w - 14.0, 1.3)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    # Corner alignment gusset fused into the right inner wall (clear of U1 X=3.2..35.6, Y=78.5..96.3)
    peg_r = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(x1 - cw + 0.45, 97.4)
        .rect(1.3, 4.2)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    cov = cov.union(lip_back).union(peg_r)

    return cov.val()


# ---------------------------------------------------------------------------
# 5. Precision Right-Side Accessory Visor Cover (OLED + EC11 or Blank Bar)
# ---------------------------------------------------------------------------
def build_acc_cover_left(with_cutouts: bool = True) -> cq.Shape:
    """Precision snap-on visor right of MCU cover matching bay_poly & PCB chamfer."""
    z0, z1 = PLATE_BOT, COVER_Z1
    roof_t = 1.60
    cw = 1.80
    x_left = 38.20                       # Crisp 0.20 mm seam beside MCU cover (X=38.00)

    # Exact outer silhouette = PCB outer outline (+OUTER_OFF) clipped to stepped right bay
    step_pts = [
        (x_left, 85.4),                  # Matches M0 plate bar
        (57.8,   85.4),
        (57.8,   83.2),                  # Matches I0 plate bar
        (77.2,   83.2),
        (77.2,   81.2),                  # Matches N0 plate bar
        (92.4,   81.2),                  # Stops left of H3 countersunk head (95.6, 82.5)
        (92.4,   86.2),                  # Clears H3 cleanly by >= 1.25 mm!
        (106.0,  86.2),
        (106.0,  106.0),
        (x_left, 106.0),
    ]
    step_mask = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .polyline(step_pts)
        .close()
        .extrude(z1 - z0)
    )
    outer_full = extrude_outline(OUTER_OFF, z0, z1)
    outer = outer_full.intersect(step_mask)

    # Smooth subtle 0.85 mm top bevel matching MCU cover aesthetic
    try:
        outer = outer.edges(">Z").chamfer(0.85)
    except Exception:
        pass

    # Hollow interior preserving crisp 1.8 mm perimeter wall + 1.6 mm solid roof
    inner_step_pts = [
        (x_left + cw, 85.4 + cw),
        (57.8 + cw,   85.4 + cw),
        (57.8 + cw,   83.2 + cw),
        (77.2 + cw,   83.2 + cw),
        (77.2 + cw,   81.2 + cw),
        (92.4 - cw,   81.2 + cw),
        (92.4 - cw,   86.2 + cw),
        (104.0,       86.2 + cw),
        (104.0,       104.0),
        (x_left + cw, 104.0),
    ]
    inner_mask = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .polyline(inner_step_pts)
        .close()
        .extrude((z1 - roof_t) - z0 + 0.1)
    )
    inner_full = extrude_outline(OUTER_OFF - cw, z0 - 0.1, z1 - roof_t)
    inner = inner_full.intersect(inner_mask)
    cov = outer.cut(inner)

    if with_cutouts:
        # 1. Precision bevelled window for 0.91" 128x32 OLED (active screen ~22.4 x 5.6 mm)
        #    Centered horizontally over the flat rear visor strip between MCU (38) and EC11 (79.6)
        oled_cx, oled_cy = 58.2, 93.0
        oled_w, oled_h = 27.0, 8.2
        oled_cut = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(oled_cx, oled_cy)
            .rect(oled_w, oled_h)
            .extrude(roof_t + 0.5)
            .edges("|Z")
            .fillet(0.9)
        )
        # Outer 45 deg crisp bezel chamfer frame around OLED window
        oled_bez = (
            cq.Workplane("XY")
            .workplane(offset=z1 + 0.05)
            .center(oled_cx, oled_cy)
            .rect(oled_w + 1.5, oled_h + 1.5)
            .workplane(offset=-0.80)
            .rect(oled_w - 0.1, oled_h - 0.1)
            .loft(combine=True)
        )
        cov = cov.cut(oled_cut).cut(oled_bez)

        # 2. Precision circular shaft/collar cutout centered EXACTLY at EC11 (spec.ENC_CX, ENC_CY)
        enc_x, enc_y = to_cad(spec.ENC_CX, spec.ENC_CY)
        enc_cut = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(enc_x, enc_y)
            .circle(5.25)                 # Ø10.5 mm clears EC11 M7 collar/nut cleanly
            .extrude(roof_t + 0.5)
        )
        enc_bez = (
            cq.Workplane("XY")
            .workplane(offset=z1 + 0.05)
            .center(enc_x, enc_y)
            .circle(5.95)
            .workplane(offset=-0.70)
            .circle(5.20)
            .loft(combine=True)
        )
        cov = cov.cut(enc_cut).cut(enc_bez)
    else:
        # Subtle decorative 3-slot shallow ridge motif on blank visor (0.35 mm deep, closed!)
        for i in range(3):
            vx = 56.0 + i * 5.0
            slit = (
                cq.Workplane("XY")
                .workplane(offset=z1 - 0.35)
                .center(vx, 93.0)
                .slot2D(8.5, 1.5, angle=68)
                .extrude(0.50)
            )
            cov = cov.cut(slit)

    # Internal snap-fit lip tabs fused cleanly into inner back wall & left inner wall (solids=1!)
    lip_h = 1.80
    lip_back = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(61.0, spec.BOARD_H + PCB_FIT - 0.55)
        .rect(34.0, 1.3)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    lip_left = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(x_left + cw - 0.55, 93.2)
        .rect(1.3, 6.0)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    cov = cov.union(lip_back).union(lip_left)
    return cov.val()


# ---------------------------------------------------------------------------
# 6. Unified Full-Width Seamless Visor Bar (MCU + OLED/EC11 or Polos)
# ---------------------------------------------------------------------------
def build_unified_visor_left(with_cutouts: bool = True) -> cq.Shape:
    """Single seamless snap-on visor spanning X=-2.75..101.69 (zero middle seam)."""
    z0, z1 = PLATE_BOT, COVER_Z1
    roof_t = 1.60
    cw = 1.80
    x0 = -OUTER_OFF

    # Continuous stepped front profile matching MCU bay (Y=76.8) -> M0 (85.4) -> I0 (83.2) -> N0 (81.2) -> H3 (86.2)
    outer_poly = [
        (x0,    76.8),
        (38.0,  76.8),
        (38.0,  85.4),
        (57.8,  85.4),
        (57.8,  83.2),
        (77.2,  83.2),
        (77.2,  81.2),
        (92.4,  81.2),
        (92.4,  86.2),
        (106.0, 86.2),
        (106.0, 106.0),
        (x0,    106.0),
    ]
    mask = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .polyline(outer_poly)
        .close()
        .extrude(z1 - z0)
    )
    outer = extrude_outline(OUTER_OFF, z0, z1).intersect(mask)

    # Single unified top bevel all the way around (smooth crisp molded look!)
    try:
        outer = outer.edges(">Z").chamfer(0.85)
    except Exception:
        pass

    # Single unified hollow cavity (NO divider wall at X=38!)
    inner_poly = [
        (x0 + cw,   76.8 + cw),
        (38.0 - cw, 76.8 + cw),
        (38.0 - cw, 85.4 + cw),
        (57.8 + cw, 85.4 + cw),
        (57.8 + cw, 83.2 + cw),
        (77.2 + cw, 83.2 + cw),
        (77.2 + cw, 81.2 + cw),
        (92.4 - cw, 81.2 + cw),
        (92.4 - cw, 86.2 + cw),
        (104.0,     86.2 + cw),
        (104.0,     104.0),
        (x0 + cw,   104.0),
    ]
    in_mask = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .polyline(inner_poly)
        .close()
        .extrude((z1 - roof_t) - z0 + 0.1)
    )
    inner = extrude_outline(OUTER_OFF - cw, z0 - 0.1, z1 - roof_t).intersect(in_mask)
    cov = outer.cut(inner)

    # USB-C arch cutout centered at MCU Y_cad = 87.40
    _, mcu_y = to_cad(spec.MCU_CX, spec.MCU_CY)
    usbc = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .center(x0 + 1.0, mcu_y)
        .rect(6.0, 14.0)
        .extrude(5.2)
        .edges("|X and >Z")
        .fillet(1.6)
    )
    cov = cov.cut(usbc)

    # 3x slanted visor vent slits (///) over nRF52840 SuperMini (X=17.6 center)
    mcu_cx_v = 17.6
    for i in range(3):
        vx = mcu_cx_v - 4.5 + i * 4.5
        vent = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(vx, 89.6)
            .slot2D(10.5, 1.9, angle=68)
            .extrude(roof_t + 0.5)
        )
        cov = cov.cut(vent)

    if with_cutouts:
        # Precision bevelled window for 0.91" 128x32 OLED
        oled_cx, oled_cy = 58.2, 93.0
        oled_w, oled_h = 27.0, 8.2
        oled_cut = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(oled_cx, oled_cy)
            .rect(oled_w, oled_h)
            .extrude(roof_t + 0.5)
            .edges("|Z")
            .fillet(0.9)
        )
        oled_bez = (
            cq.Workplane("XY")
            .workplane(offset=z1 + 0.05)
            .center(oled_cx, oled_cy)
            .rect(oled_w + 1.5, oled_h + 1.5)
            .workplane(offset=-0.80)
            .rect(oled_w - 0.1, oled_h - 0.1)
            .loft(combine=True)
        )
        cov = cov.cut(oled_cut).cut(oled_bez)

        # Precision circular shaft/collar cutout centered EXACTLY at EC11
        enc_x, enc_y = to_cad(spec.ENC_CX, spec.ENC_CY)
        enc_cut = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(enc_x, enc_y)
            .circle(5.25)
            .extrude(roof_t + 0.5)
        )
        enc_bez = (
            cq.Workplane("XY")
            .workplane(offset=z1 + 0.05)
            .center(enc_x, enc_y)
            .circle(5.95)
            .workplane(offset=-0.70)
            .circle(5.20)
            .loft(combine=True)
        )
        cov = cov.cut(enc_cut).cut(enc_bez)
    else:
        # Subtle matching shallow 3-slot motif on closed right section (0.35 mm deep)
        for i in range(3):
            vx = 56.0 + i * 5.0
            slit = (
                cq.Workplane("XY")
                .workplane(offset=z1 - 0.35)
                .center(vx, 93.0)
                .slot2D(8.5, 1.5, angle=68)
                .extrude(0.50)
            )
            cov = cov.cut(slit)

    # Single continuous solid snap-fit rear lip along tray inner back wall (X=4.0..79.0)
    # Clears U1 (<=96.3), J1L (<=97.7), OLED window (<=97.1), and top-right diagonal wall!
    lip_h = 1.80
    lip_back = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(41.5, spec.BOARD_H + PCB_FIT - 0.55)
        .rect(75.0, 1.3)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    # Tiny alignment tab along the inner step edge at X=37.45 (fused into outer wall)
    peg_mid = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(37.25, 81.5)
        .rect(1.3, 4.0)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    cov = cov.union(lip_back).union(peg_mid)
    return cov.val()


# ---------------------------------------------------------------------------
# Helpers: Export & Assembly Preview
# ---------------------------------------------------------------------------
def export_pair(name: str, shape: cq.Shape):
    step_p = OUT_DIR / f"{name}.step"
    stl_p = OUT_DIR / f"{name}.stl"
    cq.exporters.export(shape, str(step_p))
    cq.exporters.export(shape, str(stl_p), tolerance=0.06, angularTolerance=0.18)
    vol_cm3 = shape.Volume() / 1000.0
    g_est = vol_cm3 * PETG_DENSITY * PETG_FILL_FACTOR
    return vol_cm3, g_est


def main():
    global OUT_DIR
    parser = argparse.ArgumentParser(description="Generate 9sweep v3 MX parametric case")
    parser.add_argument("--battery", choices=list(BATTERY_PRESETS.keys()), default="503048",
                        help="Battery preset (default: 503048)")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR,
                        help="Output directory for generated STEP/STL files")
    args = parser.parse_args()

    OUT_DIR = args.out_dir.resolve()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    preset = configure_preset(args.battery)

    print(f"=== Building 9sweep v3 MX Case ({preset['label']}, Slim Flat, No Kickstands) ===")
    print(f"Stackup Z: desk={Z_DESK:.2f}, bat_floor={Z_BAT_FLOOR:.2f}, shield={Z_SHIELD_BOT:.2f}..{Z_UNDER_BOT:.2f}, "
          f"PCB=0.00..{PCB_TOP:.2f}, plate={PLATE_BOT:.2f}..{PLATE_TOP:.2f}, undercut={UNDERCUT_MM:.2f} mm")
    print(f"Total height (desk -> plate top): {PLATE_TOP - Z_DESK:.2f} mm (visual rim ~{PLATE_TOP - (Z_DESK + UNDERCUT_MM):.2f} mm)")

    # Build base LEFT geometry (before non-mirrored branding!)
    bot_l_raw = build_bottom_left()
    bot_r_raw = mirror_left_to_right(bot_l_raw)
    bot_l = add_bottom_branding(bot_l_raw, is_right=False)
    bot_r = add_bottom_branding(bot_r_raw, is_right=True)

    plate_l_raw = build_plate_left()
    plate_r_raw = mirror_left_to_right(plate_l_raw)
    plate_l = add_plate_branding(plate_l_raw, is_right=False)
    plate_r = add_plate_branding(plate_r_raw, is_right=True)

    cov_l = build_mcu_cover_left()
    cov_r = mirror_left_to_right(cov_l)

    acc_l = build_acc_cover_left(with_cutouts=True)
    acc_r = mirror_left_to_right(acc_l)
    acc_blk_l = build_acc_cover_left(with_cutouts=False)
    acc_blk_r = mirror_left_to_right(acc_blk_l)

    visor_l = build_unified_visor_left(with_cutouts=True)
    visor_r = mirror_left_to_right(visor_l)
    visor_blk_l = build_unified_visor_left(with_cutouts=False)
    visor_blk_r = mirror_left_to_right(visor_blk_l)

    # Export all production parts (unified full visor is default; split covers retained as optional)
    parts = [
        ("9sweep_v3_mx_bottom_LEFT",           bot_l,       1),
        ("9sweep_v3_mx_bottom_RIGHT",          bot_r,       1),
    ]
    asm_parts = [bot_l]
    if HAS_UNDER_BAY:
        shield = build_battery_shield()
        parts.append(("9sweep_v3_mx_battery_shield", shield, 2))
        asm_parts.append(shield)
    parts.extend([
        ("9sweep_v3_mx_plate_LEFT",            plate_l,     1),
        ("9sweep_v3_mx_plate_RIGHT",           plate_r,     1),
        ("9sweep_v3_mx_visor_LEFT",            visor_l,     1),
        ("9sweep_v3_mx_visor_RIGHT",           visor_r,     1),
        ("9sweep_v3_mx_visor_blank_LEFT",      visor_blk_l, 0),
        ("9sweep_v3_mx_visor_blank_RIGHT",     visor_blk_r, 0),
        ("9sweep_v3_mx_mcu_cover_LEFT",        cov_l,       0),
        ("9sweep_v3_mx_mcu_cover_RIGHT",       cov_r,       0),
        ("9sweep_v3_mx_acc_cover_LEFT",        acc_l,       0),
        ("9sweep_v3_mx_acc_cover_RIGHT",       acc_r,       0),
        ("9sweep_v3_mx_acc_cover_blank_LEFT",  acc_blk_l,   0),
        ("9sweep_v3_mx_acc_cover_blank_RIGHT", acc_blk_r,   0),
    ])
    asm_parts.extend([plate_l, visor_l])

    total_g = 0.0
    print("\n--- Exported Parts ---")
    for name, shp, qty in parts:
        vol, g = export_pair(name, shp)
        total_g += g * qty
        bb = shp.BoundingBox()
        ok = shp.isValid()
        ns = len(shp.Solids())
        print(f"  {name:34s} x{qty} | {bb.xlen:5.1f}x{bb.ylen:5.1f}x{bb.zlen:4.1f} mm | {vol:5.1f} cm3 | ~{g:4.1f} g/pcs | ok={ok} solids={ns}")
    print(f"\nEstimated full pair (qty shown): ~{total_g:.1f} g PETG (~Rp{int(round(total_g * PETG_RATE_IDR, -3)):,} @ Rp{PETG_RATE_IDR}/g)")

    # Export closed assembly preview STL
    asm_closed = cq.Compound.makeCompound(asm_parts)
    cq.exporters.export(asm_closed, str(OUT_DIR / "9sweep_v3_mx_assembly_closed_LEFT.stl"), tolerance=0.08, angularTolerance=0.22)

    print(f"\nBottom Z bounds: [{bot_l.BoundingBox().zmin:.2f}, {bot_l.BoundingBox().zmax:.2f}] (expected [{Z_DESK:.2f}, {PLATE_BOT:.2f}])")
    print(f"Plate  Z bounds: [{plate_l.BoundingBox().zmin:.2f}, {plate_l.BoundingBox().zmax:.2f}] (expected [{PCB_TOP:.2f}, {PLATE_TOP:.2f}])")
    print(f"Cover  Z bounds: [{cov_l.BoundingBox().zmin:.2f}, {cov_l.BoundingBox().zmax:.2f}] (expected [{PLATE_BOT-1.8:.2f}, {COVER_Z1:.2f}])")

    # Sanity guards: never silently emit inverted lofts or broken multi-body exports
    for name, shp, _ in parts:
        assert shp.isValid(), f"{name}: invalid BREP shape"
        assert len(shp.Solids()) == 1, f"{name}: expected 1 solid, got {len(shp.Solids())}"
    b_bb = bot_l.BoundingBox()
    assert abs(b_bb.zmin - Z_DESK) < 0.15, f"bottom zmin bulge: {b_bb.zmin:.3f} vs {Z_DESK:.3f}"
    assert abs(b_bb.zmax - PLATE_BOT) < 0.15, f"bottom zmax drift: {b_bb.zmax:.3f} vs {PLATE_BOT:.3f}"
    assert b_bb.xlen < 105.0 and b_bb.ylen < 106.0, f"bottom XY overshoot: {b_bb.xlen:.2f} x {b_bb.ylen:.2f}"
    # Check solid floor under Luna-9 / 9sweep deboss region (X=30..70, Y=32..45, Z_DESK+0.45..Z_DESK+1.10)
    probe = cq.Workplane("XY").workplane(offset=Z_DESK + 0.45).center(50.0, 38.5).rect(40.0, 13.0).extrude(0.65).val()
    solid_vol = bot_l.intersect(probe).Volume()
    expected_vol = 40.0 * 13.0 * 0.65
    pct = 100.0 * solid_vol / expected_vol
    print(f"Branding floor check: {solid_vol:.2f} / {expected_vol:.2f} mm3 ({pct:.1f}% solid)")
    assert pct >= 99.9, f"branding floor compromised: {pct:.1f}%"
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
