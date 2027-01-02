"""Render multi-view PNG preview of the 9sweep v3 MX Wedge case."""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).resolve().parent
BASE_DIR = OUT_DIR.parent / "9sweep-case-v3-mx"
sys.path.insert(0, str(BASE_DIR))
import render_preview as rp  # noqa: E402

PREV_DIR = OUT_DIR / "preview"
PREV_DIR.mkdir(parents=True, exist_ok=True)


def main():
    bot_l = rp.load_stl(OUT_DIR / "9sweep_v3_mx_wedge_bottom_LEFT.stl")
    shield = rp.load_stl(OUT_DIR / "9sweep_v3_mx_wedge_battery_shield.stl")
    plate_l = rp.load_stl(OUT_DIR / "9sweep_v3_mx_wedge_plate_LEFT.stl")
    cov_l = rp.load_stl(OUT_DIR / "9sweep_v3_mx_wedge_mcu_cover_LEFT.stl")
    desk_l = rp.load_stl(OUT_DIR / "9sweep_v3_mx_wedge_assembly_desk_LEFT.stl")

    c_bot = (0.68, 0.70, 0.73)
    c_plate = (0.86, 0.87, 0.89)
    c_cov = (0.24, 0.26, 0.29)
    c_shd = (0.50, 0.56, 0.62)

    fig = plt.figure(figsize=(15, 11), facecolor="#F2F3F5")
    fig.suptitle("9sweep v3 MX WEDGE  |  3.05 deg Built-in Tilt (10.2 mm Front -> 15.5 mm Rear, 303048 Rear Bay)",
                 fontsize=12.5, fontweight="bold", color="#141619", y=0.97)

    # 1. Isometric Resting on Desk
    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    rp.plot_meshes(ax1, [
        (desk_l, c_bot, (0.45, -0.5, 0.75)),
    ], elev=32, azim=-56, title="Isometric Resting Flat on Desk (3.05 deg Tilt)")

    # 2. Side Elevation (shows sleek thin front -> tall rear wedge!)
    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    rp.plot_meshes(ax2, [
        (desk_l, (0.72, 0.74, 0.77), (0.85, -0.15, 0.45)),
    ], elev=2, azim=0, title="Side Profile (10.2 mm Front -> 15.5 mm Rear, Zero Wobble)")

    # 3. Exploded Stackup
    ax3 = fig.add_subplot(2, 2, 3, projection="3d")
    sh_off = shield.copy(); sh_off[:, :, 2] += 18.0
    pl_off = plate_l.copy(); pl_off[:, :, 2] += 36.0
    cv_off = cov_l.copy(); cv_off[:, :, 2] += 54.0
    rp.plot_meshes(ax3, [
        (bot_l, c_bot, (0.45, -0.5, 0.75)),
        (sh_off, c_shd, (0.45, -0.5, 0.75)),
        (pl_off, c_plate, (0.45, -0.5, 0.75)),
        (cv_off, c_cov, (0.45, -0.5, 0.75)),
    ], elev=26, azim=-48, title="Exploded: Wedge Tray / Rear Shield / 1.5 mm Plate / MCU Cover")

    # 4. Inside Tray (shows rear 303048 bay clear of MCU antenna!)
    ax4 = fig.add_subplot(2, 2, 4, projection="3d")
    rp.plot_meshes(ax4, [
        (bot_l, (0.72, 0.74, 0.77), (0.35, -0.45, 0.85)),
    ], elev=70, azim=-90, title="Inside Tray (303048 Rear Bay Right of MCU + Relief Pockets)")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    p = PREV_DIR / "9sweep_v3_mx_wedge_overview.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    print("Saved:", p)


if __name__ == "__main__":
    main()
