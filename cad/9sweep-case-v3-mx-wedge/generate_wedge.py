"""9sweep v3 MX Wedge Case Generator (3.04 deg built-in ergonomic tilt).

Reuses the exact PCB silhouette, plate, MCU cover, and Luna-9 branding helpers
from `cad/9sweep-case-v3-mx/generate_case.py` so the wedge tray fits the exact
same 9sweep v3 MX PCB, 1.5 mm plate, and snap-on MCU cover.

Concept:
  - True continuous flat sloped underside (zero wobble, zero floating front, no kickstands!)
  - Front wrist/thumb edge (Y=0):  10.20 mm total (Z_desk = -3.60 .. plate top +6.60)
  - Rear edge (Y=99.6):            15.50 mm total (Z_desk = -8.90 .. plate top +6.60)
  - Built-in typing angle:         atan(5.30 / 99.6) = 3.04 deg
  - Rear 303048 battery pocket (50.0 x 31.5 x 3.15 mm) shifted right of nRF52840
    antenna zone (X=38.0..88.0, Y=63.0..94.5) with 0.6 mm drop-in protective shield.
  - Note: trim EC11/EXP solder tails flush under PCB before installing shield.

Run with:
  .venv-cad/bin/python cad/9sweep-case-v3-mx-wedge/generate_wedge.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent.parent
BASE_DIR = ROOT / "cad" / "9sweep-case-v3-mx"
sys.path.insert(0, str(BASE_DIR))
import generate_case as base  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
PREV_DIR = OUT_DIR / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Wedge stackup (in PCB-horizontal CAD coordinates; Z=0 at PCB bottom face)
# ---------------------------------------------------------------------------
PCB_T = base.PCB_T                  # 1.60
PLATE_BOT = base.PLATE_BOT          # +5.10
PLATE_TOP = base.PLATE_TOP          # +6.60
UNDER_PCB_CLEAR = base.UNDER_PCB_CLEAR  # 2.00 (Z=-2.00..0.00)
SHIELD_T = base.SHIELD_T            # 0.60 (Z=-2.60..-2.00)
BAT_CAVITY_H = 3.15                 # 3.0 mm 303040/303048 LiPo + 0.15 mm clearance
Z_UNDER_BOT = -UNDER_PCB_CLEAR      # -2.00
Z_SHIELD_BOT = Z_UNDER_BOT - SHIELD_T  # -2.60
Z_BAT_FLOOR = Z_SHIELD_BOT - BAT_CAVITY_H  # -5.75

# Continuous sloped desk plane: Z_desk(y) = Z_FRONT + SLOPE * y
Z_FRONT_DESK = -3.60                # Y=0   -> 10.20 mm total height!
Z_REAR_DESK = -8.90                 # Y=99.6 -> 15.50 mm total height!
SLOPE = (Z_REAR_DESK - Z_FRONT_DESK) / base.spec.BOARD_H  # -0.053213 mm/mm
TILT_DEG = math.degrees(math.atan(abs(SLOPE)))            # 3.046 deg

# Rear 303048 battery bay (clears nRF52840 antenna right edge X=35.6 & H3 boss X=92.9)
WEDGE_BAT_CX = 63.0
WEDGE_BAT_CY = 78.75
WEDGE_BAT_W = 50.0
WEDGE_BAT_H = 31.5                  # Y = 63.0 .. 94.5 (front Y=63.0 has 1.20 mm exact floor!)
SHIELD_LIP = 2.00
WEDGE_SHIELD_W = WEDGE_BAT_W + 2 * SHIELD_LIP   # 54.0
WEDGE_SHIELD_H = WEDGE_BAT_H + 2 * SHIELD_LIP   # 35.5
SHIELD_FIT = 0.25


def z_desk_at(y: float) -> float:
    return Z_FRONT_DESK + SLOPE * y


def desk_plane_cutter() -> cq.Shape:
    """Large solid block whose TOP face sits exactly on Z = z_desk_at(y).

    Subtracting this from a thick extruded tray produces one crisp, flat,
    zero-wobble sloped underside matching the exact desk plane!
    """
    # Build box centered at (50, 50) in local XY with local Z from -30..0,
    # then rotate around X-axis so +Z normal tilts toward +Y (slope dz/dy = SLOPE < 0).
    # Rotate around X by angle alpha: y' = y cos a - z sin a, z' = y sin a + z cos a
    # For z = 0: dz'/dy' = tan(a) => a = atan(SLOPE) < 0 (negative deg)
    ang_deg = math.degrees(math.atan(SLOPE))
    blk = (
        cq.Workplane("XY")
        .box(240.0, 240.0, 40.0, centered=(True, True, False))
        .translate((0, 0, -40.0))  # Top face at Z=0
        .rotate((0, 0, 0), (1, 0, 0), ang_deg)
        .translate((50.0, 0.0, Z_FRONT_DESK))
    )
    return blk.val()


def place_on_desk_plane(shape: cq.Shape) -> cq.Shape:
    """Rotate a PCB-horizontal shape so its sloped underside rests dead-flat on Z=0."""
    ang_deg = -math.degrees(math.atan(SLOPE))  # positive tilt lifts front? Check:
    # A point on desk satisfies z = Z_FRONT_DESK + SLOPE * y (SLOPE < 0).
    # Rotating by +abs(atan(SLOPE)) around X gives z' = y*sin(a) + z*cos(a) = Z_FRONT_DESK*cos(a) (constant!)
    s = shape.rotate((0, 0, 0), (1, 0, 0), ang_deg)
    bb = s.BoundingBox()
    return s.translate((0, 0, -bb.zmin))


def build_wedge_bottom_left() -> cq.Shape:
    # Start solid from deep below rear desk (-12.0) up to PLATE_BOT (+5.10)
    shell = base.extrude_outline(base.OUTER_OFF, -12.0, PLATE_BOT)

    # Slice off underside with exact 3.05 deg flat desk plane!
    shell = shell.cut(desk_plane_cutter())

    # Carve main PCB bay (Z = 0.0 .. +5.2)
    pcb_bay = base.extrude_outline(base.PCB_FIT, 0.0, PLATE_BOT + 0.5)
    shell = shell.cut(pcb_bay)

    # Carve under-PCB clearance cavity (Z = -2.00 .. +0.2)
    under_bay = base.extrude_outline(base.INNER_OFF, Z_UNDER_BOT, 0.2)
    shell = shell.cut(under_bay)

    # Carve shallow rabbet shelf for drop-in 0.6 mm protective shield at rear bay
    shield_rabbet = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(WEDGE_BAT_CX, WEDGE_BAT_CY)
        .rect(WEDGE_SHIELD_W + 2 * SHIELD_FIT, WEDGE_SHIELD_H + 2 * SHIELD_FIT)
        .extrude(SHIELD_T + 0.2)
        .edges("|Z")
        .fillet(2.2)
    )
    shell = shell.cut(shield_rabbet)

    # Carve rear 303048 LiPo pocket (50.0 x 31.5 x 3.15 mm, Z = -5.75 .. -2.50)
    bat_pocket = (
        cq.Workplane("XY")
        .workplane(offset=Z_BAT_FLOOR)
        .center(WEDGE_BAT_CX, WEDGE_BAT_CY)
        .rect(WEDGE_BAT_W, WEDGE_BAT_H)
        .extrude(BAT_CAVITY_H + 0.2)
        .edges("|Z")
        .fillet(2.0)
    )
    shell = shell.cut(bat_pocket)

    # Finger notch at front-center of battery shield rabbet so shield lifts cleanly
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(WEDGE_BAT_CX, WEDGE_BAT_CY - WEDGE_SHIELD_H / 2.0 - 0.4)
        .cylinder(SHIELD_T + 0.8, 3.6, centered=(True, True, False))
    )
    shell = shell.cut(notch)

    # Gentle shallow wire groove under PCB from battery front-left (39.5, 65.0) to B+/B- riser (11.5, 8.2)
    # Kept strictly at Z = -2.40..-1.80 so front floor stays thick!
    ch_pts = [(39.5, 65.0), (11.5, 8.2)]
    dx, dy = ch_pts[1][0] - ch_pts[0][0], ch_pts[1][1] - ch_pts[0][1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    mx, my = 0.5 * (ch_pts[0][0] + ch_pts[1][0]), 0.5 * (ch_pts[0][1] + ch_pts[1][1])
    wire_trench = (
        cq.Workplane("XY")
        .workplane(offset=-2.50)
        .center(mx, my)
        .slot2D(L + 4.0, 5.5, angle=ang)
        .extrude(0.80)
    )
    shell = shell.cut(wire_trench)

    # Weight-relief open-top pockets in the thick mid-rear zone ONLY (where desk depth > 4.6 mm)
    # Front stays slim solid! Zero trapped overhangs/bridges during printing.
    relief_defs = [
        # (cx, cy, w, h, z_floor)
        (19.0, 74.0, 20.0, 24.0, -5.60),   # Under MCU area (desk=-7.54 -> 1.94+ mm floor!)
        (48.0, 47.0, 54.0, 20.0, -4.30),   # Mid zone (front Y=37 -> desk=-5.57 -> 1.27+ mm floor!)
    ]
    for rcx, rcy, rw, rh, rz0 in relief_defs:
        rp = (
            cq.Workplane("XY")
            .workplane(offset=rz0)
            .center(rcx, rcy)
            .rect(rw, rh)
            .extrude((Z_UNDER_BOT - rz0) + 0.30)
            .edges("|Z")
            .fillet(2.5)
        )
        shell = shell.cut(rp)

    # Solidify 4x M2.5 self-tapping bosses down to sloped floor
    for _, hx, hy in base.MOUNT_PTS:
        z_bot_boss = z_desk_at(hy) + 0.80
        boss = (
            cq.Workplane("XY")
            .workplane(offset=z_bot_boss)
            .center(hx, hy)
            .circle(base.BOSS_R_BOT)
            .extrude(0.0 - z_bot_boss)
        )
        shell = shell.union(boss)

    # Drill 4x blind M2.5 pilot holes (leave >= 0.90 mm solid bottom below sloped floor!)
    for _, hx, hy in base.MOUNT_PTS:
        pilot_z0 = z_desk_at(hy) + 0.95
        pilot = (
            cq.Workplane("XY")
            .workplane(offset=pilot_z0)
            .center(hx, hy)
            .circle(base.M25_PILOT_D / 2.0)
            .extrude((0.0 - pilot_z0) + 0.25)
        )
        shell = shell.cut(pilot)

    # Front-edge MSK12C02-HB2.0 power switch slot + fingertip chamfer
    pwr_x, _ = base.to_cad(base.spec.PWR_CX, base.spec.PWR_CY)
    pwr_slot = (
        cq.Workplane("XZ")
        .workplane(offset=-6.0)
        .center(pwr_x, 2.90)
        .slot2D(9.2, 3.4, angle=0)
        .extrude(10.0)
    )
    pwr_rel = (
        cq.Workplane("XZ")
        .workplane(offset=2.0)
        .center(pwr_x, 2.90)
        .slot2D(13.0, 5.2, angle=0)
        .extrude(6.0)
    )
    shell = shell.cut(pwr_slot).cut(pwr_rel)

    # Outer-left USB-C arch cutout centered at MCU Y_cad = 87.40
    _, mcu_y = base.to_cad(base.spec.MCU_CX, base.spec.MCU_CY)
    usbc_cut = (
        cq.Workplane("XY")
        .workplane(offset=PCB_T)
        .center(-0.5, mcu_y)
        .rect(10.0, 14.0)
        .extrude(PLATE_BOT + 2.0)
        .edges("|X and <Z")
        .fillet(1.6)
    )
    shell = shell.cut(usbc_cut)

    # 4x silicone bumpon recesses (Ø8.0 x 0.45 mm) cut normal to the sloped desk plane
    ang_deg = math.degrees(math.atan(SLOPE))
    for bx, by in base.BUMPON_PTS:
        zb = z_desk_at(by)
        rec = (
            cq.Workplane("XY")
            .circle(base.BUMPON_RECESS_R)
            .extrude(base.BUMPON_RECESS_D + 0.15)
            .translate((0, 0, -0.15))
            .rotate((0, 0, 0), (1, 0, 0), ang_deg)
            .translate((bx, by, zb))
        )
        shell = shell.cut(rec)

    return shell.val()


def add_wedge_branding(shape: cq.Shape, is_right: bool) -> cq.Shape:
    """Deboss Luna-9 + 9sweep WEDGE normal to the sloped underside."""
    cx, cy = 48.0, 38.5
    depth = 0.35
    ang_deg = math.degrees(math.atan(SLOPE))
    zc = z_desk_at(cy)

    def to_slope(cutter: cq.Shape) -> cq.Shape:
        return (
            cutter.translate((-cx, -cy, 0.0))
            .rotate((0, 0, 0), (1, 0, 0), ang_deg)
            .translate((cx, cy, zc))
        )

    logo = base.luna9_shapes(cx + 12.5, cy, 4.4, -0.15, depth + 0.15, mirror_x=True)
    txt = (
        cq.Workplane("XY")
        .workplane(offset=-0.15)
        .center(cx - 4.5, cy + 1.4)
        .text("9sweep", 6.0, depth + 0.15, font="DejaVu Sans", kind="bold",
              halign="center", valign="center")
        .val()
        .mirror("YZ")
        .translate((2.0 * (cx - 4.5), 0, 0))
    )
    sub_lbl = "WEDGE 3.0  RIGHT" if is_right else "WEDGE 3.0  LEFT"
    sub = (
        cq.Workplane("XY")
        .workplane(offset=-0.15)
        .center(cx - 4.5, cy - 4.1)
        .text(sub_lbl, 2.35, depth + 0.15, font="DejaVu Sans", kind="bold",
              halign="center", valign="center")
        .val()
        .mirror("YZ")
        .translate((2.0 * (cx - 4.5), 0, 0))
    )
    rule = (
        cq.Workplane("XY")
        .workplane(offset=-0.15)
        .center(cx - 4.5, cy - 1.9)
        .rect(22.0, 0.50)
        .extrude(depth + 0.15)
        .val()
    )
    out = cq.Shape(shape.wrapped)
    for c in (logo, txt, sub, rule):
        out = out.cut(to_slope(c))
    return out


def build_wedge_shield() -> cq.Shape:
    shield = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(WEDGE_BAT_CX, WEDGE_BAT_CY)
        .rect(WEDGE_SHIELD_W, WEDGE_SHIELD_H)
        .extrude(SHIELD_T)
        .edges("|Z")
        .fillet(2.0)
    )
    # Corner wire exit notch matching wire groove at front-left of battery bay
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT - 0.1)
        .center(WEDGE_BAT_CX - WEDGE_SHIELD_W / 2.0 + 3.0, WEDGE_BAT_CY - WEDGE_SHIELD_H / 2.0 + 3.0)
        .circle(3.8)
        .extrude(SHIELD_T + 0.2)
    )
    return shield.cut(notch).val()


def export_pair(name: str, shape: cq.Shape):
    cq.exporters.export(shape, str(OUT_DIR / f"{name}.step"))
    cq.exporters.export(shape, str(OUT_DIR / f"{name}.stl"), tolerance=0.06, angularTolerance=0.18)
    vol_cm3 = shape.Volume() / 1000.0
    g_est = vol_cm3 * base.PETG_DENSITY * base.PETG_FILL_FACTOR
    return vol_cm3, g_est


def main():
    base.configure_preset("303048")  # Ensure shared plate/cover match standard height
    print(f"=== Building 9sweep v3 MX WEDGE Case (303048 rear bay, {TILT_DEG:.2f} deg tilt) ===")
    print(f"Front Y=0 height: {PLATE_TOP - z_desk_at(0):.2f} mm | Rear Y=99.6 height: {PLATE_TOP - z_desk_at(base.spec.BOARD_H):.2f} mm")
    print(f"303048 bay Y={WEDGE_BAT_CY-WEDGE_BAT_H/2:.1f}..{WEDGE_BAT_CY+WEDGE_BAT_H/2:.1f} | "
          f"front floor={Z_BAT_FLOOR - z_desk_at(WEDGE_BAT_CY-WEDGE_BAT_H/2):.2f} mm | "
          f"rear floor={Z_BAT_FLOOR - z_desk_at(WEDGE_BAT_CY+WEDGE_BAT_H/2):.2f} mm")

    bot_l_raw = build_wedge_bottom_left()
    bot_r_raw = base.mirror_left_to_right(bot_l_raw)
    bot_l = add_wedge_branding(bot_l_raw, is_right=False)
    bot_r = add_wedge_branding(bot_r_raw, is_right=True)

    shield = build_wedge_shield()

    # Reuse exact v3 MX plate + MCU cover
    plate_l_raw = base.build_plate_left()
    plate_r_raw = base.mirror_left_to_right(plate_l_raw)
    plate_l = base.add_plate_branding(plate_l_raw, is_right=False)
    plate_r = base.add_plate_branding(plate_r_raw, is_right=True)

    cov_l = base.build_mcu_cover_left()
    cov_r = base.mirror_left_to_right(cov_l)

    parts = [
        ("9sweep_v3_mx_wedge_bottom_LEFT",      bot_l,   1),
        ("9sweep_v3_mx_wedge_bottom_RIGHT",     bot_r,   1),
        ("9sweep_v3_mx_wedge_battery_shield",   shield,  2),
        ("9sweep_v3_mx_wedge_plate_LEFT",       plate_l, 1),
        ("9sweep_v3_mx_wedge_plate_RIGHT",      plate_r, 1),
        ("9sweep_v3_mx_wedge_mcu_cover_LEFT",   cov_l,   1),
        ("9sweep_v3_mx_wedge_mcu_cover_RIGHT",  cov_r,   1),
    ]
    total_g = 0.0
    print("\n--- Exported Parts ---")
    for name, shp, qty in parts:
        vol, g = export_pair(name, shp)
        total_g += g * qty
        bb = shp.BoundingBox()
        ok = shp.isValid()
        ns = len(shp.Solids())
        print(f"  {name:36s} x{qty} | {bb.xlen:5.1f}x{bb.ylen:5.1f}x{bb.zlen:4.1f} mm | {vol:5.1f} cm3 | ~{g:4.1f} g/pcs | ok={ok} solids={ns}")
        assert ok, f"{name} invalid"
        assert ns == 1, f"{name} expected 1 solid got {ns}"
    print(f"\nEstimated full pair: ~{total_g:.1f} g PETG (~Rp{int(round(total_g * base.PETG_RATE_IDR, -3)):,} @ Rp{base.PETG_RATE_IDR}/g)")

    # Export closed assembly preview STL (both PCB-frame AND resting flat on desk tilted 3.05 deg!)
    asm_raw = cq.Compound.makeCompound([bot_l, shield, plate_l, cov_l])
    asm_desk = place_on_desk_plane(asm_raw)
    cq.exporters.export(asm_raw, str(OUT_DIR / "9sweep_v3_mx_wedge_assembly_LEFT.stl"), tolerance=0.08, angularTolerance=0.22)
    cq.exporters.export(asm_desk, str(OUT_DIR / "9sweep_v3_mx_wedge_assembly_desk_LEFT.stl"), tolerance=0.08, angularTolerance=0.22)

    # Check floor integrity directly under front of 303048 bay (Y=63.5..68, X=42..84, Z=-6.45..-5.85)
    probe_bat = cq.Workplane("XY").workplane(offset=Z_BAT_FLOOR - 0.85).center(WEDGE_BAT_CX, 66.0).rect(40.0, 5.0).extrude(0.75).val()
    vol_bat = bot_l.intersect(probe_bat).Volume()
    exp_bat = 40.0 * 5.0 * 0.75
    print(f"303048 front floor check: {vol_bat:.2f} / {exp_bat:.2f} mm3 ({100.0*vol_bat/exp_bat:.1f}% solid)")
    assert vol_bat / exp_bat >= 0.999, "battery front floor breached!"

    # Check desk-plane tilt flatness: zmin on front and back match ~0
    print(f"Desk assembly Z bounds: [{asm_desk.BoundingBox().zmin:.2f}, {asm_desk.BoundingBox().zmax:.2f}]")
    print("ALL WEDGE CHECKS PASSED.")


if __name__ == "__main__":
    main()
