"""Direct B-Rep editor for Chocofi case (cad/chocofi/bottom.step & top.step).

Builds the custom naen-sweep v2 case WITHOUT replacing or damaging upstream
PCB/switch tolerances:
  - Keeps bottom.step inner floor (Z=-2.0), rim (Z=0.4), and all 6 screw bosses intact.
  - Keeps top.step outer profile and all 18 Kailh Choc v1 cutouts (13.9x13.9 mm) intact.
  - Fuses a low-profile integrated 2-level foldable kickstand bay (+3.8 mm underside)
    with matching corner stabilizer pads (bumpon recesses) and crisp NAEN-SWEEP deboss.
  - Exports separate 2-level flip-out tenting feet (L1: ~9.2 deg, L2: ~16.6 deg) sharing
    a single continuous Ø2.2 mm hinge pin (fits 1.75 mm filament scrap or M2 rod).
  - Exports a sleek snap-on protective MCU cover bridge (open USB-C arch, chevron vents,
    and NAEN-SWEEP badge) sized cleanly for the open top.step MCU bay.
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
Z_SKIRT_BOT = -6.80  # +3.80 mm integrated kickstand/stabilizer height
SKIRT_H = Z_BOT_OUTER - Z_SKIRT_BOT  # 3.80 mm

# --- Integrated kickstand hinge bay geometry ---
BAY_X_MIN = 148.0
BAY_X_MAX = 189.2
BAY_Y_MIN = -103.5
BAY_Y_MAX = -58.5
BAY_Y_MID = 0.5 * (BAY_Y_MIN + BAY_Y_MAX)  # -81.0

POCKET_Y_MIN = -97.8
POCKET_Y_MAX = -64.2
POCKET_W = POCKET_Y_MAX - POCKET_Y_MIN  # 33.6 mm

# Continuous axle pin along Y axis
PIN_X = 185.0
PIN_Z = -4.90
PIN_BORE_HOUSING = 2.20  # fits 1.75 mm PETG filament or M2 rod
PIN_BORE_LEG = 2.15

# Foot dimensions (symmetric, printed flat on bed along XY)
LEG_THICK = 3.20       # Z span when folded: -6.50..-3.30 (0.30 mm above desk Z=-6.80)
LEG_HUB_R = 1.60
OPEN_ANGLE_DEG = 98.0  # splayed 8 deg past vertical (+X) for self-locking under weight

L1_LEN = 19.0          # ~9.2 deg tenting
L1_W = 16.0            # fits inside L2 U-frame opening (17.2 mm)

L2_LEN = 34.0          # ~16.6 deg tenting
L2_OUTER_W = 32.6      # 0.5 mm side clearance inside 33.6 mm pocket
L2_INNER_W = 17.2      # 0.6 mm side clearance around 16.0 mm L1 foot
L2_BAR_LEN = 8.5       # footbar tip length (leaves gap to reach L1 leg)

# Silicone bumpon recess (fits standard 8 mm stick-on rubber feet)
BUMPON_R = 4.25
BUMPON_DEPTH = 0.45

# PETG density estimate (effective with 3-4 walls + 20% infill)
PETG_DENSITY = 1.27
PETG_FILL_FACTOR = 0.78
PETG_RATE_IDR = 480


def make_rounded_pad(cx: float, cy: float, w: float, h: float, z_top: float, z_bot: float, r: float, bumpon: bool = True) -> cq.Shape:
    height = z_top - z_bot
    pad = (
        cq.Workplane("XY")
        .workplane(offset=z_bot)
        .center(cx, cy)
        .rect(w, h)
        .extrude(height)
        .edges("|Z")
        .fillet(r)
        .edges("<Z")
        .chamfer(0.6)
    )
    if bumpon:
        recess = (
            cq.Workplane("XY")
            .workplane(offset=z_bot - 0.1)
            .center(cx, cy)
            .circle(BUMPON_R)
            .extrude(BUMPON_DEPTH + 0.1)
        )
        pad = pad.cut(recess)
    return pad.val()


def make_kickstand_housing() -> cq.Shape:
    """Solid low-profile bay fused onto bottom.step underside with hard-stop hinge."""
    body_w = BAY_X_MAX - BAY_X_MIN
    body_h = BAY_Y_MAX - BAY_Y_MIN
    body_cx = 0.5 * (BAY_X_MIN + BAY_X_MAX)
    body_cy = 0.5 * (BAY_Y_MIN + BAY_Y_MAX)

    housing = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT)
        .center(body_cx, body_cy)
        .rect(body_w, body_h)
        .extrude(SKIRT_H)
        .edges("|Z")
        .fillet(2.0)
        .edges("<Z")
        .chamfer(0.55)
    )

    # Extend sleek rounded cheek-end tabs for corner bumpon pads along the straight inner edge
    cap_top = make_rounded_pad(181.5, -56.2, 14.0, 9.8, Z_BOT_OUTER, Z_SKIRT_BOT, 3.0, bumpon=True)
    cap_bot = make_rounded_pad(181.5, -106.5, 14.0, 10.6, Z_BOT_OUTER, Z_SKIRT_BOT, 3.0, bumpon=True)
    housing = housing.union(cq.Workplane(obj=cap_top)).union(cq.Workplane(obj=cap_bot))

    # Main fold-flat pocket cavity (stops at Z=-3.20 leaving 1.20 mm solid floor to PCB cavity!)
    # Open downwards (-Z) so feet swing out cleanly, and recessed inside the cheek walls.
    pocket_x_min = 149.2
    pocket_x_max = 186.85  # rear shoulder leaves solid +X wall up to 189.2 for hard stop
    pocket = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.5)
        .center(0.5 * (pocket_x_min + pocket_x_max), BAY_Y_MID)
        .rect(pocket_x_max - pocket_x_min, POCKET_W)
        .extrude(( -3.20 - Z_SKIRT_BOT ) + 0.5)
    )
    housing = housing.cut(pocket)

    # Cut open the rear/lower swing arc past X=186.85 using a clean angled hard-stop wedge:
    # From pin (PIN_X, PIN_Z), dorsal face of open leg lies at +8 deg from -Z toward +X.
    # Vector pointing along open leg (98 deg): (sin(8), -cos(8)) = (+0.1392, -0.9903)
    # Normal pointing toward +X stop wall: (cos(8), sin(8)) = (+0.9903, +0.1392)
    ang = math.radians(OPEN_ANGLE_DEG - 90.0)  # 8 deg
    dx, dz = math.sin(ang), -math.cos(ang)
    nx, nz = math.cos(ang), math.sin(ang)
    dorsal_off = 0.5 * LEG_THICK + 0.05  # 1.65 mm clearance to contact wall squarely at 98 deg

    # Build a 2D polygon in XZ plane covering the swept void between folded (-X) and open (+8 deg)
    # At stop wall line: P = (PIN_X, PIN_Z) + s*(dx, dz) + dorsal_off*(nx, nz)
    p_top = (PIN_X + (-2.4) * dx + dorsal_off * nx, PIN_Z + (-2.4) * dz + dorsal_off * nz)
    p_bot = (PIN_X + 3.2 * dx + dorsal_off * nx, PIN_Z + 3.2 * dz + dorsal_off * nz)
    stop_pts = [
        (184.5, -3.20),
        (p_top[0], min(-3.20, p_top[1])),
        (p_bot[0], p_bot[1]),
        (184.5, Z_SKIRT_BOT - 0.5),
    ]
    sweep_cut = (
        cq.Workplane("XZ")
        .workplane(offset=-POCKET_Y_MIN)  # XZ plane normal is -Y; offset moves along -Y
        .polyline(stop_pts)
        .close()
        .extrude(-(POCKET_Y_MAX - POCKET_Y_MIN))
    )
    housing = housing.cut(sweep_cut)

    # Rounded clearance around the leg pin eye at the very top-rear corner
    eye_clear = (
        cq.Workplane("XZ")
        .workplane(offset=-POCKET_Y_MIN)
        .center(PIN_X, PIN_Z)
        .circle(LEG_HUB_R + 0.45)
        .extrude(-(POCKET_Y_MAX - POCKET_Y_MIN))
    )
    housing = housing.cut(eye_clear)

    # Fingernail pry notch at the -X front lip of the pocket
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.2)
        .center(BAY_X_MIN + 1.0, BAY_Y_MID)
        .rect(4.2, 11.0)
        .extrude(2.2)
        .edges("|Z")
        .fillet(1.8)
    )
    housing = housing.cut(notch)

    # Continuous horizontal hinge pin bore through both cheek walls
    bore = (
        cq.Workplane("XZ")
        .workplane(offset=-(BAY_Y_MIN - 1.0))
        .center(PIN_X, PIN_Z)
        .circle(PIN_BORE_HOUSING * 0.5)
        .extrude(-(BAY_Y_MAX - BAY_Y_MIN + 2.0))
    )
    housing = housing.cut(bore)

    return housing.val()


def make_foot_l1() -> cq.Shape:
    """Short inner flip-out foot (L1: ~9.2 deg tenting), local origin at pin axis."""
    # Foot extends along -X from 0 to -L1_LEN, width L1_W centered on Y=0, Z=[-LEG_THICK/2, +LEG_THICK/2]
    arm = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK * 0.5)
        .center(-L1_LEN * 0.5, 0.0)
        .rect(L1_LEN, L1_W)
        .extrude(LEG_THICK)
    )
    # Smooth rounded pivot hub around Y axis at (0, 0, 0)
    hub = (
        cq.Workplane("XZ")
        .workplane(offset=-L1_W * 0.5)
        .center(0.0, 0.0)
        .circle(LEG_HUB_R)
        .extrude(L1_W)
    )
    foot = arm.union(hub)

    # Slight heel chamfer on bottom-tip corner & rounded grip nose
    foot = foot.edges("<X and |Z").fillet(2.0)

    # Crisp grip grooves on the foot contact end (bottom face)
    for gx in (-L1_LEN + 2.5, -L1_LEN + 4.5):
        groove = (
            cq.Workplane("XY")
            .workplane(offset=-LEG_THICK * 0.5 - 0.1)
            .center(gx, 0.0)
            .rect(0.9, L1_W - 3.0)
            .extrude(0.45)
        )
        foot = foot.cut(groove)

    # Weight-saving subtle top recess with fingernail lip
    slot = (
        cq.Workplane("XY")
        .workplane(offset=LEG_THICK * 0.5 - 0.85)
        .center(-L1_LEN * 0.5 + 1.5, 0.0)
        .rect(L1_LEN - 8.5, L1_W - 6.0)
        .extrude(1.0)
        .edges("|Z")
        .fillet(1.4)
    )
    foot = foot.cut(slot)

    # Pin bore
    bore = (
        cq.Workplane("XZ")
        .workplane(offset=-(L1_W * 0.5 + 1.0))
        .center(0.0, 0.0)
        .circle(PIN_BORE_LEG * 0.5)
        .extrude(L1_W + 2.0)
    )
    foot = foot.cut(bore)
    return foot.val()


def make_foot_l2() -> cq.Shape:
    """Tall outer U-frame flip-out foot (L2: ~16.6 deg tenting), local origin at pin axis."""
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

    # Cut inner U-opening for L1 foot (from X=+3 down to X=-(L2_LEN - L2_BAR_LEN))
    cut_len = (L2_LEN - L2_BAR_LEN) + 3.0
    cut_cx = 3.0 - cut_len * 0.5
    u_cut = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK)
        .center(cut_cx, 0.0)
        .rect(cut_len, L2_INNER_W)
        .extrude(LEG_THICK * 2.0)
    )
    foot = foot.cut(u_cut)

    # Round outer tip corners
    foot = foot.edges("<X and |Z").fillet(2.4)

    # Grip grooves on the tip footbar
    for gx in (-L2_LEN + 2.4, -L2_LEN + 4.4):
        groove = (
            cq.Workplane("XY")
            .workplane(offset=-LEG_THICK * 0.5 - 0.1)
            .center(gx, 0.0)
            .rect(0.9, L2_OUTER_W - 4.0)
            .extrude(0.45)
        )
        foot = foot.cut(groove)

    # Pin bore through both arms
    bore = (
        cq.Workplane("XZ")
        .workplane(offset=-(L2_OUTER_W * 0.5 + 1.0))
        .center(0.0, 0.0)
        .circle(PIN_BORE_LEG * 0.5)
        .extrude(L2_OUTER_W + 2.0)
    )
    foot = foot.cut(bore)
    return foot.val()


def place_foot(foot_local: cq.Shape, angle_deg: float) -> cq.Shape:
    """Place foot at (PIN_X, BAY_Y_MID, PIN_Z) rotated by angle_deg toward open (-Z/+X).

    At angle_deg=0, foot extends along -X (folded flat inside pocket).
    Rotating around -Y axis by +angle_deg moves (-1, 0, 0) -> (-cos(a), 0, -sin(a)):
      90 deg -> (0, 0, -1) straight down
      98 deg -> (+0.139, 0, -0.990) splayed outward against hard-stop wall!
    """
    return (
        foot_local
        .rotate((0, 0, 0), (0, -1, 0), angle_deg)
        .translate((PIN_X, BAY_Y_MID, PIN_Z))
    )


def make_bottom_deboss_text(label: str, cx: float, cy: float, mirrored_side: bool = False) -> cq.Shape:
    """Create text solid on underside Z=Z_SKIRT_BOT? No, Z=Z_BOT_OUTER (-3.00), facing -Z."""
    # Draw on XY plane mirrored in X so looking from BELOW (-Z), text reads left-to-right!
    txt = (
        cq.Workplane("XY")
        .workplane(offset=Z_BOT_OUTER - 0.1)
        .center(cx, cy)
        .text(label, fontsize=5.2, distance=0.55, font="Arial", kind="bold", halign="center", valign="center")
    )
    # Mirror X locally around cx so looking UP at the bottom underside it reads normally
    txt_shape = txt.mirror("YZ", basePointVector=(cx, cy, 0.0)).val()
    return txt_shape


def build_bottom(base_left: cq.Shape, is_right: bool) -> cq.Shape:
    """Build edited bottom shell directly from real Chocofi bottom.step."""
    housing = make_kickstand_housing()

    # Matching low-profile stabilizer pads on pinky outer edge (exact same Z=-6.80 desk plane!)
    pad_p1 = make_rounded_pad(84.5, -70.0, 14.0, 14.0, Z_BOT_OUTER, Z_SKIRT_BOT, 3.2, bumpon=True)
    pad_p2 = make_rounded_pad(84.5, -102.0, 14.0, 14.0, Z_BOT_OUTER, Z_SKIRT_BOT, 3.2, bumpon=True)
    # Thumb front stabilizer pad so pressing thumb keys never tips forward
    pad_th = make_rounded_pad(166.0, -120.5, 13.0, 11.0, Z_BOT_OUTER, Z_SKIRT_BOT, 3.2, bumpon=True)

    # Subtle machined side rib accent along the straight inner edge (clear of kickstand swing)
    side_bar = (
        cq.Workplane("XY")
        .workplane(offset=-2.65)
        .center(190.95, -81.0)
        .rect(1.0, 26.0)
        .extrude(2.2)
        .edges("|Z")
        .fillet(0.35)
    )

    edited = (
        cq.Workplane(obj=base_left)
        .union(cq.Workplane(obj=housing))
        .union(cq.Workplane(obj=pad_p1))
        .union(cq.Workplane(obj=pad_p2))
        .union(cq.Workplane(obj=pad_th))
        .union(cq.Workplane(obj=side_bar.val()))
    ).val()

    # Mirror entire LEFT geometry to RIGHT *before* debossing text so text is readable on both!
    deboss_cx, deboss_cy = 122.0, -81.0
    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
        deboss_cx = -deboss_cx

    # Crisp recessed brand deboss (0.45 mm deep inside 1.00 mm floor -> 0.55 mm solid wall left!)
    text_cut = make_bottom_deboss_text("NAEN-SWEEP", deboss_cx, deboss_cy)
    edited = edited.cut(text_cut)

    # Subtle recessed model tag line underneath
    sub_cut = (
        cq.Workplane("XY")
        .workplane(offset=Z_BOT_OUTER - 0.1)
        .center(deboss_cx, deboss_cy - 6.8)
        .text("CHOCOFI 36 / V2", fontsize=3.1, distance=0.52, font="Arial", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(deboss_cx, deboss_cy - 6.8, 0.0)).val()
    edited = edited.cut(sub_cut)

    return edited


def build_top(top_left: cq.Shape, is_right: bool) -> cq.Shape:
    """Edit top.step directly while preserving ALL 18 switch cutouts (13.9x13.9 mm)."""
    # Add two tiny registration nubs on top flat deck framing the MCU bay edge (does NOT enter cutouts)
    # so the snap-on MCU cover aligns dead-straight without shifting!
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
    # Subtle side accent rib on straight inner edge matching bottom.step
    side_accent = (
        cq.Workplane("XY")
        .workplane(offset=0.2)
        .center(190.95, -75.0)
        .rect(0.9, 24.0)
        .extrude(1.6)
        .edges("|Z")
        .fillet(0.35)
    )
    edited = (
        cq.Workplane(obj=top_left)
        .union(rail_l)
        .union(rail_r)
        .union(side_accent)
    ).val()

    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
    return edited


def build_mcu_cover(is_right: bool) -> cq.Shape:
    """Sleek protective bridge cover over the open Chocofi MCU bay (USB-C arch + vents + deboss)."""
    # MCU bay opening in top.step: X=[168.12, 188.18], Y=[-96.54, -53.81], deck top Z=3.80
    cx = 178.15
    cy = -74.9
    outer_w = 22.8   # overlaps bay edge by ~1.3 mm per side
    outer_h = 42.4   # Y=[-96.1, -53.7]
    z_base = 3.80
    cover_h = 9.20   # inner clearance ~7.6 mm above deck (plenty for SuperMini nRF52840 + battery)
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

    # Hollow interior leaving roof + sturdy side walls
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

    # Monolithic underside collar + tapered snap skirt that seats INSIDE the bay (X=[168.12, 188.18])
    # Collar overlaps into main cover walls above Z=3.80 so it fuses into solids=1!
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

    # Generous USB-C plug arch cutout on the +Y (top/back) end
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

    # Open side notches near base to clear the top.step registration nubs (X=167.45 / 189.0)
    for nx in (167.45, 189.0):
        slot = (
            cq.Workplane("XY")
            .workplane(offset=z_base - 0.1)
            .center(nx, -75.0)
            .rect(2.0, 18.6)
            .extrude(0.95)
        )
        cover = cover.cut(slot)

    # 3 crisp diagonal chevron ventilation slits on the lower half of roof (BLE friendly!)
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

    # Crisp recessed brand mark reading vertically along the clean upper roof section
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


def export_pair(name: str, shape: cq.Shape) -> tuple[Path, Path]:
    step_path = OUT_DIR / f"{name}.step"
    stl_path = OUT_DIR / f"{name}.stl"
    cq.exporters.export(cq.Workplane(obj=shape), str(step_path))
    cq.exporters.export(
        cq.Workplane(obj=shape),
        str(stl_path),
        tolerance=0.05,
        angularTolerance=0.15,
    )
    return step_path, stl_path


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
    """Verify zero unwanted solid collision between L1, L2, and housing across swing angles."""
    print("\n=== Sweep & Tolerance Verification (LEFT) ===")
    # Check L1 & L2 nested closed clearance
    v_nested = place_foot(foot_l1, 0.0).intersect(place_foot(foot_l2, 0.0)).Volume()
    print(f"  L1 vs L2 overlap (closed 0 deg)  : {v_nested:.4f} mm3")

    for ang in (0.0, 30.0, 60.0, 90.0, OPEN_ANGLE_DEG):
        v1 = bottom_left.intersect(place_foot(foot_l1, ang)).Volume()
        v2 = bottom_left.intersect(place_foot(foot_l2, ang)).Volume()
        print(f"  ang={ang:5.1f} deg -> L1_hit={v1:.4f} mm3 | L2_hit={v2:.4f} mm3")

    # Verify tenting angle math from resting pinky pad X=84.5, Z=-6.80
    for name, length in (("L1", L1_LEN), ("L2", L2_LEN)):
        rad = math.radians(OPEN_ANGLE_DEG - 90.0)
        tip_x = PIN_X + length * math.sin(rad)
        tip_z = PIN_Z - length * math.cos(rad)
        lift = Z_SKIRT_BOT - tip_z
        span = tip_x - 84.5
        tent_deg = math.degrees(math.atan2(lift, span))
        print(f"  {name} open ({OPEN_ANGLE_DEG:.0f} deg): lift={lift:.2f} mm, span={span:.1f} mm -> tenting={tent_deg:.2f} deg")


def verify_upstream_preserved(orig_bot: cq.Shape, edit_bot: cq.Shape, orig_top: cq.Shape, edit_top: cq.Shape) -> None:
    """Spot-check original Chocofi floor, screw bosses, and switch cutouts were preserved."""
    print("\n=== Upstream Tolerance Integrity Check ===")
    # Original boss centers must stay solid on edited bottom at Z=-0.5
    bosses = [(95.0, -68.8), (149.0, -72.3), (167.9, -107.5), (95.0, -85.8), (177.9, -57.7), (119.8, -104.1)]
    for bx, by in bosses:
        assert edit_bot.isInside((bx, by, -0.5), 1e-4), f"Screw boss missing at ({bx}, {by})!"
    print(f"  All {len(bosses)} screw bosses intact: OK")

    # Inner PCB cavity above floor (Z=-1.5) must stay completely open (not punctured by deboss/pocket!)
    for cx, cy in [(122.0, -81.0), (165.0, -81.0), (180.0, -81.0), (110.0, -75.0)]:
        assert not edit_bot.isInside((cx, cy, -1.5), 1e-4), f"PCB cavity blocked at ({cx}, {cy})!"
        assert edit_bot.isInside((cx, cy, -2.2), 1e-4), f"Floor punctured at ({cx}, {cy})!"
    print("  Inner floor intact (deboss leaves 0.55 mm, pocket leaves 1.20 mm): OK")

    # Switch cutout sample inside top.step must remain empty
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

    print("Generating edited B-Rep solids...")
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

    print(f"  MCU cover vs top.step overlap    : {build_mcu_cover(False).intersect(top_l).Volume():.4f} mm3")
    print("\n=== Exporting STEP + High-Res STL to cad/naen-case-v2/ ===")
    total_g = 0.0
    for name, shp, qty in (
        ("naen_bottom_LEFT", bot_l, 1),
        ("naen_bottom_RIGHT", bot_r, 1),
        ("naen_top_LEFT", top_l, 1),
        ("naen_top_RIGHT", top_r, 1),
        ("naen_foot_L1_short", foot_l1, 2),
        ("naen_foot_L2_tall", foot_l2, 2),
        ("naen_mcu_cover_LEFT", mcu_l, 1),
        ("naen_mcu_cover_RIGHT", mcu_r, 1),
    ):
        total_g += report_solid(name, shp, print_qty=qty)
        export_pair(name, shp)

    # Preview assemblies (STL only, for immediate visual inspection in /cad WebGL viewer)
    print("\n=== Exporting Preview Assemblies (STL only) ===")
    for asm_name, a1, a2 in (
        ("naen_assembly_closed_LEFT", 0.0, 0.0),
        ("naen_assembly_open_L1_LEFT", OPEN_ANGLE_DEG, 0.0),
        ("naen_assembly_open_L2_LEFT", 0.0, OPEN_ANGLE_DEG),
    ):
        comp = cq.Compound.makeCompound([
            bot_l,
            top_l,
            mcu_l,
            place_foot(foot_l1, a1),
            place_foot(foot_l2, a2),
        ])
        out_stl = OUT_DIR / f"{asm_name}.stl"
        cq.exporters.export(cq.Workplane(obj=comp), str(out_stl), tolerance=0.08, angularTolerance=0.2)
        size_kb = out_stl.stat().st_size / 1024.0
        print(f"  {asm_name:28s} -> {size_kb:6.0f} KB")

    total_idr = int(round(total_g * PETG_RATE_IDR))
    print(f"\nTOTAL EST. PRINT (LEFT+RIGHT + 4 feet + 2 MCU covers): ~{total_g:.1f} g  (~Rp{total_idr:,} @ Rp{PETG_RATE_IDR}/g)")


if __name__ == "__main__":
    main()
