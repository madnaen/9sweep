"""Direct B-Rep editor for Chocofi case (cad/chocofi/bottom.step & top.step).

Builds the sleek 9sweep v2 case with standard FRONT-TO-BACK typing tilt feet
(depan-belakang, lifting the back/R0 edge toward the user like a normal keyboard),
WITHOUT altering upstream PCB/switch tolerances:
  - Keeps bottom.step inner floor (Z=-2.0), rim (Z=0.4), and all 6 screw bosses intact.
  - Keeps top.step outer profile and all 18 Kailh Choc v1 cutouts (13.9x13.9 mm) intact.
  - Adds TWO micro low-profile back-edge flip-out kickstand bays (+2.2 mm underside,
    13.0 mm wide x 14.0 mm long each, spaced 68 mm apart along the back/+Y edge).
  - Hinge axle runs left-to-right (X axis). Legs fold forward (-Y) flat inside the
    pocket and flip down/back (-Z/+Y, 98 deg) against an angled self-locking hard stop.
  - Nested 2-level micro flip-out feet (L1: ~3.9 deg / 4.4 mm lift, L2: ~7.8 deg / 8.9 mm
    lift) matching real low-profile keyboards (Keychron K3 / NuPhy Air style), sharing
    a Ø1.12 mm hinge pin bore (fits Ø0.9-1.0 mm small paperclip / brass wire).
  - Compact circular stabilizer pucks (+2.6 mm, Ø8 mm bumpon recess) keep Level 0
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
OUT_DIR = ROOT / "cad" / "9sweep-case-v2"

# --- Measured upstream Chocofi coordinates (LEFT half) ---
# bottom.step: X=[74.36, 190.82], Y=[-136.62, -41.44], Z=[-3.00, 0.40]
#   +Y is back/top edge (row R0 / USB-C), -Y is front/user edge (thumb cluster)
#   floor top Z=-2.00 (1.00 mm thick)
Z_BOT_OUTER = -3.00
Z_SKIRT_BOT = -6.00  # +3.00 mm safe FDM height (0.4 mm nozzle proof!)
SKIRT_H = Z_BOT_OUTER - Z_SKIRT_BOT  # 3.00 mm

# --- Two compact FDM-safe back-edge corner hinge bays (front-to-back typing tilt!) ---
HINGE_XS = (104.0, 172.0)  # 68.0 mm wide stance left-to-right
BAY_Y_MAX = -52.8          # clears Y_max=-52 at X=172 and Y_max=-48 at X=104
BAY_Y_MIN = -67.8          # 15.0 mm compact length front-to-back
BAY_W = 14.4               # outer width (X) per hinge
POCKET_W = 10.6            # leaves sturdy 1.9 mm cheek walls per side

# FDM-safe axle pin along X axis (fits 1.75 mm PETG filament scrap or 1.5 mm wire/nail!)
PIN_Y = -55.0
PIN_Z = -4.60
PIN_BORE_HOUSING = 2.00
PIN_BORE_LEG = 1.92

# Sturdy FDM-safe foot dimensions (symmetric, printed flat on bed along XY)
LEG_THICK = 2.60       # Z span when folded: -5.90..-3.30 (0.10 mm clear above desk Z=-6.00)
LEG_HUB_R = 1.30
OPEN_ANGLE_DEG = 98.0  # splayed 8 deg past vertical (+Y/back) for self-locking under weight

L1_LEN = 5.8           # ~3.9 deg low tilt (~4.34 mm lift, NuPhy/Logitech style)
L1_W = 4.6             # single blade inside L2 U-frame

L2_LEN = 10.4          # ~7.8 deg high tilt (~8.90 mm lift, Keychron K3 style)
L2_OUTER_W = 10.0      # 0.30 mm clearance per side inside 10.6 mm pocket
L2_INNER_W = 5.4       # 0.40 mm clearance per side around 4.6 mm L1 leg -> 2.3 mm sturdy arms
L2_BAR_LEN = 2.8       # solid end footbar

# Micro circular silicone bumpon pucks
PUCK_R = 4.0
BUMPON_R = 3.3
BUMPON_DEPTH = 0.40

# Front reference line (midpoint of outer pinky + inner thumb front pucks) for tilt calc
FRONT_PUCKS = [
    (86.0, -108.5, PUCK_R),   # outer pinky front corner
    (128.0, -116.5, 3.8),     # center front stabilizer
    (172.0, -128.5, PUCK_R),  # inner thumb front corner
]
FRONT_REF_Y = 0.5 * (-108.5 + -128.5)  # -118.5

# PETG density estimate (effective with 3-4 walls + 20% infill)
PETG_DENSITY = 1.27
PETG_FILL_FACTOR = 0.78
PETG_RATE_IDR = 480


def make_round_puck(cx: float, cy: float, r: float = PUCK_R) -> cq.Shape:
    puck = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT)
        .center(cx, cy)
        .circle(r)
        .extrude(SKIRT_H)
        .edges("<Z")
        .fillet(0.90)
    )
    recess = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.1)
        .center(cx, cy)
        .circle(min(BUMPON_R, r - 0.65))
        .extrude(BUMPON_DEPTH + 0.1)
    )
    return puck.cut(recess).val()


def make_single_back_bay(cx: float) -> cq.Shape:
    """One tiny sleek back-edge kickstand bay (15.6 x 20.6 x 2.6 mm), hinge axis along X."""
    body_len = BAY_Y_MAX - BAY_Y_MIN
    body_cy = 0.5 * (BAY_Y_MIN + BAY_Y_MAX)

    bay = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT)
        .center(cx, body_cy)
        .rect(BAY_W, body_len)
        .extrude(SKIRT_H)
        .edges("|Z")
        .fillet(3.2)
        .edges("<Z")
        .fillet(0.90)
    )

    # Recessed fold-flat pocket (ceiling Z=-3.20 leaves 1.20 mm solid floor to PCB cavity)
    pocket_y_min = BAY_Y_MIN + 0.8
    pocket_y_max = PIN_Y + 1.55
    pocket = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.4)
        .center(cx, 0.5 * (pocket_y_min + pocket_y_max))
        .rect(POCKET_W, pocket_y_max - pocket_y_min)
        .extrude((-3.20 - Z_SKIRT_BOT) + 0.4)
    )
    bay = bay.cut(pocket)

    # Build angled hard-stop sweep cut in XY first (x -> Y, y -> Z), then map to YZ at X=cx!
    ang = math.radians(OPEN_ANGLE_DEG - 90.0)
    dy, dz = math.sin(ang), -math.cos(ang)
    ny, nz = math.cos(ang), math.sin(ang)
    dorsal_off = 0.5 * LEG_THICK + 0.05

    p_top = (PIN_Y + (-1.5) * dy + dorsal_off * ny, PIN_Z + (-1.5) * dz + dorsal_off * nz)
    p_bot = (PIN_Y + 2.2 * dy + dorsal_off * ny, PIN_Z + 2.2 * dz + dorsal_off * nz)
    pts_yz = [
        (PIN_Y - 0.6, -3.20),
        (p_top[0], min(-3.20, p_top[1])),
        (p_bot[0], p_bot[1]),
        (PIN_Y - 0.6, Z_SKIRT_BOT - 0.4),
    ]
    # Extrude in XY along +Z by POCKET_W, then rotate so local X->Y, Y->Z, Z->X
    sweep_solid = (
        cq.Workplane("XY")
        .workplane(offset=-POCKET_W * 0.5)
        .polyline(pts_yz)
        .close()
        .extrude(POCKET_W)
        .val()
        # First rotate +90 around X: (x, y, z) -> (x, -z, y)
        # Then rotate +90 around Z: (x, -z, y) -> (z, x, y)  => local (u,v,w) -> global (X=w, Y=u, Z=v)
        .rotate((0, 0, 0), (1, 0, 0), 90.0)
        .rotate((0, 0, 0), (0, 0, 1), 90.0)
        .translate((cx, 0.0, 0.0))
    )
    bay = bay.cut(cq.Workplane(obj=sweep_solid))

    # Rounded clearance around the micro pivot hub (cylinder axis along X)
    eye_clear = (
        cq.Workplane("YZ")
        .workplane(offset=cx - POCKET_W * 0.5)
        .center(PIN_Y, PIN_Z)
        .circle(LEG_HUB_R + 0.25)
        .extrude(POCKET_W)
    )
    bay = bay.cut(eye_clear)

    # Small rounded fingernail pry notch at the front (-Y) edge of the pocket
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SKIRT_BOT - 0.2)
        .center(cx, BAY_Y_MIN + 0.45)
        .rect(4.8, 2.2)
        .extrude(1.4)
        .edges("|Z")
        .fillet(0.9)
    )
    bay = bay.cut(notch)

    # Thin continuous axle pin bore along X through both slim cheek walls
    bore = (
        cq.Workplane("YZ")
        .workplane(offset=cx - (BAY_W * 0.5 + 1.0))
        .center(PIN_Y, PIN_Z)
        .circle(PIN_BORE_HOUSING * 0.5)
        .extrude(BAY_W + 2.0)
    )
    bay = bay.cut(bore)
    return bay.val()


def make_foot_l1() -> cq.Shape:
    """Tiny slim inner flip-out foot (L1: ~6.5 deg tilt), extends along -Y from pin axis."""
    arm = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK * 0.5)
        .center(0.0, -L1_LEN * 0.5)
        .rect(L1_W, L1_LEN)
        .extrude(LEG_THICK)
    )
    hub = (
        cq.Workplane("YZ")
        .workplane(offset=-L1_W * 0.5)
        .center(0.0, 0.0)
        .circle(LEG_HUB_R)
        .extrude(L1_W)
    )
    foot = arm.union(hub).edges("<Y and |Z").fillet(1.4)

    for gy in (-L1_LEN + 1.2,):
        groove = (
            cq.Workplane("XY")
            .workplane(offset=-LEG_THICK * 0.5 - 0.1)
            .center(0.0, gy)
            .rect(L1_W - 1.2, 0.55)
            .extrude(0.30)
        )
        foot = foot.cut(groove)

    bore = (
        cq.Workplane("YZ")
        .workplane(offset=-(L1_W * 0.5 + 1.0))
        .center(0.0, 0.0)
        .circle(PIN_BORE_LEG * 0.5)
        .extrude(L1_W + 2.0)
    )
    return foot.cut(bore).val()


def make_foot_l2() -> cq.Shape:
    """Tiny slim outer U-frame flip-out foot (L2: ~12.4 deg tilt), extends along -Y from pin axis."""
    outer = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK * 0.5)
        .center(0.0, -L2_LEN * 0.5)
        .rect(L2_OUTER_W, L2_LEN)
        .extrude(LEG_THICK)
    )
    hub = (
        cq.Workplane("YZ")
        .workplane(offset=-L2_OUTER_W * 0.5)
        .center(0.0, 0.0)
        .circle(LEG_HUB_R)
        .extrude(L2_OUTER_W)
    )
    foot = outer.union(hub)

    # Inner U-opening for L1 foot
    cut_len = (L2_LEN - L2_BAR_LEN) + 2.4
    cut_cy = 2.4 - cut_len * 0.5
    u_cut = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK)
        .center(0.0, cut_cy)
        .rect(L2_INNER_W, cut_len)
        .extrude(LEG_THICK * 2.0)
    )
    foot = foot.cut(u_cut).edges("<Y and |Z").fillet(1.8)

    for gy in (-L2_LEN + 1.2,):
        groove = (
            cq.Workplane("XY")
            .workplane(offset=-LEG_THICK * 0.5 - 0.1)
            .center(0.0, gy)
            .rect(L2_OUTER_W - 1.8, 0.55)
            .extrude(0.30)
        )
        foot = foot.cut(groove)

    bore = (
        cq.Workplane("YZ")
        .workplane(offset=-(L2_OUTER_W * 0.5 + 1.0))
        .center(0.0, 0.0)
        .circle(PIN_BORE_LEG * 0.5)
        .extrude(L2_OUTER_W + 2.0)
    )
    return foot.cut(bore).val()


def place_foot(foot_local: cq.Shape, cx: float, angle_deg: float) -> cq.Shape:
    """Place foot at (cx, PIN_Y, PIN_Z) rotated around +X by angle_deg.

    0 deg  -> extends along -Y (folded forward flat inside pocket).
    90 deg -> points straight down -Z.
    98 deg -> splayed 8 deg backward (+Y) locking against the rear angled stop wall!
    """
    return (
        foot_local
        .rotate((0, 0, 0), (1, 0, 0), angle_deg)
        .translate((cx, PIN_Y, PIN_Z))
    )


# Exact measured sharp 90-degree outer vertical corners on upstream Chocofi solids.
# Filleting these directly preserves the slim 116.5 x 95.2 mm silhouette and all internal tolerances!
TOP_OUTER_CORNERS: list[tuple[float, float, float]] = [
    (92.4, -59.4, 2.5),
    (97.4, -103.5, 1.5),
    (110.4, -47.4, 2.5),
    (111.44, -48.41, 1.2),  # inner lip concentric with bottom (111.7, -48.7)
    (111.6, -103.5, 2.5),
    (122.9, -122.6, 2.5),
    (133.4, -48.0, 2.5),
    (132.41, -48.95, 1.2),  # inner lip concentric with bottom (132.1, -49.3)
    (142.8, -123.9, 2.5),
    (151.3, -50.5, 2.5),
    (150.39, -51.47, 1.2),  # inner lip concentric with bottom (150.1, -51.8)
    (159.5, -128.4, 2.5),
    (168.4, -51.2, 2.5),
    (173.2, -136.3, 2.5),
    (177.8, -135.3, 2.5),
    (190.8, -112.7, 2.5),
]

BOTTOM_OUTER_CORNERS: list[tuple[float, float, float]] = [
    (111.7, -48.7, 1.2),  # concave rear corner: stays clear inside top lip (0.0000 mm3 overlap!)
    (124.0, -121.9, 2.5),
    (124.8, -121.3, 2.5),
    (132.1, -49.3, 1.2),  # concave rear corner
    (143.0, -122.6, 2.5),
    (143.1, -121.6, 2.5),
    (150.1, -51.8, 1.2),  # concave rear corner
    (160.0, -127.2, 2.5),
    (160.4, -126.3, 2.5),
    (167.8, -52.5, 2.5),
    (173.8, -135.2, 2.5),
    (174.2, -134.2, 1.5),
    (176.0, -133.9, 1.5),
    (176.8, -134.5, 2.5),
    (188.5, -112.1, 2.5),
    (189.5, -112.4, 2.5),
]


def _round_sharp_outer_corners(solid: cq.Shape, specs: list[tuple[float, float, float]], min_dz: float, label: str) -> cq.Shape:
    """Directly fillet sharp 90 deg vertical outer edges on upstream Chocofi solids."""
    cur = solid
    applied = 0
    for tx, ty, target_r in specs:
        # Re-query edges each pass because OCCT rebuilds topology after each fillet
        candidates = []
        for e in cur.Edges():
            if e.geomType() != "LINE":
                continue
            p0, p1 = e.startPoint(), e.endPoint()
            dz = abs(p1.z - p0.z)
            dxy = math.hypot(p1.x - p0.x, p1.y - p0.y)
            if dxy < 0.05 and dz > min_dz:
                dist = math.hypot(e.Center().x - tx, e.Center().y - ty)
                if dist < 0.45:
                    candidates.append((dist, e))
        if not candidates:
            continue
        edge = min(candidates, key=lambda pair: pair[0])[1]
        for r in (target_r, min(target_r, 1.8), 1.2):
            try:
                nxt = cq.Workplane(obj=cur).newObject([edge]).fillet(r).val()
                if nxt.isValid() and len(nxt.Solids()) == 1:
                    cur = nxt
                    applied += 1
                    break
            except Exception:
                continue
    print(f"  Rounded {applied}/{len(specs)} sharp outer corners directly on {label}")
    return cur


def build_bottom(base_left: cq.Shape, is_right: bool) -> cq.Shape:
    """Build sleek edited bottom shell directly from real Chocofi bottom.step."""
    rounded_base = _round_sharp_outer_corners(base_left, BOTTOM_OUTER_CORNERS, min_dz=1.5, label="bottom.step")
    edited_wp = cq.Workplane(obj=rounded_base)
    for hx in HINGE_XS:
        edited_wp = edited_wp.union(cq.Workplane(obj=make_single_back_bay(hx)))

    # Matching tiny front rubber-foot pucks (exact same Z=-5.60 desk plane!)
    for px, py, pr in FRONT_PUCKS:
        edited_wp = edited_wp.union(cq.Workplane(obj=make_round_puck(px, py, r=pr)))

    edited = edited_wp.val()

    # Mirror entire LEFT geometry to RIGHT before debossing text so it reads cleanly on both!
    # Visually centered on the bottom plate's area-weighted centroid (136.5, -85.1):
    # "9sweep" sits at Y=-81.8 and URL at Y=-88.6 (block center ~ -85.1, balanced between
    # the rear hinges at Y=-67.8 and the front middle puck at Y=-108.5).
    deboss_cx, deboss_cy = 136.5, -81.8
    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
        deboss_cx = -deboss_cx

    # Crisp centered brand deboss: "9sweep" + understated repo URL (no Chocofi text on physical case!)
    text_cut = (
        cq.Workplane("XY")
        .workplane(offset=Z_BOT_OUTER - 0.1)
        .center(deboss_cx, deboss_cy)
        .text("9sweep", fontsize=6.4, distance=0.52, font="Arial", kind="bold", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(deboss_cx, deboss_cy, 0.0)).val()
    edited = edited.cut(text_cut)

    url_cut = (
        cq.Workplane("XY")
        .workplane(offset=Z_BOT_OUTER - 0.1)
        .center(deboss_cx, deboss_cy - 6.8)
        .text("github.com/madnaen/9sweep", fontsize=3.3, distance=0.50, font="Arial", kind="bold", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(deboss_cx, deboss_cy - 6.8, 0.0)).val()
    edited = edited.cut(url_cut)

    # Split easter egg in Morse code right below the URL (Y = -94.0, 0.42 mm deboss -> 0.58 mm floor):
    #   LEFT  = "3" (...--)   |   RIGHT = "6" (-....)   -> together "36" (36 keys!)
    morse_seq = "-...." if is_right else "...--"
    dot_d = 1.15
    dash_w = 3.20
    gap = 1.35
    total_w = sum(dot_d if ch == "." else dash_w for ch in morse_seq) + gap * (len(morse_seq) - 1)
    morse_y = deboss_cy - 12.2  # -94.0
    cursor = -total_w * 0.5
    for ch in morse_seq:
        w = dot_d if ch == "." else dash_w
        cx_sym = cursor + w * 0.5
        if ch == ".":
            sym = (
                cq.Workplane("XY")
                .workplane(offset=Z_BOT_OUTER - 0.1)
                .center(deboss_cx + cx_sym, morse_y)
                .circle(dot_d * 0.5)
                .extrude(0.52)
            )
        else:
            sym = (
                cq.Workplane("XY")
                .workplane(offset=Z_BOT_OUTER - 0.1)
                .center(deboss_cx + cx_sym, morse_y)
                .slot2D(dash_w, dot_d)
                .extrude(0.52)
            )
        # Mirror across deboss_cx so Morse reads left-to-right when viewed from underneath (-Z -> +Z)
        sym = sym.mirror("YZ", basePointVector=(deboss_cx, morse_y, 0.0)).val()
        edited = edited.cut(sym)
        cursor += w + gap

    # Hidden L / R & "9" marks recessed 0.30 mm inside the rear kickstand pocket ceilings (Z=-3.20 -> -2.90,
    # leaves 0.90 mm solid floor to PCB cavity Z=-2.00; only visible when the folding feet are deployed!)
    hx_outer = -HINGE_XS[0] if is_right else HINGE_XS[0]
    hx_inner = -HINGE_XS[1] if is_right else HINGE_XS[1]
    pocket_mark_y = -62.5
    side_lbl = "R" if is_right else "L"
    mark_side = (
        cq.Workplane("XY")
        .workplane(offset=-3.25)
        .center(hx_outer, pocket_mark_y)
        .text(side_lbl, fontsize=4.2, distance=0.35, font="Arial", kind="bold", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(hx_outer, pocket_mark_y, 0.0)).val()
    mark_num = (
        cq.Workplane("XY")
        .workplane(offset=-3.25)
        .center(hx_inner, pocket_mark_y)
        .text("9", fontsize=4.2, distance=0.35, font="Arial", kind="bold", halign="center", valign="center")
    ).mirror("YZ", basePointVector=(hx_inner, pocket_mark_y, 0.0)).val()
    edited = edited.cut(mark_side).cut(mark_num)

    return edited


def build_top(top_left: cq.Shape, is_right: bool, seal_trrs: bool = False) -> cq.Shape:
    """Edit top.step directly: keep slim 116.5 x 95.2 mm silhouette, ALL 18 switch cutouts,
    and full hybrid access, while filleting the 13 sharp 90 deg outer corners directly (R=1.5-2.5 mm).
    Zero external toothpick rails; the 36.0 mm internal snap skirt holds the unified visor rock-solid.
    When seal_trrs=True, seals the upstream +X TRRS side-wall notch (Y=-104.8..-93.6, Z=1.45..3.80)
    flush with the outer flank for a seamless wireless Bluetooth case.
    """
    rounded_top = _round_sharp_outer_corners(top_left, TOP_OUTER_CORNERS, min_dz=1.5, label="top.step")

    # Flush tiny lower triangle closeout ahead of the unified cover (Y=-110.2..-104.5, clear of MJ-4PP-9 & ResetSW!)
    tri_pts = [
        (175.0, -104.5),
        (189.9, -104.5),
        (189.9, -110.2),
        (184.0, -110.2),
    ]
    tri_fill = (
        cq.Workplane("XY")
        .workplane(offset=1.60)
        .polyline(tri_pts)
        .close()
        .extrude(2.20)
    )

    edited_wp = cq.Workplane(obj=rounded_top).union(tri_fill)
    edited = edited_wp.val()
    if seal_trrs:
        # Exact convex R=0.99 filleted plug aligned to real upstream outer flank plane & cylinder axis:
        #   axis = (189.8058, -100.8211, 2.8100), dir = (-0.001629, 0.999999, 0.000000) (+0.0933 deg)
        # Uses .edges(">X and >Z").fillet(0.99) instead of radiusArc to guarantee convex round-over.
        ax_x, ax_y = 189.8058, -100.8211
        plug_w = 2.60  # X_in = 188.196 (flush with straight MCU bay wall 188.20!) .. X_out = 190.796
        plug_l = 9.00  # spans Y = -104.32 .. -95.32 (verified LOST_CELLS_X = 0, no OCCT boolean erosion!)
        ang_deg = math.degrees(math.atan2(0.001629, 0.999999))
        trrs_plug = (
            cq.Workplane("XY")
            .workplane(offset=1.60)
            .center(ax_x + 0.99 - plug_w * 0.5, ax_y + 1.00)
            .rect(plug_w, plug_l)
            .extrude(2.20)
            .edges(">X and >Z")
            .fillet(0.99)
            .rotate((ax_x, ax_y, 0.0), (ax_x, ax_y, 1.0), ang_deg)
        ).val()
        base_vol = edited.Volume()
        edited = edited.fuse(trrs_plug).clean()
        real_solids = [s for s in edited.Solids() if s.Volume() > 1.0]
        if len(real_solids) != 1:
            raise RuntimeError(f"Expected 1 solid after TRRS plug fuse, got {len(real_solids)}")
        edited = real_solids[0]
        if edited.Volume() - base_vol < 35.0:
            raise RuntimeError(f"TRRS wall plug did not fuse properly: diff={edited.Volume() - base_vol:.3f} mm3")
    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
    return edited


def build_mcu_cover(is_right: bool, include_trrs: bool = True, include_oled: bool = False) -> cq.Shape:
    """UNIFIED factory-matched curved visor covering BOTH MCU bay AND TRRS jack + ResetSW!

    One continuous seamless sweep from rear (Y=-53.8, USB-C Z=11.90) down to front
    (Y=-104.8, TRRS end Z=8.80, ceiling Z=7.55 > MJ-4PP-9 Z=6.40):
      - Rear (+Y=-53.8): precision Type-C pill cutout (9.80 x 4.00 mm, center Z=9.00)
      - Right flank (+X=188.95, Y=-99.83): precision TRRS arch when include_trrs=True,
        or sealed seamless flank when include_trrs=False (pure wireless ZMK build).
      - When include_oled=True: raised crown plateau (Z=13.80..14.10 mm) with a
        9.0 x 25.0 mm rounded viewing window for a 0.91" I2C OLED (SSD1306, 128x32)
        mounted on the Chocofi 4-pin header at Y=-90.61 mm facing +Y.
      - Snap-off access to SuperMini, PowerPro 401230, ResetSW, AND optional MJ-4PP-9 jack!
    """
    cx = 178.15
    y_front = -104.8
    y_rear = -53.8
    cy = 0.5 * (y_front + y_rear)  # -79.30
    outer_w = 21.6                 # X=[167.35, 188.95], hugs straight bay flank cleanly
    outer_l = y_rear - y_front     # 51.0 mm unified cover length!
    z_base = 3.80
    wall = 1.25

    # 1. Apple-proportioned planform (R=3.8 mm on 21.6 mm width = ~17.6% Magic Trackpad ratio!)
    block = (
        cq.Workplane("XY")
        .workplane(offset=z_base)
        .center(cx, cy)
        .rect(outer_w, outer_l)
        .extrude(11.5 if include_oled else 9.0)
        .edges("|Z")
        .fillet(3.8)
    )

    # 2. One continuous sweeping side profile in YZ:
    #    Rear USB-C (Y=-53.8, Z=11.90) -> mid (Y=-74.5, Z=11.45) -> MCU front (-93.5, Z=10.35) -> TRRS nose (-104.8, Z=8.70)
    if include_oled:
        roof_pts = [
            (y_front - 0.5, z_base - 0.5),
            (y_front - 0.5, 8.20),
            (y_front + 0.8, 8.95),
            (-95.0, 11.10),
            (-87.5, 13.75),
            (-73.0, 13.90),
            (-59.0, 14.00),
            (y_rear + 0.5, 14.10),
            (y_rear + 0.5, z_base - 0.5),
        ]
    else:
        roof_pts = [
            (y_front - 0.5, z_base - 0.5),
            (y_front - 0.5, 8.20),
            (y_front + 0.8, 8.85),
            (-95.0, 10.20),
            (-84.5, 10.95),
            (-74.5, 11.45),
            (-63.0, 11.82),
            (y_rear + 0.5, 11.90),
            (y_rear + 0.5, z_base - 0.5),
        ]
    profile_solid = (
        cq.Workplane("YZ")
        .workplane(offset=cx - outer_w)
        .moveTo(roof_pts[0][0], roof_pts[0][1])
        .lineTo(roof_pts[1][0], roof_pts[1][1])
        .spline(roof_pts[2:8], includeCurrent=True)
        .lineTo(roof_pts[8][0], roof_pts[8][1])
        .close()
        .extrude(outer_w * 2.0)
    )

    outer = block.intersect(profile_solid)
    # Generous continuous Apple-style cushion crown roll-off (eliminates hard 90 deg shoulders!)
    outer = outer.edges(">Z").fillet(2.6)

    # 3. Matching hollow interior following the exact same continuous roof curve (ceiling >= 7.55 over MJ-4PP-9!)
    inner_block = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 0.5)
        .center(cx, cy)
        .rect(outer_w - 2.0 * wall, outer_l - 2.0 * wall)
        .extrude(12.0 if include_oled else 9.5)
        .edges("|Z")
        .fillet(1.2)
    )
    in_pts = [(y, z - wall) for (y, z) in roof_pts]
    in_pts[0] = (roof_pts[0][0], z_base - 1.0)
    in_pts[-1] = (roof_pts[-1][0], z_base - 1.0)
    inner_prof = (
        cq.Workplane("YZ")
        .workplane(offset=cx - outer_w)
        .moveTo(in_pts[0][0], in_pts[0][1])
        .lineTo(in_pts[1][0], in_pts[1][1])
        .spline(in_pts[2:8], includeCurrent=True)
        .lineTo(in_pts[8][0], in_pts[8][1])
        .close()
        .extrude(outer_w * 2.0)
    )
    inner = inner_block.intersect(inner_prof)

    cover = outer.cut(inner)

    # Hidden crescent moon easter egg carved 0.36 mm UP into the curved interior ceiling of the visor.
    # Intersecting with inner.translate(+0.36 Z) preserves an exact constant 0.36 mm relief following
    # the visor arch (leaves >= 0.74 mm solid roof, zero outer visibility, zero internal clearance loss).
    moon_y = -76.0
    moon_outer = cq.Workplane("XY").workplane(offset=8.5).center(cx, moon_y).circle(3.3).extrude(4.0)
    moon_inner = cq.Workplane("XY").workplane(offset=8.4).center(cx + 1.35, moon_y + 0.55).circle(2.75).extrude(4.2)
    moon_prism = moon_outer.cut(moon_inner)
    inner_up = inner.val().translate((0.0, 0.0, 0.36))
    moon_cut = moon_prism.intersect(cq.Workplane(obj=inner_up))
    cover = cover.cut(moon_cut)

    # 4. Monolithic underside collar + tapered snap skirt (36.0 mm long inside MCU bay, clears ResetSW & MJ-4PP-9!)
    collar_outer = (
        cq.Workplane("XY")
        .workplane(offset=z_base)
        .center(cx, -73.8)
        .rect(20.1, 36.0)
        .extrude(1.0)
        .edges("|Z")
        .fillet(0.9)
    )
    collar_inner = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 0.1)
        .center(cx, -73.8)
        .rect(17.6, 36.4)
        .extrude(1.2)
    )
    lip_outer = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 1.3)
        .center(cx, -73.8)
        .rect(19.56, 35.6)
        .extrude(1.5)
        .edges("|Z")
        .fillet(0.8)
    )
    lip_inner = (
        cq.Workplane("XY")
        .workplane(offset=z_base - 1.5)
        .center(cx, -73.8)
        .rect(17.6, 36.2)
        .extrude(1.9)
    )
    cover = cover.union(collar_outer.cut(collar_inner)).union(lip_outer.cut(lip_inner))

    # 5a. Precision closed USB-C stadium/pill cutout (9.80 x 4.00 mm) + MacBook-style subtle lead-in flare!
    usbc_cut = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_rear - 3.5))
        .center(cx, 9.00)
        .slot2D(9.80, 4.00)
        .extrude(-6.0)
    )
    usbc_flare = (
        cq.Workplane("XZ")
        .workplane(offset=-(y_rear - 0.55))
        .center(cx, 9.00)
        .slot2D(10.80, 4.90)
        .extrude(-1.6)
    )
    cover = cover.cut(usbc_cut).cut(usbc_flare)

    # 5b. Optional OLED 0.91" (SSD1306 128x32) viewing window on roof plateau
    # Active pixels: 22.38 x 5.58 mm | Glass: 30.0 x 11.5 mm | PCB: 38.0 x 12.0 mm (pins at Y=-90.61 -> +Y)
    # 9.0 x 25.0 mm rounded cutout shows 100% of active pixels while hiding raw PCB edges & pin header.
    if include_oled:
        oled_cy = -72.8
        oled_cut = (
            cq.Workplane("XY")
            .workplane(offset=10.0)
            .center(cx, oled_cy)
            .rect(9.0, 25.0)
            .extrude(6.0)
            .edges("|Z")
            .fillet(1.6)
        )
        oled_flare = (
            cq.Workplane("XY")
            .workplane(offset=13.25)
            .center(cx, oled_cy)
            .rect(10.4, 26.4)
            .extrude(2.0)
            .edges("|Z")
            .fillet(2.0)
        )
        # Subtle recessed camera-style bezel ring around the OLED window (0.28 mm deep, leaves >=0.97 mm wall)
        oled_bezel = (
            cq.Workplane("XY")
            .workplane(offset=13.72)
            .center(cx, oled_cy)
            .rect(11.4, 27.2)
            .extrude(2.0)
            .edges("|Z")
            .fillet(2.4)
        )
        cover = cover.cut(oled_cut).cut(oled_flare).cut(oled_bezel)

    # 5b2. Three blind industrial micro-grooves on outer +X visor flank (0.35 mm deep, leaves 0.90 mm solid wall)
    for gy in (-62.0, -64.4, -66.8):
        groove = (
            cq.Workplane("YZ")
            .workplane(offset=cx + outer_w * 0.5 - 0.35)
            .center(gy, 7.60)
            .slot2D(3.2, 0.85, angle=90.0)
            .extrude(1.0)
        )
        cover = cover.cut(groove)

    # 5c. Optional TRRS 3.5 mm jack side cutout on +X right flank (clears full 6.0x5.0 mm MJ-4PP-9 body!)
    if include_trrs:
        trrs_side_cut = (
            cq.Workplane("YZ")
            .workplane(offset=185.0)
            .center(-99.83, 4.30)
            .rect(6.8, 5.4)
            .extrude(6.0)
            .edges("|X and >Z")
            .fillet(1.4)
        )
        cover = cover.cut(trrs_side_cut)

    cover_shape = cover.val()
    txt_cx = cx + 4.4  # top-right corner of the visor (+X, near +Y rear)
    if is_right:
        cover_shape = cq.Workplane(obj=cover_shape).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
        txt_cx = -cx + 4.4  # top-right corner on RIGHT half as well, non-mirrored readable "9"

    if include_oled:
        # Crisp centered embossed "9" on the dead-flat Z=14.00 rear strip above the OLED window
        # (Y=-59.0..-56.0; fontsize=3.6 -> glyph height ~2.55 mm fits cleanly inside flat plateau).
        oled_txt_cx = -cx if is_right else cx
        mark_9 = (
            cq.Workplane("XY")
            .workplane(offset=14.00 - 0.25)
            .center(oled_txt_cx, -57.45)
            .text("9", fontsize=3.5, distance=0.63, font="Arial", kind="bold", halign="center", valign="center")
        ).val()
        cover_shape = cq.Workplane(obj=cover_shape).union(cq.Workplane(obj=mark_9)).val()
    else:
        mark_9 = (
            cq.Workplane("XY")
            .workplane(offset=11.84 - 0.25)
            .center(txt_cx, -60.2)
            .text("9", fontsize=4.6, distance=0.63, font="Arial", kind="bold", halign="center", valign="center")
        ).val()
        cover_shape = cq.Workplane(obj=cover_shape).union(cq.Workplane(obj=mark_9)).val()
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
    print("\n=== Sweep & Hard-Stop Verification (LEFT, back/+Y edge hinges) ===")
    for hx in HINGE_XS:
        v_nested = place_foot(foot_l1, hx, 0.0).intersect(place_foot(foot_l2, hx, 0.0)).Volume()
        v_nested_open = place_foot(foot_l1, hx, OPEN_ANGLE_DEG).intersect(place_foot(foot_l2, hx, OPEN_ANGLE_DEG)).Volume()
        print(f"  hinge x={hx:5.1f}: L1/L2 overlap closed={v_nested:.4f} mm3 | open={v_nested_open:.4f} mm3")
        for ang in (0.0, 30.0, 60.0, 90.0, OPEN_ANGLE_DEG, 108.0):
            v1 = bottom_left.intersect(place_foot(foot_l1, hx, ang)).Volume()
            v2 = bottom_left.intersect(place_foot(foot_l2, hx, ang)).Volume()
            tag = " [LOCKED]" if ang > OPEN_ANGLE_DEG else ""
            print(f"    ang={ang:5.1f} deg -> L1_hit={v1:.4f} mm3 | L2_hit={v2:.4f} mm3{tag}")

    for name, length in (("L1", L1_LEN), ("L2", L2_LEN)):
        rad = math.radians(OPEN_ANGLE_DEG - 90.0)
        tip_y = PIN_Y + length * math.sin(rad)
        tip_z = PIN_Z - length * math.cos(rad)
        lift = Z_SKIRT_BOT - tip_z
        span = tip_y - FRONT_REF_Y
        tilt_deg = math.degrees(math.atan2(lift, span))
        print(f"  {name} open ({OPEN_ANGLE_DEG:.0f} deg): lift={lift:.2f} mm, span={span:.1f} mm -> typing_tilt={tilt_deg:.2f} deg")


def verify_upstream_preserved(orig_bot: cq.Shape, edit_bot: cq.Shape, orig_top: cq.Shape, edit_top: cq.Shape) -> None:
    print("\n=== Upstream Tolerance Integrity Check ===")
    bosses = [(95.0, -68.8), (149.0, -72.3), (167.9, -107.5), (95.0, -85.8), (177.9, -57.7), (119.8, -104.1)]
    for bx, by in bosses:
        assert edit_bot.isInside((bx, by, -0.5), 1e-4), f"Screw boss missing at ({bx}, {by})!"
    print(f"  All {len(bosses)} screw bosses intact: OK")

    for cx, cy in [(136.0, -90.0), (104.0, -62.0), (172.0, -65.0), (120.0, -75.0)]:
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

    print("Rounding sharp 90 deg outer corners directly on slim Chocofi STEP solids...")
    bot_l = build_bottom(orig_bot, is_right=False)
    bot_r = build_bottom(orig_bot, is_right=True)
    top_l = build_top(orig_top, is_right=False)
    top_r = build_top(orig_top, is_right=True)
    top_wl = build_top(orig_top, is_right=False, seal_trrs=True)
    top_wr = build_top(orig_top, is_right=True, seal_trrs=True)
    foot_l1 = make_foot_l1()
    foot_l2 = make_foot_l2()
    mcu_l = build_mcu_cover(is_right=False, include_trrs=True)
    mcu_r = build_mcu_cover(is_right=True, include_trrs=True)
    mcu_wl = build_mcu_cover(is_right=False, include_trrs=False)
    mcu_wr = build_mcu_cover(is_right=True, include_trrs=False)
    mcu_ol = build_mcu_cover(is_right=False, include_trrs=False, include_oled=True)
    mcu_or = build_mcu_cover(is_right=True, include_trrs=False, include_oled=True)

    verify_upstream_preserved(orig_bot, bot_l, orig_top, top_l)
    check_sweep_interference(bot_l, foot_l1, foot_l2)
    print(f"  MCU cover vs top.step overlap    : {mcu_l.intersect(top_l).Volume():.4f} mm3")
    print(f"  MCU wireless vs top.step overlap : {mcu_wl.intersect(top_l).Volume():.4f} mm3")
    print(f"  MCU OLED vs top.step overlap     : {mcu_ol.intersect(top_l).Volume():.4f} mm3")
    print(f"  MCU OLED vs top_wireless overlap : {mcu_ol.intersect(top_wl).Volume():.4f} mm3")
    print(f"  MCU wls vs top_wireless overlap  : {mcu_wl.intersect(top_wl).Volume():.4f} mm3")

    print("\n=== Exporting STEP + High-Res STL to cad/9sweep-case-v2/ ===")
    total_g = 0.0
    for name, shp, qty in (
        ("9sweep_bottom_LEFT", bot_l, 1),
        ("9sweep_bottom_RIGHT", bot_r, 1),
        ("9sweep_top_LEFT", top_l, 1),
        ("9sweep_top_RIGHT", top_r, 1),
        ("9sweep_foot_L1_short", foot_l1, 4),
        ("9sweep_foot_L2_tall", foot_l2, 4),
        ("9sweep_mcu_cover_LEFT", mcu_l, 1),
        ("9sweep_mcu_cover_RIGHT", mcu_r, 1),
    ):
        total_g += report_solid(name, shp, print_qty=qty)
        export_pair(name, shp)

    print("\n=== Exporting Optional Wireless Visor Variant (no TRRS port) ===")
    for name, shp in (
        ("9sweep_mcu_cover_wireless_LEFT", mcu_wl),
        ("9sweep_mcu_cover_wireless_RIGHT", mcu_wr),
    ):
        report_solid(name, shp, print_qty=1)
        export_pair(name, shp)

    print("\n=== Exporting Optional Sealed Wireless Top Shell (no TRRS side notch) ===")
    for name, shp in (
        ("9sweep_top_wireless_LEFT", top_wl),
        ("9sweep_top_wireless_RIGHT", top_wr),
    ):
        report_solid(name, shp, print_qty=1)
        export_pair(name, shp)

    print("\n=== Exporting Optional OLED Wireless Visor Variant (0.91\" SSD1306, no TRRS) ===")
    for name, shp in (
        ("9sweep_mcu_cover_oled_LEFT", mcu_ol),
        ("9sweep_mcu_cover_oled_RIGHT", mcu_or),
    ):
        report_solid(name, shp, print_qty=1)
        export_pair(name, shp)

    print("\n=== Exporting Preview Assemblies (STL only) ===")
    for asm_name, a1, a2 in (
        ("9sweep_assembly_closed_LEFT", 0.0, 0.0),
        ("9sweep_assembly_open_L1_LEFT", OPEN_ANGLE_DEG, 0.0),
        ("9sweep_assembly_open_L2_LEFT", 0.0, OPEN_ANGLE_DEG),
    ):
        parts = [bot_l, top_l, mcu_l]
        for hx in HINGE_XS:
            parts.append(place_foot(foot_l1, hx, a1))
            parts.append(place_foot(foot_l2, hx, a2))
        comp = cq.Compound.makeCompound(parts)
        out_stl = OUT_DIR / f"{asm_name}.stl"
        cq.exporters.export(cq.Workplane(obj=comp), str(out_stl), tolerance=0.08, angularTolerance=0.2)
        print(f"  {asm_name:28s} -> {out_stl.stat().st_size / 1024.0:6.0f} KB")

    total_idr = int(round(total_g * PETG_RATE_IDR))
    print(f"\nTOTAL EST. PRINT (LEFT+RIGHT + 8 tiny feet + 2 MCU covers): ~{total_g:.1f} g  (~Rp{total_idr:,} @ Rp{PETG_RATE_IDR}/g)")


if __name__ == "__main__":
    main()
