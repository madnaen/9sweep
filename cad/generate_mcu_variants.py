"""Generate 4 distinct MCU+TRRS visor top design concepts for visual comparison in /cad.

Reuses the exact unified visor base (21.6 x 51.0 mm, R=3.8/2.6 mm, 36.0 mm internal
snap skirt, precision 9.80 x 4.00 mm Type-C pill with lead-in flare, and 6.8 x 5.4 mm
TRRS arch) so the user can compare all 4 side-by-side in WebGL before replacing
the production cover.

Run with:
  .venv-cad/bin/python cad/generate_mcu_variants.py
"""

from __future__ import annotations

from pathlib import Path
import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "cad" / "9sweep-case-v2" / "variants"

CX = 178.15
Y_FRONT = -104.8
Y_REAR = -53.8
CY = 0.5 * (Y_FRONT + Y_REAR)
OUTER_W = 21.6
OUTER_L = Y_REAR - Y_FRONT
Z_BASE = 3.80
WALL = 1.25


def roof_z_at(y: float) -> float:
    """Exact roof elevation along the curved visor profile (calibrated to spline points)."""
    pts = [
        (-104.0, 8.85),
        (-95.0, 10.20),
        (-84.5, 10.95),
        (-74.5, 11.45),
        (-63.0, 11.82),
        (-53.3, 11.90),
    ]
    if y <= pts[0][0]:
        return pts[0][1]
    if y >= pts[-1][0]:
        return pts[-1][1]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + t * (z1 - z0)
    return 11.45


def make_base_visor() -> cq.Shape:
    """Build identical blank unified MCU+TRRS visor shell (LEFT half)."""
    block = (
        cq.Workplane("XY")
        .workplane(offset=Z_BASE)
        .center(CX, CY)
        .rect(OUTER_W, OUTER_L)
        .extrude(9.0)
        .edges("|Z")
        .fillet(3.8)
    )
    roof_pts = [
        (Y_FRONT - 0.5, Z_BASE - 0.5),
        (Y_FRONT - 0.5, 8.20),
        (Y_FRONT + 0.8, 8.85),
        (-95.0, 10.20),
        (-84.5, 10.95),
        (-74.5, 11.45),
        (-63.0, 11.82),
        (Y_REAR + 0.5, 11.90),
        (Y_REAR + 0.5, Z_BASE - 0.5),
    ]
    profile_solid = (
        cq.Workplane("YZ")
        .workplane(offset=CX - OUTER_W)
        .moveTo(roof_pts[0][0], roof_pts[0][1])
        .lineTo(roof_pts[1][0], roof_pts[1][1])
        .spline(roof_pts[2:8], includeCurrent=True)
        .lineTo(roof_pts[8][0], roof_pts[8][1])
        .close()
        .extrude(OUTER_W * 2.0)
    )
    outer = block.intersect(profile_solid).edges(">Z").fillet(2.6)

    inner_block = (
        cq.Workplane("XY")
        .workplane(offset=Z_BASE - 0.5)
        .center(CX, CY)
        .rect(OUTER_W - 2.0 * WALL, OUTER_L - 2.0 * WALL)
        .extrude(9.5)
        .edges("|Z")
        .fillet(1.2)
    )
    in_pts = [(y, z - WALL) for (y, z) in roof_pts]
    in_pts[0] = (roof_pts[0][0], Z_BASE - 1.0)
    in_pts[-1] = (roof_pts[-1][0], Z_BASE - 1.0)
    inner_prof = (
        cq.Workplane("YZ")
        .workplane(offset=CX - OUTER_W)
        .moveTo(in_pts[0][0], in_pts[0][1])
        .lineTo(in_pts[1][0], in_pts[1][1])
        .spline(in_pts[2:8], includeCurrent=True)
        .lineTo(in_pts[8][0], in_pts[8][1])
        .close()
        .extrude(OUTER_W * 2.0)
    )
    cover = outer.cut(inner_block.intersect(inner_prof))

    # 36.0 mm internal snap skirt
    collar_outer = (
        cq.Workplane("XY").workplane(offset=Z_BASE).center(CX, -73.8).rect(20.1, 36.0).extrude(1.0).edges("|Z").fillet(0.9)
    )
    collar_inner = (
        cq.Workplane("XY").workplane(offset=Z_BASE - 0.1).center(CX, -73.8).rect(17.6, 36.4).extrude(1.2)
    )
    lip_outer = (
        cq.Workplane("XY").workplane(offset=Z_BASE - 1.3).center(CX, -73.8).rect(19.56, 35.6).extrude(1.5).edges("|Z").fillet(0.8)
    )
    lip_inner = (
        cq.Workplane("XY").workplane(offset=Z_BASE - 1.5).center(CX, -73.8).rect(17.6, 36.2).extrude(1.9)
    )
    cover = cover.union(collar_outer.cut(collar_inner)).union(lip_outer.cut(lip_inner))

    # Precision Type-C pill cutout + lead-in flare
    usbc_cut = (
        cq.Workplane("XZ").workplane(offset=-(Y_REAR - 3.5)).center(CX, 9.00).slot2D(9.80, 4.00).extrude(-6.0)
    )
    usbc_flare = (
        cq.Workplane("XZ").workplane(offset=-(Y_REAR - 0.55)).center(CX, 9.00).slot2D(10.80, 4.90).extrude(-1.6)
    )
    cover = cover.cut(usbc_cut).cut(usbc_flare)

    # TRRS arch cutout on +X flank
    trrs_side_cut = (
        cq.Workplane("YZ").workplane(offset=185.0).center(-99.83, 4.30).rect(6.8, 5.4).extrude(6.0).edges("|X and >Z").fillet(1.4)
    )
    return cover.cut(trrs_side_cut).val()


def _roof_cut(shp: cq.Shape, x: float, y: float, depth: float, tilt_deg: float = 2.6) -> cq.Shape:
    return shp.rotate((0, 0, 0), (1, 0, 0), tilt_deg).translate((x, y, roof_z_at(y) - depth))


def variant_1_monogram9(base: cq.Shape) -> cq.Shape:
    """#1 Monogram '9' + LED Eye: solid clean visor, bold debossed 9, 1 pinhole LED inside eye."""
    # Large crisp geometric debossed "9" (0.48 mm deep, leaves solid 0.77 mm floor -> zero loose islands)
    m9 = cq.Workplane("XY").text("9", fontsize=15.0, distance=2.5, font="Arial", kind="bold", halign="center", valign="center").val()
    out = base.cut(_roof_cut(m9, CX, -74.0, depth=0.48, tilt_deg=2.7))

    # One subtle Ø2.0 mm LED pinhole right inside the upper loop eye of "9"
    eye = cq.Workplane("XY").circle(1.00).extrude(4.5).val().translate((CX, -71.35, 8.8))
    return out.cut(eye)


def variant_2_braun_grooves(base: cq.Shape) -> cq.Shape:
    """#2 Braun / Teenage Engineering Linear Grooves: 6 parallel pill flutes + LED dot + micro 9."""
    out = base
    for i in range(6):
        gy = -62.5 - i * 3.1
        t = 1.0 if i < 4 else 0.78  # gentle taper matching visor flow
        groove = cq.Workplane("XY").slot2D(11.6 * t, 1.35).extrude(2.2).val()
        out = out.cut(_roof_cut(groove, CX, gy, depth=0.42, tilt_deg=2.6))

    # Tiny corner LED pinhole near USB-C rear edge
    led = cq.Workplane("XY").circle(0.95).extrude(4.5).val().translate((CX + 4.9, -58.6, 9.2))
    out = out.cut(led)

    # Micro tasteful "9" deboss near front slope
    m9 = cq.Workplane("XY").text("9", fontsize=5.6, distance=2.5, font="Arial", kind="bold", halign="center", valign="center").val()
    return out.cut(_roof_cut(m9, CX, -88.2, depth=0.42, tilt_deg=5.2))


def variant_3_stepped_spine(base: cq.Shape) -> cq.Shape:
    """#3 Stepped Spine: architectural sweeping concave-like stepped channel + micro 9 + LED dot."""
    out = base
    # Main wide recessed spine shifted slightly right for dynamic asymmetric light catch
    spine = cq.Workplane("XY").slot2D(30.0, 7.6).rotate((0, 0, 0), (0, 0, 1), 90.0).extrude(3.0).val()
    out = out.cut(_roof_cut(spine, CX + 1.4, -75.0, depth=0.40, tilt_deg=2.8))

    # Thin inner secondary architectural track step (0.28 mm deeper inside spine)
    inner_track = cq.Workplane("XY").slot2D(25.0, 1.4).rotate((0, 0, 0), (0, 0, 1), 90.0).extrude(3.0).val()
    out = out.cut(_roof_cut(inner_track, CX + 1.4, -75.0, depth=0.68, tilt_deg=2.8))

    # One clean LED pinhole at top end of inner track
    led = cq.Workplane("XY").circle(0.95).extrude(4.5).val().translate((CX + 1.4, -61.8, 9.0))
    out = out.cut(led)

    # Minimal offset micro "9" balance mark on the left shoulder
    m9 = cq.Workplane("XY").text("9", fontsize=5.8, distance=2.5, font="Arial", kind="bold", halign="center", valign="center").val()
    return out.cut(_roof_cut(m9, CX - 5.1, -86.5, depth=0.42, tilt_deg=4.5))


def variant_4_tech_window(base: cq.Shape) -> cq.Shape:
    """#4 Clean Tech Window: recessed bezel framing one rounded rectangular MCU window + micro 9."""
    out = base
    # Subtle outer bezel recess step (13.4 x 20.4 mm, 0.36 mm deep) so an acrylic pane can drop in later!
    bezel = cq.Workplane("XY").rect(13.4, 20.4).extrude(2.5).edges("|Z").fillet(2.6).val()
    out = out.cut(_roof_cut(bezel, CX, -70.5, depth=0.36, tilt_deg=2.3))

    # Clean through-window (11.0 x 17.6 mm, R=2.0 mm) showing center chip + LED cleanly
    win = cq.Workplane("XY").rect(11.0, 17.6).extrude(5.5).edges("|Z").fillet(2.0).val()
    out = out.cut(win.rotate((0, 0, 0), (1, 0, 0), 2.3).translate((CX, -70.5, 8.2)))

    # Crisp micro "9" deboss below the window
    m9 = cq.Workplane("XY").text("9", fontsize=6.4, distance=2.5, font="Arial", kind="bold", halign="center", valign="center").val()
    return out.cut(_roof_cut(m9, CX, -88.2, depth=0.42, tilt_deg=5.2))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Building unified blank visor base...")
    base = make_base_visor()

    variants = [
        ("mcu_v1_monogram9", variant_1_monogram9),
        ("mcu_v2_braun_grooves", variant_2_braun_grooves),
        ("mcu_v3_stepped_spine", variant_3_stepped_spine),
        ("mcu_v4_tech_window", variant_4_tech_window),
    ]
    for name, fn in variants:
        shp = fn(base)
        valid = shp.isValid()
        n_solids = len(shp.Solids())
        vol_cm3 = shp.Volume() / 1000.0
        out_stl = OUT_DIR / f"{name}.stl"
        cq.exporters.export(cq.Workplane(obj=shp), str(out_stl), tolerance=0.05, angularTolerance=0.15)
        print(f"  {name:24s} valid={valid} solids={n_solids} vol={vol_cm3:.2f}cm3 -> {out_stl.stat().st_size/1024:.0f} KB")
        if not valid or n_solids != 1:
            raise RuntimeError(f"Variant {name} failed validity check: valid={valid}, solids={n_solids}")


if __name__ == "__main__":
    main()
