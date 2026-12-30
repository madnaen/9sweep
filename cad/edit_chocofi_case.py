"""Direct B-Rep editor for Chocofi case (cad/chocofi/bottom.step & top.step).

Builds the sleek naen-sweep v2 case WITHOUT altering upstream PCB/switch tolerances:
  - Keeps bottom.step inner floor (Z=-2.0), rim (Z=0.4), and all 6 screw bosses intact.
  - Keeps top.step outer profile and all 18 Kailh Choc v1 cutouts (13.9x13.9 mm) intact.
  - Adds TWO slim, low-profile corner flip-out kickstand bays (+2.6 mm underside,
    16.0 mm wide each, spaced 39 mm apart like a real modern keyboard) instead of
    a bulky center slab.
  - Nested 2-level slim flip-out feet (L1: ~8.2 deg, L2: ~14.5 deg) sharing a thin
    Ø1.35 mm hinge pin bore (fits Ø1.0-1.2 mm paperclip / stiff wire / M1.2 pin).
  - Compact Ø9.5 mm stabilizer pucks (+2.6 mm, Ø8 mm bumpon recess) keep Level 0
    folded-flat completely dead-level with minimal added bulk.
  - Exports a sleek snap-on protective MCU cover bridge (open USB-C arch, chevron vents,
    and NAEN SWEEP badge) sized cleanly for the open top.step MCU bay.
  - Exports both STEP and high-resolution STL files (LEFT & RIGHT mirrored pairs, with
    readable non-mirrored deboss text on both halves) plus 3 assembled preview STLs.

Run with:
  .venv-cad/bin/python cad/edit_chocofi_case.py
"""

from __future__ import annotations

import math
from pathlib import Path
import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
IN_BOTTOM = ROOT / "cad" / "chocofi" / "bottom.step"
IN_TOP = ROOT / "cad" / "chocofi" / "top.step"
OUT_DIR = ROOT / "cad" / "naen-case-v2"

# --- Measured upstream Chocofi coordinates (LEFT half) ---
# bottom.step: X=[74.36, 190.82], Y=[-136.62, -41.44], Z=[-3.00, 0.40]
#   floor top Z=-2.00 (1.00 mm thick), straight inner edge X=190.72 along Y=[-112.71, -54.30]
# top.step:    X=[74.36, 190.82], Y=[-136.62, -41.44], Z=[-1.00, 3.80]
#   MCU bay:   X=[168.12, 188.18], Y=[-96.54, -53.81]
Z_BOT_OUTER = -3.00
Z_SKIRT_BOT = -5.60  # +2.60 mm slim underside height (32% thinner than v2-draft)
SKIRT_H = Z_BOT_OUTER - Z_SKIRT_BOT  # 2.60 mm

# --- Two slim Keychron-style corner hinge bays (spaced wide for stability) ---
HINGE_YS = (-63.5, -102.5)  # 39.0 mm stance front-to-back
BAY_X_MIN = 155.8
BAY_X_MAX = 189.2
BAY_W = 16.0          # sleek outer width per corner hinge
POCKET_W = 12.2       # leaves slim 1.9 mm cheek walls per side

# Thin continuous axle pin along Y axis (fits 1.0-1.2 mm paperclip / stiff wire)
PIN_X = 186.2
PIN_Z = -4.40
PIN_BORE_HOUSING = 1.35
PIN_BORE_LEG = 1.32

# Slim foot dimensions (symmetric, printed flat on bed along XY)
LEG_THICK = 2.20       # Z span when folded: -5.50..-3.30 (0.10 mm clear above desk Z=-5.60)
LEG_HUB_R = 1.10
OPEN_ANGLE_DEG = 98.0  # splayed 8 deg past vertical (+X) for self-locking under weight

L1_LEN = 16.5          # ~8.2 deg tenting
L1_W = 5.8             # slim single blade inside L2 U-frame

L2_LEN = 29.0          # ~14.5 deg tenting
L2_OUTER_W = 11.6      # 0.30 mm clearance per side inside 12.2 mm pocket
L2_INNER_W = 6.6       # 0.40 mm clearance per side around 5.8 mm L1 leg -> 2.5 mm slim arms
L2_BAR_LEN = 5.0       # slim end footbar (leaves 7.5 mm gap to lift L1 independently)

# Tiny circular silicone bumpon pucks (fits standard Ø8 mm stick-on rubber feet)
PUCK_R = 5.0
BUMPON_R = 4.15
BUMPON_DEPTH = 0.45

# PETG density estimate (effective with 3-4 walls + 20% infill)
PETG_DENSITY = 1.27
PETG_FILL_FACTOR = 0.78
PETG_RATE_IDR = 480


def make_round_puck(cx: float, cy: float, r: float = PUCK_R, z_top: float = Z_BOT_OUTER, z_bot: float = Z_SKIRT_BOT) -> cq.Shape:
    puck = (
        cq.Workplane("XY")
        .workplane(offset=z_bot)
        .center(cx, cy)
        .circle(r)
        .extrude(z_top - z_bot)
        .edges("<Z")
        .chamfer(0.5)
    )
    recess = (
        cq.Workplane("XY")
        .workplane(offset=z_bot - 0.1)
        .center(cx, cy)
        .circle(min(BUMPON_R, r - 0.7))
        .extrude(BUMPON_DEPTH + 0.1)
    )
    return puck.cut(recess).val()


def make_single_slim_bay(cy: float) -> cq.Shape:
    """One sleek low-profile corner kickstand bay (16.0 x 33.4 x 2.6 mm)."""
    body_w = BAY_X_MAX - BAY_X_MIN
    body_cx = 0.5 * (BAY_X_MIN + BAY_X_MAX)
    y_min = cy - BAY_W * 0.5
    p_y_min = cy - POCKET_W * 0.5
    p_y_max = cy + POCKET_W * 0.5

    bay = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT)
        .center(body_cx, cy)
        .rect(body_w, BAY_W)
        .extrude(SKIRT_H)
        .edges("|Z")
        .fillet(1.8)
        .edges("<Z")
        .chamfer(0.45)
    )

    # Recessed fold-flat pocket (ceiling Z=-3.20 leaves 1.20 mm solid floor to PCB cavity)
    pocket_x_min = 156.6
    pocket_x_max = 187.55
    pocket = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.4)
        .center(0.5 * (pocket_x_min + pocket_x_max), cy)
        .rect(pocket_x_max - pocket_x_min, POCKET_W)
        .extrude((-3.20 - Z_SKIRT_BOT) + 0.4)
    )
    bay = bay.cut(pocket)

    # Angled hard-stop wedge on +X rear shoulder so open legs self-lock squarely at 98 deg
    ang = math.radians(OPEN_ANGLE_DEG - 90.0)
    dx, dz = math.sin(ang), -math.cos(ang)
    nx, nz = math.cos(ang), math.sin(ang)
    dorsal_off = 0.5 * LEG_THICK + 0.05

    p_top = (PIN_X + (-1.8) * dx + dorsal_off * nx, PIN_Z + (-1.8) * dz + dorsal_off * nz)
    p_bot = (PIN_X + 2.6 * dx + dorsal_off * nx, PIN_Z + 2.6 * dz + dorsal_off * nz)
    stop_pts = [
        (185.6, -3.20),
        (p_top[0], min(-3.20, p_top[1])),
        (p_bot[0], p_bot[1]),
        (185.6, Z_SKIRT_BOT - 0.4),
    ]
    sweep_cut = (
        cq.Workplane("XZ")
        .workplane(offset=-p_y_min)
        .polyline(stop_pts)
        .close()
        .extrude(-POCKET_W)
    )
    bay = bay.cut(sweep_cut)

    # Rounded clearance around the slim pivot hub
    eye_clear = (
        cq.Workplane("XZ")
        .workplane(offset=-p_y_min)
        .center(PIN_X, PIN_Z)
        .circle(LEG_HUB_R + 0.35)
        .extrude(-POCKET_W)
    )
    bay = bay.cut(eye_clear)

    # Small rounded fingernail pry notch at the front (-X) edge
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.2)
        .center(BAY_X_MIN + 0.6, cy)
        .rect(2.8, 6.2)
        .extrude(1.8)
        .edges("|Z")
        .fillet(1.2)
    )
    bay = bay.cut(notch)

    # Thin continuous axle pin bore through both slim cheek walls
    bore = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_min - 1.0))
        .center(PIN_X, PIN_Z)
        .circle(PIN_BORE_HOUSING * 0.5)
        .extrude(-(BAY_W + 2.0))
    )
    bay = bay.cut(bore)
    return bay.val()


def make_foot_l1() -> cq.Shape:
    """Slim inner flip-out foot (L1: ~8.2 deg tenting), local origin at pin axis."""
    arm = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK * 0.5)
        .center(-L1_LEN * 0.5, 0.0)
        .rect(L1_LEN, L1_W)
        .extrude(LEG_THICK)
    )
    hub = (
        cq.Workplane("XZ")
        .workplane(offset=-L1_W * 0.5)
        .center(0.0, 0.0)
        .circle(LEG_HUB_R)
        .extrude(L1_W)
    )
    foot = arm.union(hub).edges("<X and |Z").fillet(1.3)

    # Subtle grip grooves on foot tip underside
    for gx in (-L1_LEN + 1.8, -L1_LEN + 3.2):
        groove = (
            cq.Workplane("XY")
            .workplane(offset=-LEG_THICK * 0.5 - 0.1)
            .center(gx, 0.0)
            .rect(0.65, L1_W - 1.4)
            .extrude(0.35)
        )
        foot = foot.cut(groove)

    bore = (
        cq.Workplane("XZ")
        .workplane(offset=-(L1_W * 0.5 + 1.0))
        .center(0.0, 0.0)
        .circle(PIN_BORE_LEG * 0.5)
        .extrude(L1_W + 2.0)
    )
    return foot.cut(bore).val()


def make_foot_l2() -> cq.Shape:
    """Slim outer U-frame flip-out foot (L2: ~14.5 deg tenting), local origin at pin axis."""
    outer = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK * 0.5)
        .center(-L2_LEN * 0.5, 0.0)
        .rect(L2_LEN, L2_OUTER_W)
        .extrude(LEG_THICK)
    )
    hub = (
        cq.Workplane("XZ")
        .workplane(offset=-L2_OUTER_W * 0.5)
        .center(0.0, 0.0)
        .circle(LEG_HUB_R)
        .extrude(L2_OUTER_W)
    )
    foot = outer.union(hub)

    # Cut inner U-opening for L1 foot
    cut_len = (L2_LEN - L2_BAR_LEN) + 2.4
    cut_cx = 2.4 - cut_len * 0.5
    u_cut = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK)
        .center(cut_cx, 0.0)
        .rect(cut_len, L2_INNER_W)
        .extrude(LEG_THICK * 2.0)
    )
    foot = foot.cut(u_cut).edges("<X and |Z").fillet(1.6)

    for gx in (-L2_LEN + 1.8, -L2_LEN + 3.2):
        groove = (
            cq.Workplane("XY")
            .workplane(offset=-LEG_THICK * 0.5 - 0.1)
            .center(gx, 0.0)
            .rect(0.65, L2_OUTER_W - 2.0)
            .extrude(0.35)
        )
        foot = foot.cut(groove)

    bore = (
        cq.Workplane("XZ")
        .workplane(offset=-(L2_OUTER_W * 0.5 + 1.0))
        .center(0.0, 0.0)
        .circle(PIN_BORE_LEG * 0.5)
        .extrude(L2_OUTER_W + 2.0)
    )
    return foot.cut(bore).val()


def place_foot(foot_local: cq.Shape, cy: float, angle_deg: float) -> cq.Shape:
    return (
        foot_local
        .rotate((0, 0, 0), (0, -1, 0), angle_deg)
        .translate((PIN_X, cy, PIN_Z))
    )


def build_bottom(base_left: cq.Shape, is_right: bool) -> cq.Shape:
    """Build sleek edited bottom shell directly from real Chocofi bottom.step."""
    edited_wp = cq.Workplane(obj=base_left)
    for hy in HINGE_YS:
        edited_wp = edited_wp.union(cq.Workplane(obj=make_single_slim_bay(hy)))

    # Compact circular rubber-foot pucks (exact same Z=-5.60 desk plane!)
    puck_coords = [
        (83.5, -67.0, PUCK_R),   # pinky back
        (83.5, -102.5, PUCK_R),  # pinky front
        (166.0, -121.0, 4.6),    # thumb stabilizer
    ]
    for px, py, pr in puck_coords:
        edited_wp = edited_wp.union(cq.Workplane(obj=make_round_puck(px, py, r=pr)))

    edited = edited_wp.val()

    # Mirror entire LEFT geometry to RIGHT before debossing text so it reads cleanly on both!
    deboss_cx, deboss_cy = 124.0, -82.5
    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
        deboss_cx = -deboss_cx

    text_cut = (
        cq.Workplane("XY")
        .workplane(offset=Z_BOT_OUTER - 0.1)
        .center(deboss_cx, deboss_cy)
        .text("NAEN-SWEEP", fontsize=4.4, distance=0.52, font="Arial", kind="bold", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(deboss_cx, deboss_cy, 0.0)).val()
    edited = edited.cut(text_cut)

    sub_cut = (
        cq.Workplane("XY")
        .workplane(offset=Z_BOT_OUTER - 0.1)
        .center(deboss_cx, deboss_cy - 5.8)
        .text("CHOCOFI 36 / V2", fontsize=2.7, distance=0.50, font="Arial", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(deboss_cx, deboss_cy - 5.8, 0.0)).val()
    edited = edited.cut(sub_cut)

    return edited


def build_top(top_left: cq.Shape, is_right: bool) -> cq.Shape:
    """Edit top.step directly while preserving ALL 18 switch cutouts (13.9x13.9 mm)."""
    rail_l = (
        cq.Workplane("XY")
        .workplane(offset=3.75)
        .center(167.45, -75.0)
        .rect(1.3, 18.0)
        .extrude(0.65)
        .edges("|Z")
        .fillet(0.35)
    )
    rail_r = (
        cq.Workplane("XY")
        .workplane(offset=3.75)
        .center(189.0, -75.0)
        .rect(1.3, 18.0)
        .extrude(0.65)
        .edges("|Z")
        .fillet(0.35)
    )
    edited = cq.Workplane(obj=top_left).union(rail_l).union(rail_r).val()
    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
    return edited


def build_mcu_cover(is_right: bool) -> cq.Shape:
    """Sleek monolithic protective bridge cover over the open Chocofi MCU bay."""
    cx = 178.15
    cy = -74.9
    outer_w = 22.8
    outer_h = 42.4
    z_base = 3.80
    cover_h = 9.20
    wall = 1.65

    outer = (
        cq.Workplane("XY")
        .workplane(offset=z_base)
        .center(cx, cy)
        .rect(outer_w, outer_h)
        .extrude(cover_h)
        .edges("|Z")
        .fillet(2.0)
        .edges(">Z")
        .chamfer(1.2)
    )
    inner = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 0.5)
        .center(cx, cy)
        .rect(outer_w - 2.0 * wall, outer_h - 2.0 * wall)
        .extrude(cover_h - wall + 0.5)
        .edges("|Z")
        .fillet(1.0)
    )
    cover = outer.cut(inner)

    # Monolithic underside collar + tapered snap skirt (fuses into solids=1)
    collar_outer = (
        cq.Workplane("XY")
        .workplane(offset=z_base)
        .center(cx, -75.0)
        .rect(20.6, 34.4)
        .extrude(1.0)
        .edges("|Z")
        .fillet(0.9)
    )
    collar_inner = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 0.1)
        .center(cx, -75.0)
        .rect(17.2, 34.8)
        .extrude(1.2)
    )
    lip_outer = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 1.4)
        .center(cx, -75.0)
        .rect(19.56, 34.0)
        .extrude(1.6)
        .edges("|Z")
        .fillet(0.8)
    )
    lip_inner = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 1.6)
        .center(cx, -75.0)
        .rect(17.2, 34.6)
        .extrude(2.0)
    )
    cover = cover.union(collar_outer.cut(collar_inner)).union(lip_outer.cut(lip_inner))

    # Open USB-C arch cutout at +Y end
    usbc_cut = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 0.5)
        .center(cx, cy + outer_h * 0.5 - 1.0)
        .rect(13.2, 5.0)
        .extrude(7.6)
        .edges("|Y and >Z")
        .fillet(2.0)
    )
    cover = cover.cut(usbc_cut)

    for nx in (167.45, 189.0):
        slot = (
            cq.Workplane("XY")
            .workplane(offset=z_base - 0.1)
            .center(nx, -75.0)
            .rect(2.0, 18.6)
            .extrude(0.95)
        )
        cover = cover.cut(slot)

    # 3 crisp diagonal chevron ventilation slits (BLE friendly)
    for vy in (-82.5, -86.2, -89.9):
        for side in (-1.0, 1.0):
            slit = (
                cq.Workplane("XY")
                .workplane(offset=z_base + cover_h - wall - 0.4)
                .center(cx + side * 3.1, vy)
                .rect(5.4, 1.25)
                .rotate((cx + side * 3.1, vy, 0), (cx + side * 3.1, vy, 1), side * -28.0)
                .extrude(wall + 1.0)
            )
            cover = cover.cut(slit)

    cover_shape = cover.val()
    txt_cx = cx
    if is_right:
        cover_shape = cq.Workplane(obj=cover_shape).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
        txt_cx = -cx

    badge = (
        cq.Workplane("XY")
        .workplane(offset=z_base + cover_h - 0.48)
        .center(txt_cx, -65.5)
        .text("NAEN", fontsize=4.2, distance=0.8, font="Arial", kind="bold", halign="center", valign="center")
    ).val()
    cover_shape = cover_shape.cut(badge)
    badge_sub = (
        cq.Workplane("XY")
        .workplane(offset=z_base + cover_h - 0.42)
        .center(txt_cx, -71.0)
        .text("SWEEP", fontsize=2.9, distance=0.8, font="Arial", halign="center", valign="center")
    ).val()
    cover_shape = cover_shape.cut(badge_sub)
    return cover_shape


def export_pair(name: str, shape: cq.Shape) -> None:
    cq.exporters.export(cq.Workplane(obj=shape), str(OUT_DIR / f"{name}.step"))
    cq.exporters.export(
        cq.Workplane(obj=shape),
        str(OUT_DIR / f"{name}.stl"),
        tolerance=0.05,
        angularTolerance=0.15,
    )


def report_solid(label: str, shape: cq.Shape, print_qty: int = 1) -> float:
    bb = shape.BoundingBox()
    vol_cm3 = shape.Volume() / 1000.0
    valid = shape.isValid()
    n_solids = len(shape.Solids())
    est_g = vol_cm3 * PETG_DENSITY * PETG_FILL_FACTOR
    print(
        f"  {label:28s} valid={valid} solids={n_solids} "
        f"size=({bb.xlen:5.1f} x {bb.ylen:5.1f} x {bb.zlen:4.1f})mm "
        f"vol={vol_cm3:5.2f}cm3 est={est_g:4.1f}g/pcs (x{print_qty}={est_g*print_qty:5.1f}g)"
    )
    if not valid or n_solids != 1:
        raise RuntimeError(f"Invalid B-Rep solid generated for {label}: valid={valid}, solids={n_solids}")
    return est_g * print_qty


def check_sweep_interference(bottom_left: cq.Shape, foot_l1: cq.Shape, foot_l2: cq.Shape) -> None:
    print("\n=== Sweep & Hard-Stop Verification (LEFT, both corners) ===")
    for hy in HINGE_YS:
        v_nested = place_foot(foot_l1, hy, 0.0).intersect(place_foot(foot_l2, hy, 0.0)).Volume()
        v_nested_open = place_foot(foot_l1, hy, OPEN_ANGLE_DEG).intersect(place_foot(foot_l2, hy, OPEN_ANGLE_DEG)).Volume()
        print(f"  corner y={hy:6.1f}: L1/L2 overlap closed={v_nested:.4f} mm3 | open={v_nested_open:.4f} mm3")
        for ang in (0.0, 30.0, 60.0, 90.0, OPEN_ANGLE_DEG, 102.0):
            v1 = bottom_left.intersect(place_foot(foot_l1, hy, ang)).Volume()
            v2 = bottom_left.intersect(place_foot(foot_l2, hy, ang)).Volume()
            tag = " [LOCKED]" if ang > OPEN_ANGLE_DEG else ""
            print(f"    ang={ang:5.1f} deg -> L1_hit={v1:.4f} mm3 | L2_hit={v2:.4f} mm3{tag}")

    for name, length in (("L1", L1_LEN), ("L2", L2_LEN)):
        rad = math.radians(OPEN_ANGLE_DEG - 90.0)
        tip_x = PIN_X + length * math.sin(rad)
        tip_z = PIN_Z - length * math.cos(rad)
        lift = Z_SKIRT_BOT - tip_z
        span = tip_x - 83.5
        tent_deg = math.degrees(math.atan2(lift, span))
        print(f"  {name} open ({OPEN_ANGLE_DEG:.0f} deg): lift={lift:.2f} mm, span={span:.1f} mm -> tenting={tent_deg:.2f} deg")


def verify_upstream_preserved(orig_bot: cq.Shape, edit_bot: cq.Shape, orig_top: cq.Shape, edit_top: cq.Shape) -> None:
    print("\n=== Upstream Tolerance Integrity Check ===")
    bosses = [(95.0, -68.8), (149.0, -72.3), (167.9, -107.5), (95.0, -85.8), (177.9, -57.7), (119.8, -104.1)]
    for bx, by in bosses:
        assert edit_bot.isInside((bx, by, -0.5), 1e-4), f"Screw boss missing at ({bx}, {by})!"
    print(f"  All {len(bosses)} screw bosses intact: OK")

    for cx, cy in [(124.0, -82.5), (170.0, -63.5), (175.0, -102.5), (160.0, -102.5), (110.0, -75.0)]:
        assert not orig_bot.isInside((cx, cy, -1.5), 1e-4) and not edit_bot.isInside((cx, cy, -1.5), 1e-4), (
            f"PCB cavity blocked at ({cx}, {cy})!"
        )
        assert edit_bot.isInside((cx, cy, -2.2), 1e-4), f"Floor punctured at ({cx}, {cy})!"
    print("  Inner floor intact (deboss leaves 0.58 mm, pocket leaves 1.20 mm): OK")

    for sx, sy in [(103.5, -72.0), (120.5, -72.0), (138.0, -72.0), (156.0, -72.0), (178.0, -72.0)]:
        assert orig_top.isInside((sx, sy, 2.5), 1e-4) == edit_top.isInside((sx, sy, 2.5), 1e-4), (
            f"Top cutout changed at ({sx}, {sy})!"
        )
    print("  Top switch cutouts & MCU bay opening untouched: OK")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Loading upstream Chocofi STEP solids...")
    orig_bot = cq.importers.importStep(str(IN_BOTTOM)).val()
    orig_top = cq.importers.importStep(str(IN_TOP)).val()

    print("Generating sleek edited B-Rep solids...")
    bot_l = build_bottom(orig_bot, is_right=False)
    bot_r = build_bottom(orig_bot, is_right=True)
    top_l = build_top(orig_top, is_right=False)
    top_r = build_top(orig_top, is_right=True)
    foot_l1 = make_foot_l1()
    foot_l2 = make_foot_l2()
    mcu_l = build_mcu_cover(is_right=False)
    mcu_r = build_mcu_cover(is_right=True)

    verify_upstream_preserved(orig_bot, bot_l, orig_top, top_l)
    check_sweep_interference(bot_l, foot_l1, foot_l2)
    print(f"  MCU cover vs top.step overlap    : {mcu_l.intersect(top_l).Volume():.4f} mm3")

    print("\n=== Exporting STEP + High-Res STL to cad/naen-case-v2/ ===")
    total_g = 0.0
    for name, shp, qty in (
        ("naen_bottom_LEFT", bot_l, 1),
        ("naen_bottom_RIGHT", bot_r, 1),
        ("naen_top_LEFT", top_l, 1),
        ("naen_top_RIGHT", top_r, 1),
        ("naen_foot_L1_short", foot_l1, 4),
        ("naen_foot_L2_tall", foot_l2, 4),
        ("naen_mcu_cover_LEFT", mcu_l, 1),
        ("naen_mcu_cover_RIGHT", mcu_r, 1),
    ):
        total_g += report_solid(name, shp, print_qty=qty)
        export_pair(name, shp)

    print("\n=== Exporting Preview Assemblies (STL only) ===")
    for asm_name, a1, a2 in (
        ("naen_assembly_closed_LEFT", 0.0, 0.0),
        ("naen_assembly_open_L1_LEFT", OPEN_ANGLE_DEG, 0.0),
        ("naen_assembly_open_L2_LEFT", 0.0, OPEN_ANGLE_DEG),
    ):
        parts = [bot_l, top_l, mcu_l]
        for hy in HINGE_YS:
            parts.append(place_foot(foot_l1, hy, a1))
            parts.append(place_foot(foot_l2, hy, a2))
        comp = cq.Compound.makeCompound(parts)
        out_stl = OUT_DIR / f"{asm_name}.stl"
        cq.exporters.export(cq.Workplane(obj=comp), str(out_stl), tolerance=0.08, angularTolerance=0.2)
        print(f"  {asm_name:28s} -> {out_stl.stat().st_size / 1024.0:6.0f} KB")

    total_idr = int(round(total_g * PETG_RATE_IDR))
    print(f"\nTOTAL EST. PRINT (LEFT+RIGHT + 8 slim feet + 2 MCU covers): ~{total_g:.1f} g  (~Rp{total_idr:,} @ Rp{PETG_RATE_IDR}/g)")


if __name__ == "__main__":
    main()
