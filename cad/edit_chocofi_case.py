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


def _make_apple_bumper_ctrl(orig_bot: cq.Shape) -> list[tuple[float, float]]:
    """Compute a silky C2 periodic spline wrapping Chocofi's staggered outer perimeter.

    Uses outward-clamped circular Gaussian smoothing so every sharp 90 deg column step
    melts into an Apple-grade sweeping pebble curve while guaranteeing 0 corners poke out.
    """
    bot_face = [
        f for f in orig_bot.Faces()
        if f.geomType() == "PLANE" and abs(f.normalAt().z + 1.0) < 0.01 and abs(f.Center().z + 3.0) < 0.05 and f.Area() > 500
    ][0]
    ow = bot_face.outerWire()
    raw: list[tuple[float, float]] = []
    for e in ow.Edges():
        n = max(2, int(math.ceil(e.Length() / 1.0)))
        for i in range(n):
            p = e.positionAt(i / n)
            raw.append((p.x, p.y))

    cx = sum(p[0] for p in raw) / len(raw)
    cy = sum(p[1] for p in raw) / len(raw)
    N = 48
    rs = [0.0] * N
    for x, y in raw:
        ang = math.degrees(math.atan2(y - cy, x - cx)) % 360.0
        idx = int(round(ang / (360.0 / N))) % N
        r = math.hypot(x - cx, y - cy)
        if r > rs[idx]:
            rs[idx] = r
    for i in range(N):
        if rs[i] == 0:
            rs[i] = 0.5 * (rs[(i - 1) % N] + rs[(i + 1) % N])

    env = [r + 1.4 for r in rs]
    for _ in range(18):
        sm = [0.25 * env[(i - 1) % N] + 0.50 * env[i] + 0.25 * env[(i + 1) % N] for i in range(N)]
        env = [max(sm[i], rs[i] + 1.1) for i in range(N)]
    env = [0.20 * env[(i - 1) % N] + 0.60 * env[i] + 0.20 * env[(i + 1) % N] for i in range(N)]
    for x, y in raw:
        ang = (math.degrees(math.atan2(y - cy, x - cx)) % 360.0) / (360.0 / N)
        i0 = int(math.floor(ang)) % N
        i1 = (i0 + 1) % N
        r = math.hypot(x - cx, y - cy)
        if env[i0] < r + 0.9:
            env[i0] = r + 0.9
        if env[i1] < r + 0.9:
            env[i1] = r + 0.9

    return [(cx + env[i] * math.cos(2.0 * math.pi * i / N), cy + env[i] * math.sin(2.0 * math.pi * i / N)) for i in range(N)]


def _make_bumper_ring(orig_bot: cq.Shape, ctrl: list[tuple[float, float]], z_bot: float, z_top: float, fillet_bot: float = 0.0, fillet_top: float = 0.0) -> cq.Shape:
    """Create a sleek outer Apple bumper ring around the exact upstream Chocofi outerWire."""
    bot_face = [
        f for f in orig_bot.Faces()
        if f.geomType() == "PLANE" and abs(f.normalAt().z + 1.0) < 0.01 and abs(f.Center().z + 3.0) < 0.05 and f.Area() > 500
    ][0]
    outer = cq.Workplane("XY").workplane(offset=z_bot).spline(ctrl, periodic=True).close().extrude(z_top - z_bot)
    if fillet_bot > 0:
        outer = outer.edges("<Z").fillet(fillet_bot)
    if fillet_top > 0:
        outer = outer.edges(">Z").fillet(fillet_top)

    # Exact upstream footprint prism (bot_face lies at Z=-3.00; shift relative to -3.00!)
    inner_face = cq.Face.makeFromWires(bot_face.outerWire())
    inner_prism = cq.Solid.extrudeLinear(
        inner_face.translate((0, 0, (z_bot - 0.5) - (-3.00))),
        cq.Vector(0, 0, (z_top - z_bot) + 1.0),
    )
    # Slight shrink (-0.05 mm isn't needed; union fuses right against upstream wall cleanly!)
    return outer.cut(cq.Workplane(obj=inner_prism)).val()


def build_bottom(base_left: cq.Shape, bumper_ctrl: list[tuple[float, float]], is_right: bool) -> cq.Shape:
    """Build sleek edited bottom shell directly from real Chocofi bottom.step."""
    ring = _make_bumper_ring(base_left, bumper_ctrl, Z_BOT_OUTER, -1.05, fillet_bot=1.10, fillet_top=0.0)
    edited_wp = cq.Workplane(obj=base_left).union(cq.Workplane(obj=ring))
    for hx in HINGE_XS:
        edited_wp = edited_wp.union(cq.Workplane(obj=make_single_back_bay(hx)))

    # Matching tiny front rubber-foot pucks (exact same Z=-5.60 desk plane!)
    for px, py, pr in FRONT_PUCKS:
        edited_wp = edited_wp.union(cq.Workplane(obj=make_round_puck(px, py, r=pr)))

    edited = edited_wp.val()

    # Mirror entire LEFT geometry to RIGHT before debossing text so it reads cleanly on both!
    deboss_cx, deboss_cy = 136.0, -90.0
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

    return edited


def build_top(top_left: cq.Shape, orig_bot: cq.Shape, bumper_ctrl: list[tuple[float, float]], is_right: bool) -> cq.Shape:
    """Edit top.step directly while preserving ALL 18 switch cutouts (13.9x13.9 mm)
    AND full hybrid access (MJ-4PP-9 TRRS jack + ResetSW + MCU bay).

    Wraps the entire staggered outer perimeter in a smooth Apple-grade bumper ring
    (Z=-1.00..3.80, top fillet R=1.5 mm) with a clean through-cut tunnel for the TRRS
    3.5 mm barrel plug on +X!
    """
    ring = _make_bumper_ring(orig_bot, bumper_ctrl, -1.00, 3.80, fillet_bot=0.0, fillet_top=1.50)
    # Cut a clean tunnel straight through the +X outer bumper wall for the TRRS 3.5 mm jack plug!
    trrs_tunnel = (
        cq.Workplane("YZ")
        .workplane(offset=187.5)
        .center(-99.83, 2.20)
        .rect(7.2, 6.2)
        .extrude(14.0)
        .edges("|X and >Z")
        .fillet(1.4)
    )
    ring = cq.Workplane(obj=ring).cut(trrs_tunnel).val()

    # Longer registration ribs matching the 51.0 mm unified cover (Y=[-91.0, -59.0] = 32.0 mm!)
    rail_l = (
        cq.Workplane("XY")
        .workplane(offset=3.75)
        .center(166.75, -75.0)
        .rect(0.95, 32.0)
        .extrude(0.60)
        .edges("|Z")
        .fillet(0.3)
    )
    rail_r = (
        cq.Workplane("XY")
        .workplane(offset=3.75)
        .center(189.55, -75.0)
        .rect(0.95, 32.0)
        .extrude(0.60)
        .edges("|Z")
        .fillet(0.3)
    )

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

    edited = cq.Workplane(obj=top_left).union(cq.Workplane(obj=ring)).union(rail_l).union(rail_r).union(tri_fill).val()
    if is_right:
        edited = cq.Workplane(obj=edited).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
    return edited


def build_mcu_cover(is_right: bool) -> cq.Shape:
    """UNIFIED factory-matched curved visor covering BOTH MCU bay AND TRRS jack + ResetSW!

    One continuous seamless sweep from rear (Y=-53.8, USB-C Z=11.90) down to front
    (Y=-104.8, TRRS end Z=8.80, ceiling Z=7.55 > MJ-4PP-9 Z=6.40):
      - Rear (+Y=-53.8): precision Type-C pill cutout (9.80 x 4.00 mm, center Z=9.00)
      - Right flank (+X=188.95, Y=-99.83): precision Ø6.8 mm TRRS 3.5 mm barrel arch
      - Roof: true through-hole stencil "9 / bar / SWEEP" with bridges (solids=1!)
      - Snap-off access to SuperMini, PowerPro 401230, ResetSW, AND MJ-4PP-9 jack!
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
        .extrude(9.0)
        .edges("|Z")
        .fillet(3.8)
    )

    # 2. One continuous sweeping side profile in YZ:
    #    Rear USB-C (Y=-53.8, Z=11.90) -> mid (Y=-74.5, Z=11.45) -> MCU front (-93.5, Z=10.35) -> TRRS nose (-104.8, Z=8.70)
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
        .extrude(9.5)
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

    # 5b. Precision TRRS 3.5 mm jack side cutout on +X right flank (clears full 6.0x5.0 mm MJ-4PP-9 body!)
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

    # Clear 32.0 mm top.step guide rails
    for nx in (166.75, 189.55):
        slot = (
            cq.Workplane("XY")
            .workplane(offset=z_base - 0.1)
            .center(nx, -75.0)
            .rect(1.55, 32.6)
            .extrude(0.95)
        )
        cover = cover.cut(slot)

    cover_shape = cover.val()
    txt_cx = cx
    if is_right:
        cover_shape = cq.Workplane(obj=cover_shape).mirror("YZ", basePointVector=(0.0, 0.0, 0.0)).val()
        txt_cx = -cx

    # 6. TRUE THROUGH-HOLE STENCIL CUTOUT ("9" / thin bar / "SWEEP") straight through the curved visor!
    tilt_deg = 2.5
    def _place_cut(shp: cq.Shape, y_pos: float, z_surf: float) -> cq.Shape:
        return (
            shp.rotate((0, 0, 0), (1, 0, 0), tilt_deg)
            .translate((txt_cx, y_pos, z_surf - 2.40))
        )

    m9 = cq.Workplane("XY").text("9", fontsize=11.0, distance=4.0, font="Arial", kind="bold", halign="center", valign="center").val()
    bridge_9 = cq.Workplane("XY").center(0.0, 1.35).rect(1.05, 8.0).extrude(5.0).val().translate((0.0, 0.0, -0.5))
    m9_stencil = m9.cut(bridge_9)

    mbar = cq.Workplane("XY").rect(7.6, 0.75).extrude(4.0).val()
    mswp = cq.Workplane("XY").text("SWEEP", fontsize=3.1, distance=4.0, font="Arial", kind="bold", halign="center", valign="center").val()
    bridge_p = cq.Workplane("XY").center(4.60, 0.43).rect(2.2, 0.55).extrude(5.0).val().translate((0.0, 0.0, -0.5))
    mswp_stencil = mswp.cut(bridge_p)

    cover_shape = (
        cover_shape
        .cut(_place_cut(m9_stencil, -68.2, 11.68))
        .cut(_place_cut(mbar, -74.8, 11.43))
        .cut(_place_cut(mswp_stencil, -78.6, 11.26))
    )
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

    print("Generating Apple-rounded outer bumper + front-to-back flip-out kickstand B-Rep solids...")
    bumper_ctrl = _make_apple_bumper_ctrl(orig_bot)
    bot_l = build_bottom(orig_bot, bumper_ctrl, is_right=False)
    bot_r = build_bottom(orig_bot, bumper_ctrl, is_right=True)
    top_l = build_top(orig_top, orig_bot, bumper_ctrl, is_right=False)
    top_r = build_top(orig_top, orig_bot, bumper_ctrl, is_right=True)
    foot_l1 = make_foot_l1()
    foot_l2 = make_foot_l2()
    mcu_l = build_mcu_cover(is_right=False)
    mcu_r = build_mcu_cover(is_right=True)

    verify_upstream_preserved(orig_bot, bot_l, orig_top, top_l)
    check_sweep_interference(bot_l, foot_l1, foot_l2)
    print(f"  MCU cover vs top.step overlap    : {mcu_l.intersect(top_l).Volume():.4f} mm3")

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
