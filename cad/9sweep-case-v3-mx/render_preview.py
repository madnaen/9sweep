"""Render crisp multi-view matte Silver Mono PNG previews from generated STLs.

Uses pure Python binary STL loading + Matplotlib 3D Poly3DCollection shading
(zero extra deps beyond numpy + matplotlib).

Outputs:
  preview/9sweep_v3_mx_case_overview.png
  preview/9sweep_v3_mx_case_bottom_and_kickstand.png
"""

from __future__ import annotations

import struct
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT_DIR = Path(__file__).resolve().parent
PREV_DIR = OUT_DIR / "preview"
PREV_DIR.mkdir(parents=True, exist_ok=True)


def load_stl(path: Path) -> np.ndarray:
    """Return (N, 3, 3) float32 array of triangles from binary or ASCII STL."""
    with open(path, "rb") as f:
        header = f.read(80)
        count_b = f.read(4)
        if len(count_b) < 4:
            return np.zeros((0, 3, 3), dtype=np.float32)
        n = struct.unpack("<I", count_b)[0]
        f.seek(0, 2)
        size = f.tell()
        if size == 84 + n * 50:
            f.seek(84)
            dt = np.dtype([
                ("n", "<f4", (3,)),
                ("v", "<f4", (3, 3)),
                ("a", "<u2"),
            ])
            data = np.fromfile(f, dtype=dt, count=n)
            return data["v"]
    # Fallback ASCII STL
    tris = []
    cur = []
    with open(path, "r", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line.startswith("vertex "):
                parts = line.split()
                cur.append([float(parts[1]), float(parts[2]), float(parts[3])])
                if len(cur) == 3:
                    tris.append(cur)
                    cur = []
    return np.array(tris, dtype=np.float32)


def shade_tris(tris: np.ndarray, base_rgb=(0.76, 0.78, 0.80), light_dir=(0.45, -0.55, 0.70)):
    v1 = tris[:, 1] - tris[:, 0]
    v2 = tris[:, 2] - tris[:, 0]
    n = np.cross(v1, v2)
    nl = np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    n /= nl
    L = np.array(light_dir, dtype=np.float32)
    L /= np.linalg.norm(L)
    diff = np.clip(np.abs(n @ L), 0.0, 1.0)
    # Soft studio lighting (0.34 ambient + 0.66 diffuse)
    intensity = 0.34 + 0.66 * diff
    rgb = np.clip(np.outer(intensity, np.array(base_rgb, dtype=np.float32)), 0.0, 1.0)
    return rgb


def plot_meshes(ax, items, elev: float, azim: float, title: str,
                xlim=None, ylim=None, zlim=None, max_tris=120000):
    merged_tris = []
    merged_fc = []
    all_pts = []
    for tris, color, light in items:
        if len(tris) == 0:
            continue
        t_use = tris if len(tris) <= max_tris else tris[::max(1, len(tris) // max_tris)]
        fc = shade_tris(t_use, base_rgb=color, light_dir=light)
        merged_tris.append(t_use)
        merged_fc.append(fc)
        all_pts.append(tris.reshape(-1, 3))

    # Merge into a SINGLE Poly3DCollection so Matplotlib depth-sorts ALL parts together!
    tris_all = np.vstack(merged_tris)
    fc_all = np.vstack(merged_fc)
    poly = Poly3DCollection(tris_all, facecolors=fc_all, edgecolors="none", antialiased=False)
    ax.add_collection3d(poly)

    pts = np.vstack(all_pts)
    mn = pts.min(axis=0)
    mx = pts.max(axis=0)
    mid = 0.5 * (mn + mx)
    span = max((mx - mn).max(), 1.0) * 0.43
    ax.set_xlim(xlim if xlim else (mid[0] - span, mid[0] + span))
    ax.set_ylim(ylim if ylim else (mid[1] - span, mid[1] + span))
    ax.set_zlim(zlim if zlim else (mid[2] - span, mid[2] + span))
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_facecolor("#F2F3F5")
    ax.set_title(title, fontsize=11, fontweight="bold", color="#1E2024", pad=2)


def main():
    bot_l = load_stl(OUT_DIR / "9sweep_v3_mx_bottom_LEFT.stl")
    shield = load_stl(OUT_DIR / "9sweep_v3_mx_battery_shield.stl")
    plate_l = load_stl(OUT_DIR / "9sweep_v3_mx_plate_LEFT.stl")
    cov_l = load_stl(OUT_DIR / "9sweep_v3_mx_mcu_cover_LEFT.stl")
    closed_l = load_stl(OUT_DIR / "9sweep_v3_mx_assembly_closed_LEFT.stl")
    open_l = load_stl(OUT_DIR / "9sweep_v3_mx_assembly_open_L2_LEFT.stl")

    print("Loaded STL tris:",
          f"bot={len(bot_l)}, shield={len(shield)}, plate={len(plate_l)}, cov={len(cov_l)}, "
          f"closed={len(closed_l)}, open={len(open_l)}")

    # Silver Mono palette
    c_bot = (0.68, 0.70, 0.73)     # Matte silver anodized tray
    c_plate = (0.86, 0.87, 0.89)   # Crisp light silver switch plate
    c_cov = (0.24, 0.26, 0.29)     # Accent graphite/black MCU cover
    c_shd = (0.50, 0.56, 0.62)     # Slate blue-grey battery shield

    # Figure 1: Top / Isometric / Exploded / Side Profile
    fig = plt.figure(figsize=(15, 11), facecolor="#F2F3F5")
    fig.suptitle("9sweep v3 MX Case  |  Silver Mono (503048 Bay + 1.5 mm MX Plate + Flush Kickstands)",
                 fontsize=13, fontweight="bold", color="#141619", y=0.97)

    # 1. Isometric Assembled
    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    plot_meshes(ax1, [
        (bot_l, c_bot, (0.4, -0.5, 0.8)),
        (plate_l, c_plate, (0.4, -0.5, 0.8)),
        (cov_l, c_cov, (0.4, -0.5, 0.8)),
    ], elev=38, azim=-58, title="Isometric Assembled (LEFT)")

    # 2. Top Orthographic-ish View
    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    plot_meshes(ax2, [
        (bot_l, c_bot, (0.2, -0.2, 0.95)),
        (plate_l, c_plate, (0.2, -0.2, 0.95)),
        (cov_l, c_cov, (0.2, -0.2, 0.95)),
    ], elev=85, azim=-90, title="Top Plan View (18x MX Cutouts + RST + MCU Cover)")

    # 3. Exploded Stackup
    ax3 = fig.add_subplot(2, 2, 3, projection="3d")
    sh_off = shield.copy(); sh_off[:, :, 2] += 18.0
    pl_off = plate_l.copy(); pl_off[:, :, 2] += 36.0
    cv_off = cov_l.copy(); cv_off[:, :, 2] += 54.0
    plot_meshes(ax3, [
        (bot_l, c_bot, (0.45, -0.5, 0.75)),
        (sh_off, c_shd, (0.45, -0.5, 0.75)),
        (pl_off, c_plate, (0.45, -0.5, 0.75)),
        (cv_off, c_cov, (0.45, -0.5, 0.75)),
    ], elev=26, azim=-50, title="Exploded: Tray / 503048 Shield / 1.5 mm Plate / MCU Cover")

    # 4. Side Elevation (L2 deployed!)
    ax4 = fig.add_subplot(2, 2, 4, projection="3d")
    plot_meshes(ax4, [
        (open_l, (0.72, 0.74, 0.77), (0.8, -0.2, 0.5)),
    ], elev=6, azim=-4, title="Side Profile (L2 ~8 deg Kickstand Deployed)")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    p1 = PREV_DIR / "9sweep_v3_mx_case_overview.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    print("Saved:", p1)

    # Figure 2: Underside (Closed Flush vs Open L2 Deployed) + Inside Bottom Tray
    fig2 = plt.figure(figsize=(18, 6.8), facecolor="#F2F3F5")
    fig2.suptitle("9sweep v3 MX Tray & Underside  |  503048 Bay + Flush Recessed Kickstands + Luna-9",
                  fontsize=13, fontweight="bold", color="#141619", y=0.96)

    axb0 = fig2.add_subplot(1, 3, 1, projection="3d")
    plot_meshes(axb0, [
        (bot_l, (0.72, 0.74, 0.77), (0.35, -0.45, 0.85)),
    ], elev=66, azim=-90, title="Inside Tray (503048 Bay + Relief Pockets)")

    # Flip bottom mesh around Y axis (like flipping a keyboard over on desk!) so +Z looks straight at underside!
    def flip_y_view(t: np.ndarray) -> np.ndarray:
        out = t.copy()
        out[:, :, 0] = -out[:, :, 0]
        out[:, :, 2] = -out[:, :, 2]
        return out

    axb1 = fig2.add_subplot(1, 3, 2, projection="3d")
    plot_meshes(axb1, [
        (flip_y_view(closed_l), (0.68, 0.70, 0.74), (0.2, -0.2, 0.95)),
    ], elev=85, azim=-90, title="Underside CLOSED (Flipped Like Real Keyboard)")

    axb2 = fig2.add_subplot(1, 3, 3, projection="3d")
    plot_meshes(axb2, [
        (flip_y_view(open_l), (0.68, 0.70, 0.74), (0.4, -0.5, 0.8)),
    ], elev=38, azim=-52, title="Underside OPEN (L2 Deployed 98 deg)")

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    p2 = PREV_DIR / "9sweep_v3_mx_case_bottom_and_kickstand.png"
    fig2.savefig(p2, dpi=150)
    plt.close(fig2)
    print("Saved:", p2)


if __name__ == "__main__":
    main()
