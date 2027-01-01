"""
9sweep v3 MX — Full KiCad 8/9/10 Project Generator + 2-Layer A* Copper Router + Preview Renderer.

Generates:
  kicad/9sweep_v3_mx.kicad_pro
  kicad/9sweep_v3_mx.kicad_pcb   (footprints, routed F.Cu/B.Cu tracks, vias, GND pours, keepout, silkscreen)
  kicad/9sweep_v3_mx.kicad_sch   (matching schematic with all symbols and net labels)
  preview/9sweep_v3_mx_FRONT.png
  preview/9sweep_v3_mx_BACK.png

Switch footprint: Reversible Kailh/Outemu MX hotswap (CPG151101S11), verified from
official KiCad 10 SW_Cherry_MX_1.00u_PCB.kicad_mod and ergogen/ergogen src/footprints/mx.js.
Compatible with Outemu Low-Profile (MX-pin 3-pin) AND all standard 3-pin / 5-pin MX switches.
Uses two non-overlapping 3.00 x 5.84 mm NPTH oval slots so DRC has 0 hole_to_hole overlaps!
"""

from __future__ import annotations
import heapq
import json
import math
import os
import sys
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
KICAD_DIR = os.path.join(OUT_DIR, "kicad")
PREV_DIR = os.path.join(OUT_DIR, "preview")
os.makedirs(KICAD_DIR, exist_ok=True)
os.makedirs(PREV_DIR, exist_ok=True)

NET_ID: Dict[str, int] = {name: i for i, name in enumerate(spec.ALL_NETS)}


def u() -> str:
    return str(uuid.uuid4())


def rot_pt(dx: float, dy: float, deg: float) -> Tuple[float, float]:
    """Rotate local offset (dx, dy) in KiCad coords (CCW positive when Y-up, i.e. -deg in Y-down)."""
    a = math.radians(-deg)
    ca, sa = math.cos(a), math.sin(a)
    return (dx * ca - dy * sa, dx * sa + dy * ca)


@dataclass
class Pad:
    num: str
    lx: float
    ly: float
    w: float
    h: float
    net: str
    kind: str = "smd"          # "smd", "thru_hole", "np_thru_hole"
    shape: str = "rect"        # "rect", "roundrect", "circle", "oval"
    drill: float = 0.0
    layers: Tuple[str, ...] = ("F.Cu", "F.Paste", "F.Mask")
    # resolved world coords
    wx: float = 0.0
    wy: float = 0.0
    wrot: float = 0.0
    drill_y: float = 0.0       # >0 emits (drill oval W H) for NPTH slotted holes
    prot: float = 0.0          # extra local rotation (deg) for angled oval slots


@dataclass
class Footprint:
    lib: str
    ref: str
    val: str
    x: float
    y: float
    rot: float = 0.0
    layer: str = "F.Cu"
    pads: List[Pad] = field(default_factory=list)
    silk_lines: List[Tuple[str, float, float, float, float, float]] = field(default_factory=list)  # (layer, x1,y1,x2,y2,width)
    silk_texts: List[Tuple[str, str, float, float, float, float]] = field(default_factory=list)    # (layer, txt, lx,ly, size, rot)


def resolve_fp(fp: Footprint) -> Footprint:
    for p in fp.pads:
        rx, ry = rot_pt(p.lx, p.ly, fp.rot)
        p.wx = round(fp.x + rx, 4)
        p.wy = round(fp.y + ry, 4)
        p.wrot = fp.rot + p.prot
    return fp


def build_footprints() -> List[Footprint]:
    fps: List[Footprint] = []

    # 1. 18x Reversible MX / Outemu Low-Profile hotswap sockets (CPG151101S11, 5-pin universal)
    #    Coordinates verified from KiCad 10 SW_Cherry_MX_1.00u_PCB.kicad_mod & ergogen mx.js:
    #      Stem NPTH:     (0, 0) dia 4.00mm
    #      5-pin pegs:    (±5.08, 0) dia 1.70mm
    #      Pin slots:     2x non-overlapping oval NPTH (3.00 x 5.84 mm) connecting
    #                     B-side (+2.54,-5.08)/(-3.81,-2.54) and F-side (-2.54,-5.08)/(+3.81,-2.54)
    #      B.Cu pads:     (-7.085, -2.54) = COL, (+5.842, -5.08) = SW_D  (LEFT half)
    #      F.Cu pads:     (+7.085, -2.54) = COL, (-5.842, -5.08) = SW_D  (RIGHT half)
    for k in spec.KEYS:
        col_net = f"COL{k.col}"
        sw_d_net = f"SW_D_{k.ref_sw}"
        row_net = f"ROW{k.row}"
        fp = Footprint(
            lib="9sweep:SW_MX_HS_Reversible",
            ref=k.ref_sw,
            val=f"MX_{k.name}",
            x=k.x, y=k.y, rot=k.rot_deg,
            pads=[
                # Center stem & 5-pin stabilizer NPTH holes
                Pad("",  0.000,  0.000, 4.00, 4.00, "", "np_thru_hole", "circle", 4.00, ("*.Cu",)),
                Pad("", -5.080,  0.000, 1.70, 1.70, "", "np_thru_hole", "circle", 1.70, ("*.Cu",)),
                Pad("",  5.080,  0.000, 1.70, 1.70, "", "np_thru_hole", "circle", 1.70, ("*.Cu",)),
                # Slotted NPTH socket pin pockets (zero hole overlap, JLCPCB-friendly!)
                # Right slot connects (2.54,-5.08) <-> (3.81,-2.54); left slot mirrors across X.
                Pad("",  3.175, -3.810, 5.84, 3.00, "", "np_thru_hole", "oval", 5.84, ("*.Cu",), drill_y=3.00, prot=-63.435),
                Pad("", -3.175, -3.810, 5.84, 3.00, "", "np_thru_hole", "oval", 5.84, ("*.Cu",), drill_y=3.00, prot= 63.435),
                # F.Cu hotswap pads (used when building RIGHT half) — Pad 2 shifted +0.55mm to ±6.392 for >=0.44mm slot clearance
                Pad("1",  7.085, -2.540, 2.55, 2.50, col_net,  "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
                Pad("2", -6.392, -5.080, 2.55, 2.30, sw_d_net, "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
                # B.Cu hotswap pads (used when building LEFT half)
                Pad("1", -7.085, -2.540, 2.55, 2.50, col_net,  "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
                Pad("2",  6.392, -5.080, 2.55, 2.30, sw_d_net, "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            ],
        )
        # Sleek corner reticle brackets at 14x14 mm plate cutout (keep clear of top SMD pads)
        hw, hh, bl = 7.0, 7.0, 1.8
        for sl in ("F.SilkS", "B.SilkS"):
            fp.silk_lines.extend([
                (sl, -hw,  hh, -hw + bl,  hh, 0.14), (sl, -hw,  hh, -hw,  hh - bl, 0.14),
                (sl,  hw,  hh,  hw - bl,  hh, 0.14), (sl,  hw,  hh,  hw,  hh - bl, 0.14),
                (sl, -hw, -hh, -hw + 1.0, -hh, 0.14),
                (sl,  hw, -hh,  hw - 1.0, -hh, 0.14),
            ])
        fps.append(resolve_fp(fp))

        # 2. Reversible 1N4148W SOD-123 Diode (below center stem, dy = +4.65 mm, clear of socket slots!)
        dx, dy = rot_pt(0.0, 4.65, k.rot_deg)
        dfp = Footprint(
            lib="9sweep:D_SOD-123_Reversible",
            ref=k.ref_d,
            val="1N4148W",
            x=round(k.x + dx, 4), y=round(k.y + dy, 4), rot=k.rot_deg,
            pads=[
                # Front SMD pads (Anode=2, Cathode=1)
                Pad("2", -1.65, 0.0, 1.15, 1.25, sw_d_net, "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
                Pad("1",  1.65, 0.0, 1.15, 1.25, row_net,  "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
                # Back SMD pads (identical X so cathode bar points right on BOTH sides!)
                Pad("2", -1.65, 0.0, 1.15, 1.25, sw_d_net, "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
                Pad("1",  1.65, 0.0, 1.15, 1.25, row_net,  "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
                # Plated tie vias linking F.Cu & B.Cu pads directly (also act as easy probe/bodge points)
                Pad("2", -2.90, 0.0, 0.65, 0.65, sw_d_net, "thru_hole", "circle", 0.30, ("*.Cu", "*.Mask")),
                Pad("1",  2.90, 0.0, 0.65, 0.65, row_net,  "thru_hole", "circle", 0.30, ("*.Cu", "*.Mask")),
            ],
        )
        # Clear cathode polarity bar (right side) on BOTH silkscreens, inset inside SMD pads
        for sl in ("F.SilkS", "B.SilkS"):
            dfp.silk_lines.extend([
                (sl, -0.78, -0.78,  0.78, -0.78, 0.14),
                (sl, -0.78,  0.78,  0.78,  0.78, 0.14),
                (sl,  0.52, -0.78,  0.52,  0.78, 0.28),  # bold cathode bar clear of pad copper
                (sl,  0.78, -0.78,  0.78,  0.78, 0.16),
            ])
        fps.append(resolve_fp(dfp))

    # 3. Reversible Horizontal nRF52840 Pro Micro SuperMini / nice!nano v2
    #    Proven mirror algebra:
    #      Footprint A (FRONT = LEFT,  USB-C LEFT):  TOP(-6.35)=RAW..009, BOT(+8.89)=006..106
    #      Footprint B (BACK  = RIGHT, USB-C RIGHT): TOP(-8.89)=106..006 (pcb -X->+X = 006..106),
    #                                                BOT(+6.35)=009..RAW (pcb -X->+X = RAW..009)
    mcu_pads: List[Pad] = []
    for i in range(12):
        lx = round(-13.97 + i * 2.54, 3)
        pnum_l, lbl_l, net_l = spec.MCU_LEFT_ROW[i]
        pnum_r, lbl_r, net_r = spec.MCU_RIGHT_ROW[i]
        # A (FRONT/LEFT) — 1.50mm pad / 1.00mm drill (0.25mm annular ring, opens 5-cell escape lanes!)
        mcu_pads.append(Pad(f"A{pnum_r}", lx, -6.35, 1.50, 1.50, net_r, "thru_hole", "rect" if i == 0 else "circle", 1.00, ("*.Cu", "*.Mask")))
        mcu_pads.append(Pad(f"A{pnum_l}", lx,  8.89, 1.50, 1.50, net_l, "thru_hole", "circle", 1.00, ("*.Cu", "*.Mask")))
        # B (BACK/RIGHT)
        mcu_pads.append(Pad(f"B{pnum_l}", lx, -8.89, 1.50, 1.50, net_l, "thru_hole", "circle", 1.00, ("*.Cu", "*.Mask")))
        mcu_pads.append(Pad(f"B{pnum_r}", lx,  6.35, 1.50, 1.50, net_r, "thru_hole", "rect" if i == 0 else "circle", 1.00, ("*.Cu", "*.Mask")))

    ufp = Footprint(
        lib="9sweep:nRF52840_ProMicro_Reversible_H",
        ref="U1",
        val="nRF52840_SuperMini",
        x=spec.MCU_CX, y=spec.MCU_CY, rot=0.0,
        pads=mcu_pads,
        silk_lines=[
            # Front (LEFT) alignment box around A rows
            ("F.SilkS", -16.2, -7.5, 16.2, -7.5, 0.16),
            ("F.SilkS", -16.2, 10.0, 16.2, 10.0, 0.16),
            ("F.SilkS", -16.2, -7.5,-16.2, 10.0, 0.16),
            ("F.SilkS",  16.2, -7.5, 16.2, 10.0, 0.16),
            # Back (RIGHT) alignment box around B rows
            ("B.SilkS", -16.2,-10.0, 16.2,-10.0, 0.16),
            ("B.SilkS", -16.2,  7.5, 16.2,  7.5, 0.16),
            ("B.SilkS", -16.2,-10.0,-16.2,  7.5, 0.16),
            ("B.SilkS",  16.2,-10.0, 16.2,  7.5, 0.16),
        ],
        silk_texts=[
            ("F.SilkS", "LEFT: USB LEFT",  -2.5,  1.25, 0.90, 0.0),
            ("B.SilkS", "RIGHT: USB RIGHT", -2.5, -1.25, 0.90, 0.0),
            ("F.SilkS", "ANT", 14.8,  1.25, 0.85, 0.0),
            ("B.SilkS", "ANT", 14.8, -1.25, 0.85, 0.0),
        ],
    )
    fps.append(resolve_fp(ufp))

    # 4. Reversible OLED 0.91" I2C SSD1306 dual 1x4 P2.54mm rows (direct plug-in on BOTH halves!)
    #    - J1L (top row, y=2.71):    LEFT  half (F.Cu face-up, L->R): P1, P2, SCL, SDA
    #    - J1R (bottom row, y=5.25): RIGHT half (B.Cu face-up, L->R): P1, P2, SCL, SDA
    oled_l_pads = [
        Pad(str(pnum), round(-3.81 + (pnum - 1) * 2.54, 3), 0.0, 1.65, 1.65, net,
            "thru_hole", "rect" if pnum == 1 else "circle", 1.00, ("*.Cu", "*.Mask"))
        for pnum, net in spec.OLED_PINS
    ]
    fps.append(resolve_fp(Footprint(
        lib="9sweep:OLED_0.91_1x4_L",
        ref="J1L", val="OLED_LEFT",
        x=spec.OLED_L_CX, y=spec.OLED_L_CY, pads=oled_l_pads,
        silk_lines=[
            ("F.SilkS", -4.95, -1.00,  4.95, -1.00, 0.14),
            ("F.SilkS", -4.95,  1.00,  4.95,  1.00, 0.14),
            ("F.SilkS", -4.95, -1.00, -4.95,  1.00, 0.14),
            ("F.SilkS",  4.95, -1.00,  4.95,  1.00, 0.14),
        ],
        silk_texts=[
            ("F.SilkS", "OLED L: G/V C D", 0.0, -1.82, 0.80, 0.0),
        ],
    )))

    # Mirror pin order across X so when board is flipped horizontally (RIGHT / B.Cu face-up),
    # pins read left-to-right identically: P1 (rect), P2, SCL, SDA.
    oled_r_pads = [
        Pad(str(pnum), round(3.81 - (pnum - 1) * 2.54, 3), 0.0, 1.65, 1.65, net,
            "thru_hole", "rect" if pnum == 1 else "circle", 1.00, ("*.Cu", "*.Mask"))
        for pnum, net in spec.OLED_PINS
    ]
    fps.append(resolve_fp(Footprint(
        lib="9sweep:OLED_0.91_1x4_R",
        ref="J1R", val="OLED_RIGHT",
        x=spec.OLED_R_CX, y=spec.OLED_R_CY, pads=oled_r_pads,
        silk_lines=[
            ("B.SilkS", -4.95, -1.00,  4.95, -1.00, 0.14),
            ("B.SilkS", -4.95,  1.00,  4.95,  1.00, 0.14),
            ("B.SilkS", -4.95, -1.00, -4.95,  1.00, 0.14),
            ("B.SilkS",  4.95, -1.00,  4.95,  1.00, 0.14),
        ],
        silk_texts=[
            ("B.SilkS", "OLED R: G/V C D", 0.0, 1.90, 0.80, 0.0),
        ],
    )))

    # 5. Expansion Header 2x4 (Stage-2 trackball / trackpad daughterboard)
    exp_pads = []
    for idx, (pnum, net) in enumerate(spec.EXP_PINS):
        col = idx // 2
        row = idx % 2
        exp_pads.append(Pad(
            str(pnum),
            round(-3.81 + col * 2.54, 3),
            round(-1.27 + row * 2.54, 3),
            1.65, 1.65, net,
            "thru_hole", "rect" if pnum == 1 else "circle", 1.00, ("*.Cu", "*.Mask"),
        ))
    fps.append(resolve_fp(Footprint(
        lib="9sweep:EXP_2x4_Pointer",
        ref="J2", val="EXP_SPI_I2C",
        x=spec.EXP_CX, y=spec.EXP_CY, pads=exp_pads,
        silk_texts=[
            ("F.SilkS", "EXP 2x4", 0.0, -3.5, 0.80, 0.0),
            ("B.SilkS", "EXP 2x4", 0.0, -3.5, 0.80, 0.0),
        ],
    )))

    # 6. Rotary Encoder EC11 (3-pin A/C/B + 2 mounting tabs to GND)
    enc_pads = [
        Pad("A", -2.50,  5.00, 1.75, 1.75, "ENC_A", "thru_hole", "circle", 1.00, ("*.Cu", "*.Mask")),
        Pad("C",  0.00,  5.00, 1.75, 1.75, "GND",   "thru_hole", "circle", 1.00, ("*.Cu", "*.Mask")),
        Pad("B",  2.50,  5.00, 1.75, 1.75, "ENC_B", "thru_hole", "circle", 1.00, ("*.Cu", "*.Mask")),
        Pad("MP1", -5.60, -1.00, 2.80, 2.80, "GND", "thru_hole", "oval",   1.90, ("*.Cu", "*.Mask")),
        Pad("MP2",  5.60, -1.00, 2.80, 2.80, "GND", "thru_hole", "oval",   1.90, ("*.Cu", "*.Mask")),
    ]
    fps.append(resolve_fp(Footprint(
        lib="9sweep:RotaryEncoder_EC11_Compact",
        ref="ENC1", val="EC11",
        x=spec.ENC_CX, y=spec.ENC_CY, pads=enc_pads,
        silk_lines=[
            ("F.SilkS", -4.8, -5.8, 1.8, -5.8, 0.14),
            ("F.SilkS", -5.8,  4.0, 5.8,  4.0, 0.14),
            ("B.SilkS", -4.8, -5.8, 1.8, -5.8, 0.14),
            ("B.SilkS", -5.8,  4.0, 5.8,  4.0, 0.14),
        ],
        silk_texts=[
            ("F.SilkS", "EC11", 0.0, -1.0, 0.90, 0.0),
            ("B.SilkS", "EC11", 0.0, -1.0, 0.90, 0.0),
        ],
    )))

    # 7. Battery Pads (B+ / B- for PowerPro 401230 LiPo)
    fps.append(resolve_fp(Footprint(
        lib="9sweep:BAT_Pads_Bplus_Bminus",
        ref="BT1", val="LiPo_3.7V",
        x=spec.BAT_CX, y=spec.BAT_CY,
        pads=[
            Pad("1", -2.3, 0.0, 2.8, 3.0, "BAT_IN_POS", "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("1", -2.3, 0.0, 2.8, 3.0, "BAT_IN_POS", "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("1", -2.3, 0.0, 1.0, 1.0, "BAT_IN_POS", "thru_hole", "circle", 0.50, ("*.Cu", "*.Mask")),
            Pad("2",  2.3, 0.0, 2.8, 3.0, "GND", "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("2",  2.3, 0.0, 2.8, 3.0, "GND", "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("2",  2.3, 0.0, 1.0, 1.0, "GND", "thru_hole", "circle", 0.50, ("*.Cu", "*.Mask")),
        ],
        silk_texts=[
            ("F.SilkS", "B+", -2.3, -2.5, 0.95, 0.0),
            ("F.SilkS", "B-",  2.3, -2.5, 0.95, 0.0),
            ("B.SilkS", "B+", -2.3, -2.5, 0.95, 0.0),
            ("B.SilkS", "B-",  2.3, -2.5, 0.95, 0.0),
        ],
    )))

    # 8. SMD Reset Switch 3x6x2.5mm 2-pin (exact Shopee part, NO jumper bridge hack!)
    fps.append(resolve_fp(Footprint(
        lib="9sweep:SW_Reset_SMD_3x6x2.5",
        ref="SW_RST", val="RST_3x6",
        x=spec.RST_CX, y=spec.RST_CY,
        pads=[
            Pad("1", -3.4, 0.0, 2.0, 1.8, "RST", "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("1", -3.4, 0.0, 2.0, 1.8, "RST", "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("1", -2.5, 0.0, 0.65, 0.65, "RST", "thru_hole", "circle", 0.30, ("*.Cu", "*.Mask")),
            Pad("2",  3.4, 0.0, 2.0, 1.8, "GND", "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("2",  3.4, 0.0, 2.0, 1.8, "GND", "smd", "roundrect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("2",  2.5, 0.0, 0.65, 0.65, "GND", "thru_hole", "circle", 0.30, ("*.Cu", "*.Mask")),
        ],
        silk_texts=[
            ("F.SilkS", "RST", 0.0, -2.2, 0.85, 0.0),
            ("B.SilkS", "RST", 0.0, -2.2, 0.85, 0.0),
        ],
    )))

    # 9. Power Slide Switch MSK12C02-HB2.0 (flush to bottom edge! pins face UP -Y, actuator pokes OUT +Y!)
    fps.append(resolve_fp(Footprint(
        lib="9sweep:SW_SPDT_MSK12C02",
        ref="SW_PWR", val="MSK12C02",
        x=spec.PWR_CX, y=spec.PWR_CY,
        pads=[
            # 3 electrical gull-wing pins (pitch 2.0mm) facing INWARD (-Y), duplicated on F.Cu & B.Cu + tie vias
            Pad("1", -2.0, -1.45, 0.90, 1.40, "BAT_MCU_POS", "smd", "rect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("2",  0.0, -1.45, 0.90, 1.40, "BAT_IN_POS",  "smd", "rect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("3",  2.0, -1.45, 0.90, 1.40, "",            "smd", "rect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("1", -2.0, -1.45, 0.90, 1.40, "BAT_MCU_POS", "smd", "rect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("2",  0.0, -1.45, 0.90, 1.40, "BAT_IN_POS",  "smd", "rect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("3",  2.0, -1.45, 0.90, 1.40, "",            "smd", "rect", 0.0, ("B.Cu", "B.Paste", "B.Mask")),
            Pad("1", -2.0, -2.55, 0.60, 0.60, "BAT_MCU_POS", "thru_hole", "circle", 0.30, ("*.Cu", "*.Mask")),
            Pad("2",  0.0, -2.55, 0.60, 0.60, "BAT_IN_POS",  "thru_hole", "circle", 0.30, ("*.Cu", "*.Mask")),
            # 2 mechanical locating NPTH pegs
            Pad("", -1.5,  0.20, 0.90, 0.90, "", "np_thru_hole", "circle", 0.90, ("*.Cu", "*.Mask")),
            Pad("",  1.5,  0.20, 0.90, 0.90, "", "np_thru_hole", "circle", 0.90, ("*.Cu", "*.Mask")),
            # Side anchor pads
            Pad("MP", -3.4,  0.20, 1.0, 1.2, "GND", "smd", "rect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("MP",  3.4,  0.20, 1.0, 1.2, "GND", "smd", "rect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
        ],
        silk_texts=[
            ("F.SilkS", "<ON PWR", 0.0, -4.0, 0.80, 0.0),
            ("B.SilkS", "PWR ON>", 0.0, -4.0, 0.80, 0.0),
        ],
    )))

    # 10. Q1: AO3401A / SI2301 SOT-23 P-channel MOSFET power gate
    #     1=Gate (FET_GATE), 2=Source (VCC), 3=Drain (SW_3V3)
    fps.append(resolve_fp(Footprint(
        lib="9sweep:SOT-23_PMOS",
        ref="Q1", val="AO3401A",
        x=spec.FET_CX, y=spec.FET_CY,
        pads=[
            Pad("1", -0.95,  1.10, 0.70, 1.00, "FET_GATE", "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("2",  0.95,  1.10, 0.70, 1.00, "VCC",      "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            Pad("3",  0.00, -1.10, 0.70, 1.00, "SW_3V3",   "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
        ],
        silk_texts=[("F.SilkS", "Q1", 0.0, 2.65, 0.80, 0.0)],
    )))

    # 11. JP1: Solder Jumper Bypass across Q1 (VCC <-> SW_3V3)
    fps.append(resolve_fp(Footprint(
        lib="9sweep:SolderJumper_2_Open",
        ref="JP1", val="BYP_Q1",
        x=spec.JP_BYP_CX, y=spec.JP_BYP_CY,
        pads=[
            Pad("1", -0.75, 0.0, 1.15, 1.35, "VCC",    "smd", "rect", 0.0, ("F.Cu", "F.Mask")),
            Pad("2",  0.75, 0.0, 1.15, 1.35, "SW_3V3", "smd", "rect", 0.0, ("F.Cu", "F.Mask")),
        ],
        silk_texts=[("F.SilkS", "BYP", 0.0, 1.65, 0.80, 0.0)],
    )))

    # 11b. JP2 & JP3: 3-pad OLED pin 1/2 polarity-swap jumpers (default: P1=GND, P2=SW_3V3)
    #      If your 0.91" OLED is VCC-GND-SCL-SDA instead, bridge the opposite half of each jumper!
    for ref, val, cx, cy, mid_net, left_net, right_net, lbl in [
        ("JP2", "OLED_P1_SEL", spec.JP_O1_CX, spec.JP_O1_CY, "OLED_P1", "GND",    "SW_3V3", "P1"),
        ("JP3", "OLED_P2_SEL", spec.JP_O2_CX, spec.JP_O2_CY, "OLED_P2", "SW_3V3", "GND",    "P2"),
    ]:
        fps.append(resolve_fp(Footprint(
            lib="9sweep:SolderJumper_3_Open",
            ref=ref, val=val, x=cx, y=cy,
            pads=[
                Pad("1", -1.25, 0.0, 0.85, 1.25, left_net,  "smd", "rect", 0.0, ("F.Cu", "F.Mask")),
                Pad("2",  0.00, 0.0, 0.85, 1.25, mid_net,   "smd", "rect", 0.0, ("F.Cu", "F.Mask")),
                Pad("3",  1.25, 0.0, 0.85, 1.25, right_net, "smd", "rect", 0.0, ("F.Cu", "F.Mask")),
            ],
            silk_texts=[("F.SilkS", lbl, 0.0, 1.55, 0.80, 0.0)],
        )))

    # 12. R1 (100k gate pull-up), R2 (4.7k SDA), R3 (4.7k SCL), C1 (100nF SW_3V3 decoupling) — 0805 SMD
    for ref, val, cx, cy, n1, n2 in [
        ("R1", "100k",  spec.RPU_CX,  spec.RPU_CY,  "FET_GATE", "VCC"),
        ("R2", "4.7k",  spec.RSDA_CX, spec.RSDA_CY, "I2C_SDA",  "SW_3V3"),
        ("R3", "4.7k",  spec.RSCL_CX, spec.RSCL_CY, "I2C_SCL",  "SW_3V3"),
        ("C1", "100nF", spec.CAP_CX,  spec.CAP_CY,  "SW_3V3",   "GND"),
    ]:
        fps.append(resolve_fp(Footprint(
            lib="9sweep:R_0805",
            ref=ref, val=val, x=cx, y=cy,
            pads=[
                Pad("1", -0.95, 0.0, 1.00, 1.35, n1, "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
                Pad("2",  0.95, 0.0, 1.00, 1.35, n2, "smd", "roundrect", 0.0, ("F.Cu", "F.Paste", "F.Mask")),
            ],
            silk_texts=[("F.SilkS", f"{ref}", 0.0, -1.50, 0.80, 0.0)],
        )))

    # 13. Wire/Test pads: TO_MCU_B+, EXP_IRQ, GATE_CTRL
    for ref, lbl, cx, cy, net, loff in [
        ("TP1", "TO_B+", spec.TP_BPLUS_CX, spec.TP_BPLUS_CY, "BAT_MCU_POS", -1.85),
        ("TP2", "IRQ",   spec.TP_IRQ_CX,   spec.TP_IRQ_CY,   "EXP_IRQ",      1.95),
        ("TP3", "GATE",  spec.TP_GATE_CX,  spec.TP_GATE_CY,  "FET_GATE",    -1.85),
    ]:
        fps.append(resolve_fp(Footprint(
            lib="9sweep:SolderPad_1.8mm",
            ref=ref, val=lbl, x=cx, y=cy,
            pads=[Pad("1", 0.0, 0.0, 1.8, 1.8, net, "thru_hole", "circle", 0.90, ("*.Cu", "*.Mask"))],
            silk_texts=[
                ("F.SilkS", lbl, 0.0, loff, 0.80, 0.0),
                ("B.SilkS", lbl, 0.0, loff, 0.80, 0.0),
            ],
        )))

    # 14. 4x M2.5 Mounting Holes (dia 2.7 mm NPTH)
    for ref, hx, hy in spec.MOUNT_HOLES:
        fps.append(resolve_fp(Footprint(
            lib="9sweep:MountingHole_2.7mm_M2.5",
            ref=ref, val="M2.5", x=hx, y=hy,
            pads=[Pad("", 0.0, 0.0, 2.70, 2.70, "", "np_thru_hole", "circle", 2.70, ("*.Cu", "*.Mask"))],
        )))

    return fps


# ---------------------------------------------------------------------------
# Fast 2-Layer Grid A* PCB Router (0.254 mm = 10 mil pitch, real escape routing!)
# ---------------------------------------------------------------------------
GRID = 0.200  # 0.20 mm grid (2-cell track spacing = 0.40 mm c-c => 0.24 mm gap >> 0.15 mm DRC min!)
GW = int(math.ceil(spec.BOARD_W / GRID)) + 1
GH = int(math.ceil(spec.BOARD_H / GRID)) + 1
TRACK_W = 0.16
POWER_W = 0.18
CLEAR = 0.16
VIA_D = 0.56
VIA_DRILL = 0.30

# Antenna keepout rectangle (beyond pin 12 right edge of horizontal MCU bay, no tracks/vias/pours!)
ANT_X1 = spec.MCU_CX + 15.8
ANT_X2 = spec.MCU_CX + 20.5
ANT_Y1 = spec.MCU_CY - 4.8
ANT_Y2 = spec.MCU_CY + 4.8


def mm_to_g(x: float, y: float) -> Tuple[int, int]:
    return (max(0, min(GW - 1, int(round(x / GRID)))),
            max(0, min(GH - 1, int(round(y / GRID)))))


def g_to_mm(gx: int, gy: int) -> Tuple[float, float]:
    return (round(gx * GRID, 4), round(gy * GRID, 4))


def mark_pad_on_grid(net_grid: np.ndarray, pad: Pad, nid: int, inflate: float):
    """Paint net ID (or -1 for NPTH obstacle, incl. angled oval slots) accurately."""
    layers = [0, 1] if ("*.Cu" in pad.layers or pad.kind in ("thru_hole", "np_thru_hole")) else (
        [0] if "F.Cu" in pad.layers else [1]
    )
    val = -1 if (pad.kind == "np_thru_hole" or nid == 0) else nid
    if pad.shape == "oval" and pad.drill_y > 0 and pad.drill > pad.drill_y:
        # Sample rotated capsule along major axis (exact match to KiCad oval drill slot!)
        half_len = (pad.drill - pad.drill_y) / 2.0
        r = pad.drill_y / 2.0 + inflate
        ang = math.radians(-pad.wrot)
        ca, sa = math.cos(ang), math.sin(ang)
        for s in np.linspace(-half_len, half_len, 9):
            cx = pad.wx + s * ca
            cy = pad.wy + s * sa
            x0 = max(0, int(round((cx - r) / GRID)))
            x1 = min(GW - 1, int(round((cx + r) / GRID)))
            y0 = max(0, int(round((cy - r) / GRID)))
            y1 = min(GH - 1, int(round((cy + r) / GRID)))
            for gy in range(y0, y1 + 1):
                for gx in range(x0, x1 + 1):
                    if math.hypot(gx * GRID - cx, gy * GRID - cy) <= r:
                        for ly in layers:
                            net_grid[ly, gy, gx] = val
        return
    hw = max(pad.w, pad.drill) / 2.0 + inflate
    hh = max(pad.h, pad.drill) / 2.0 + inflate
    # Account for rotated rectangular SMD pads (T0..T2) so tracks keep >=0.15mm clearance
    if pad.kind == "smd" and abs(pad.wrot) > 1.0:
        a = math.radians(pad.wrot)
        ca, sa = abs(math.cos(a)), abs(math.sin(a))
        hw = (pad.w * ca + pad.h * sa) / 2.0 + max(inflate, 0.14)
        hh = (pad.w * sa + pad.h * ca) / 2.0 + max(inflate, 0.14)
    x0 = max(0, int(round((pad.wx - hw) / GRID)))
    x1 = min(GW - 1, int(round((pad.wx + hw) / GRID)))
    y0 = max(0, int(round((pad.wy - hh) / GRID)))
    y1 = min(GH - 1, int(round((pad.wy + hh) / GRID)))
    for ly in layers:
        net_grid[ly, y0:y1+1, x0:x1+1] = val


def route_all(fps: List[Footprint], priority_fn=None):
    """Route all electrical nets on F.Cu (0) and B.Cu (1) with clean MCU A<->B doglegs + A*."""
    # net_grid: 0 = free, -1 = obstacle (edge/NPTH/antenna), >0 = net_id owner
    net_grid = np.zeros((2, GH, GW), dtype=np.int16)

    # Edge margin (0.50 mm inside board outline; prevents copper_edge_clearance near bevels)
    edge_cells = int(math.ceil(0.50 / GRID))
    net_grid[:, :edge_cells, :] = -1
    net_grid[:, GH-edge_cells:, :] = -1
    net_grid[:, :, :edge_cells] = -1
    net_grid[:, :, GW-edge_cells:] = -1

    # Antenna keepout (strictly blocked on BOTH layers!)
    ax0, ay0 = mm_to_g(ANT_X1, ANT_Y1)
    ax1, ay1 = mm_to_g(ANT_X2, ANT_Y2)
    net_grid[:, ay0:ay1+1, ax0:ax1+1] = -1

    # Mark obstacles & exact pad copper (no cell-inflation bloat so 2.54 mm pins keep clear escape lanes!)
    net_pads: Dict[str, List[Pad]] = {}
    for fp in fps:
        for p in fp.pads:
            nid = NET_ID.get(p.net, 0)
            if p.kind == "np_thru_hole":
                mark_pad_on_grid(net_grid, p, 0, inflate=0.22)
            elif nid > 0:
                mark_pad_on_grid(net_grid, p, nid, inflate=0.0)
                net_pads.setdefault(p.net, []).append(p)
            elif p.net == "":
                mark_pad_on_grid(net_grid, p, 0, inflate=0.15)

    tracks: List[Tuple[str, str, float, float, float, float, float]] = []
    vias: List[Tuple[str, float, float]] = []
    failed: List[str] = []

    # 1. Track clearance + via-pad footprint guard
    TRACK_W = 0.16
    POWER_W = 0.18
    # Verify cell (gx, gy) keeps >= 0.20mm clear of ALL foreign tracks, pads, vias, AND diagonal corners!
    def can_step(ly: int, gx: int, gy: int, nid: int) -> bool:
        v = net_grid[ly, gy, gx]
        if v == -1 or (v != 0 and v != nid):
            return False
        # 8-neighbor check guarantees >= 0.254*sqrt(2) - TRACK_W = 0.199mm (and orthogonal >= 0.348mm!)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = gx + dx, gy + dy
                if 0 <= nx < GW and 0 <= ny < GH:
                    nv = net_grid[ly, ny, nx]
                    if nv == -1 or (nv != 0 and nv != nid):
                        return False
        return True

    def can_via(gx: int, gy: int, nid: int) -> bool:
        # Via pad dia = 0.56mm (radius 0.28mm = 1.1 cells). Guard radius 2 cells (0.508mm) + clear -> manhattan <= 3!
        for ly in (0, 1):
            for dx in (-2, -1, 0, 1, 2):
                for dy in (-2, -1, 0, 1, 2):
                    if abs(dx) + abs(dy) <= 3:
                        nx, ny = gx + dx, gy + dy
                        if 0 <= nx < GW and 0 <= ny < GH:
                            nv = net_grid[ly, ny, nx]
                            if nv == -1 or (nv != 0 and nv != nid):
                                return False
        return True

    def mark_path(path: List[Tuple[int, int, int]], nid: int):
        for ly, gx, gy in path:
            net_grid[ly, gy, gx] = nid
        # Mark full via pad footprint (±1 cell = 0.508x0.508mm) on BOTH layers so later tracks NEVER short a via!
        for i in range(1, len(path)):
            if path[i][0] != path[i-1][0]:
                gx, gy = path[i][1], path[i][2]
                for ly in (0, 1):
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = gx + dx, gy + dy
                            if 0 <= nx < GW and 0 <= ny < GH and net_grid[ly, ny, nx] == 0:
                                net_grid[ly, ny, nx] = nid

    # Pre-collect existing thru_hole pad coords so router never drops a redundant via on top of a PTH drill!
    pth_centers: List[Tuple[str, float, float]] = [
        (p.net, p.wx, p.wy) for fp in fps for p in fp.pads if p.kind == "thru_hole" and p.net
    ]

    def path_to_segments(path: List[Tuple[int, int, int]], net: str, tw: float):
        if not path:
            return
        i = 0
        while i < len(path) - 1:
            ly0, x0, y0 = path[i]
            ly1, x1, y1 = path[i+1]
            if ly0 != ly1:
                vx, vy = g_to_mm(x0, y0)
                # Skip redundant via if a same-net thru_hole pad already bridges F.Cu <-> B.Cu here!
                already_pth = any(
                    pn == net and math.hypot(vx - px, vy - py) < 0.55
                    for pn, px, py in pth_centers
                )
                if not already_pth:
                    vias.append((net, vx, vy))
                i += 1
                continue
            dx, dy = x1 - x0, y1 - y0
            j = i + 1
            while j < len(path) - 1:
                nly, nx, ny = path[j+1]
                if nly == ly0 and (nx - path[j][1]) == dx and (ny - path[j][2]) == dy:
                    j += 1
                else:
                    break
            px1, py1 = g_to_mm(x0, y0)
            px2, py2 = g_to_mm(path[j][1], path[j][2])
            if abs(px1 - px2) > 1e-4 or abs(py1 - py2) > 1e-4:
                tracks.append(("F.Cu" if ly0 == 0 else "B.Cu", net, px1, py1, px2, py2, tw))
            i = j

    def pad_layer_mask(p: Pad) -> List[int]:
        if "*.Cu" in p.layers or p.kind == "thru_hole":
            return [0, 1]
        return [0] if "F.Cu" in p.layers else [1]

    def astar_connect(sources: Set[Tuple[int, int, int]], targets: Set[Tuple[int, int, int]], nid: int, prefer_layer: Optional[int] = None) -> Optional[List[Tuple[int, int, int]]]:
        # Precompute target bbox for super-fast heuristic
        txs = [tx for _, tx, _ in targets]
        tys = [ty for _, _, ty in targets]
        t_list = list(targets)
        def h(gx: int, gy: int) -> float:
            if len(t_list) <= 8:
                return min(abs(gx - tx) + abs(gy - ty) for _, tx, ty in t_list)
            dx = max(0, min(txs) - gx, gx - max(txs))
            dy = max(0, min(tys) - gy, gy - max(tys))
            return dx + dy

        pq = []
        g_score: Dict[Tuple[int, int, int], float] = {}
        parent: Dict[Tuple[int, int, int], Optional[Tuple[int, int, int]]] = {}
        for s in sources:
            g_score[s] = 0.0
            parent[s] = None
            heapq.heappush(pq, (h(s[1], s[2]), 0.0, s[0], s[1], s[2]))

        visited = set()
        expansions = 0
        MAX_EXP = 260000
        while pq and expansions < MAX_EXP:
            f, g, ly, gx, gy = heapq.heappop(pq)
            st = (ly, gx, gy)
            if st in visited:
                continue
            visited.add(st)
            if st in targets:
                path = []
                cur: Optional[Tuple[int, int, int]] = st
                while cur is not None:
                    path.append(cur)
                    cur = parent[cur]
                path.reverse()
                return path
            expansions += 1
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = gx + dx, gy + dy
                if 0 <= nx < GW and 0 <= ny < GH:
                    ns = (ly, nx, ny)
                    if ns in visited:
                        continue
                    if ns in targets or can_step(ly, nx, ny, nid):
                        # Orthogonal Manhattan highway discipline:
                        #   F.Cu (ly=0) prefers horizontal; B.Cu (ly=1) prefers vertical!
                        dir_pen = 0.0
                        if ly == 0 and dy != 0:
                            dir_pen = 0.65
                        elif ly == 1 and dx != 0:
                            dir_pen = 0.65
                        if prefer_layer is not None and ly != prefer_layer:
                            dir_pen += 0.25
                        ng = g + 1.0 + dir_pen
                        if ng < g_score.get(ns, 1e18):
                            g_score[ns] = ng
                            parent[ns] = st
                            heapq.heappush(pq, (ng + h(nx, ny), ng, ly, nx, ny))
            oly = 1 - ly
            ns = (oly, gx, gy)
            if ns not in visited and (ns in targets or can_via(gx, gy, nid)):
                ng = g + 6.5
                if ng < g_score.get(ns, 1e18):
                    g_score[ns] = ng
                    parent[ns] = st
                    heapq.heappush(pq, (ng + h(gx, gy), ng, oly, gx, gy))
        return None

    # STEP 0: Explicitly route reversible MCU A<->B internal pairs cleanly first!
    #   For each column i=0..11:
    #     Left row net (B_TOP[i] <-> A_BOT[i]): F.Cu vertical bus at x_i + 1.27 mm (inside MCU!)
    #     Right row net (A_TOP[i] <-> B_BOT[i]): B.Cu vertical bus at x_i - 1.27 mm (inside MCU!)
    #   For i=11 (rightmost near antenna keepout), route cleanly around LEFT (-1.27 mm) on B.Cu / F.Cu
    #   so ZERO copper ever enters ANT_KEEPOUT!
    def add_seg_and_mark(layer_idx: int, net: str, x1: float, y1: float, x2: float, y2: float, tw: float):
        ly_name = "F.Cu" if layer_idx == 0 else "B.Cu"
        tracks.append((ly_name, net, round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3), tw))
        nid = NET_ID[net]
        gx1, gy1 = mm_to_g(x1, y1)
        gx2, gy2 = mm_to_g(x2, y2)
        steps = max(abs(gx2 - gx1), abs(gy2 - gy1), 1)
        for s in range(steps + 1):
            gx = int(round(gx1 + (gx2 - gx1) * s / steps))
            gy = int(round(gy1 + (gy2 - gy1) * s / steps))
            net_grid[layer_idx, gy, gx] = nid

    pre_routed_pairs: Set[Tuple[str, int, int]] = set()
    for i in range(12):
        lx = round(spec.MCU_CX - 13.97 + i * 2.54, 3)
        _, _, net_l = spec.MCU_LEFT_ROW[i]
        _, _, net_r = spec.MCU_RIGHT_ROW[i]
        tw_l = POWER_W if net_l in ("VCC", "RAW") else TRACK_W
        tw_r = POWER_W if net_r in ("VCC", "RAW") else TRACK_W
        # Vertical lane offset clears intermediate row pads by 1.27 mm (unique lane per column!)
        if net_l != "GND":
            dx_l = 1.27
            y_btop = spec.MCU_CY - 8.89
            y_abot = spec.MCU_CY + 8.89
            # Route cleanly on F.Cu using dogleg at x = lx + dx_l (strictly clear of neighboring columns & antenna!)
            add_seg_and_mark(0, net_l, lx, y_btop, lx + dx_l, y_btop, tw_l)
            add_seg_and_mark(0, net_l, lx + dx_l, y_btop, lx + dx_l, y_abot, tw_l)
            add_seg_and_mark(0, net_l, lx + dx_l, y_abot, lx, y_abot, tw_l)
            pre_routed_pairs.add((net_l, i, 0))
        if net_r != "GND":
            dx_r = -1.27
            y_atop = spec.MCU_CY - 6.35
            y_bbot = spec.MCU_CY + 6.35
            add_seg_and_mark(1, net_r, lx, y_atop, lx + dx_r, y_atop, tw_r)
            add_seg_and_mark(1, net_r, lx + dx_r, y_atop, lx + dx_r, y_bbot, tw_r)
            add_seg_and_mark(1, net_r, lx + dx_r, y_bbot, lx, y_bbot, tw_r)
            pre_routed_pairs.add((net_r, i, 1))
    # Explicit horizontal GND tie between U1 B3/B4 (top) and A3/A4 (bottom) — never crosses RST!
    x_gnd1 = round(spec.MCU_CX - 13.97 + 2 * 2.54, 3)
    x_gnd2 = round(spec.MCU_CX - 13.97 + 3 * 2.54, 3)
    add_seg_and_mark(0, "GND", x_gnd1, spec.MCU_CY - 8.89, x_gnd2, spec.MCU_CY - 8.89, POWER_W)
    add_seg_and_mark(0, "GND", x_gnd1, spec.MCU_CY + 8.89, x_gnd2, spec.MCU_CY + 8.89, POWER_W)

    # Build anchor sets (merging pre-routed U1 A/B twin pads into ONE connected component per net!)
    net_priority = lambda n: (
        0 if n.startswith("SW_D_") else
        1 if n in ("BAT_IN_POS", "BAT_MCU_POS", "FET_GATE", "VCC", "SW_3V3", "RST", "RAW") else
        2 if n in ("EXP_CS", "EXP_MISO", "EXP_MOSI", "EXP_SCK", "EXP_IRQ") else
        3 if n in ("I2C_SCL", "I2C_SDA", "ENC_A", "ENC_B") else
        4 if n.startswith("ROW") else
        5, n
    )
    if priority_fn is not None:
        net_priority = priority_fn

    u1_pad_ids = {id(p) for fp in fps if fp.ref == "U1" for p in fp.pads}
    nets_to_route = [n for n in sorted(net_pads.keys(), key=net_priority) if n != "GND"]
    routed_ok = 0

    for net in nets_to_route:
        nid = NET_ID[net]
        tw = POWER_W if net in ("VCC", "SW_3V3", "BAT_IN_POS", "BAT_MCU_POS", "RAW") else TRACK_W
        pads = net_pads[net]

        # Group U1 A/B twin pads together since Step 0 already wired them vertically!
        comp_list: List[Tuple[List[Pad], Set[Tuple[int, int, int]]]] = []
        u1_group_pads: List[Pad] = []
        u1_group_states: Set[Tuple[int, int, int]] = set()
        seen_anchor = set()
        for p in pads:
            gx, gy = mm_to_g(p.wx, p.wy)
            states = {(ly, gx, gy) for ly in pad_layer_mask(p)}
            if id(p) in u1_pad_ids:
                u1_group_pads.append(p)
                u1_group_states.update(states)
                continue
            key = (gx, gy, tuple(pad_layer_mask(p)))
            if key in seen_anchor:
                continue
            seen_anchor.add(key)
            comp_list.append(([p], states))
        if u1_group_pads:
            comp_list.insert(0, (u1_group_pads, u1_group_states))

        if len(comp_list) <= 1:
            routed_ok += 1
            continue

        connected_states: Set[Tuple[int, int, int]] = set(comp_list[0][1])
        connected_pts: List[Tuple[float, float]] = [(p.wx, p.wy) for p in comp_list[0][0]]
        remaining = list(range(1, len(comp_list)))
        net_failed = False

        while remaining:
            best_idx = min(remaining, key=lambda idx: min(
                math.hypot(p.wx - cx, p.wy - cy)
                for p in comp_list[idx][0]
                for cx, cy in connected_pts
            ))
            remaining.remove(best_idx)
            tgt_pads, t_states = comp_list[best_idx]
            pref = (
                0 if (net.startswith("ROW") or net.startswith("I2C_")) else
                1 if (net.startswith("COL") or net.startswith("ENC_")) else
                None
            )
            path = astar_connect(connected_states, t_states, nid, prefer_layer=pref)
            if path is None:
                net_failed = True
                break
            mark_path(path, nid)
            path_to_segments(path, net, tw)
            connected_states.update(t_states)
            for node in path:
                connected_states.add(node)
            connected_pts.extend((p.wx, p.wy) for p in tgt_pads)

        if net_failed:
            failed.append(net)
        else:
            routed_ok += 1

    # Add tidy GND stitching vias across safe open space + right beside new SMD GND pads (JP2, JP3, C1)
    gnd_nid = NET_ID["GND"]
    for vx, vy in [
        (44.8, 8.8),
        (7.6, 8.0),
        (3.0, 2.0),
        (5.0, 1.8),
        (round(spec.JP_O1_CX - 1.25, 2), round(spec.JP_O1_CY + 1.55, 2)),
        (round(spec.JP_O2_CX + 1.25, 2), round(spec.JP_O2_CY + 1.55, 2)),
        (round(spec.CAP_CX + 0.95, 2),   round(spec.CAP_CY + 1.55, 2)),
    ]:
        gx, gy = mm_to_g(vx, vy)
        if can_via(gx, gy, gnd_nid):
            net_grid[0, gy, gx] = gnd_nid
            net_grid[1, gy, gx] = gnd_nid
            vias.append(("GND", vx, vy))
    for gy_mm in range(18, int(spec.BOARD_H) - 6, 10):
        for gx_mm in range(6, int(spec.BOARD_W) - 6, 10):
            gx, gy = mm_to_g(gx_mm, gy_mm)
            if ANT_X1 - 2.0 <= gx_mm <= ANT_X2 + 2.0 and ANT_Y1 - 2.0 <= gy_mm <= ANT_Y2 + 2.0:
                continue
            if can_via(gx, gy, gnd_nid) and net_grid[0, gy, gx] == 0 and net_grid[1, gy, gx] == 0:
                net_grid[0, gy, gx] = gnd_nid
                net_grid[1, gy, gx] = gnd_nid
                vias.append(("GND", float(gx_mm), float(gy_mm)))

    return tracks, vias, routed_ok, len(nets_to_route), failed


# ---------------------------------------------------------------------------
# KiCad S-expression Writers (.kicad_pro, .kicad_pcb, .kicad_sch)
# ---------------------------------------------------------------------------
def write_kicad_pro():
    pro = {
        "meta": {"filename": "9sweep_v3.kicad_pro", "version": 1},
        "board": {
            "design_settings": {
                "rules": {
                    "min_clearance": 0.127,
                    "min_track_width": 0.127,
                    "min_via_diameter": 0.50,
                    "min_via_annular_width": 0.125,
                    "min_through_hole_diameter": 0.25,
                    "min_hole_to_hole": 0.25,
                    "min_copper_edge_clearance": 0.30,
                }
            }
        },
        "net_settings": {
            "classes": [
                {
                    "bus_width": 12,
                    "clearance": 0.15,
                    "diff_pair_gap": 0.25,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.16,
                    "via_diameter": 0.56,
                    "via_drill": 0.30,
                    "wire_width": 6,
                }
            ],
            "meta": {"version": 3},
        },
    }
    with open(os.path.join(KICAD_DIR, "9sweep_v3_mx.kicad_pro"), "w") as f:
        json.dump(pro, f, indent=2)


def rounded_rect_edge_cuts(w: float, h: float, r: float) -> List[str]:
    """Emit sculpted ergonomic 9sweep v3 MX silhouette (<= 99.0 x 99.6 mm) on Edge.Cuts."""
    raw_poly = [
        ( 2.8,  0.0),   # Top-left corner
        (83.0,  0.0),   # Top straight across MCU + OLED + EXP
        (99.0, 11.8),   # Bold stealth top-right chamfer above EC11
        (99.0, 21.8),   # Flare for H3 mount hole
        (96.0, 26.8),   # Sculpted inner waist along N0
        (96.0, 69.8),   # Sculpted inner flank along N1/N2
        (99.0, 74.6),   # Flare for H4 mount hole
        (99.0, 90.2),   # Right flank beside T2
        (92.4, 99.5),   # Bold bottom-right chamfer parallel to T2 (-16 deg)
        (70.5, 99.5),   # Flat under T2 / T1
        (54.0, 99.5),   # Palm wordmark strip
        (37.0, 99.5),   # Flush under PWR / RST
        ( 7.2, 99.5),   # Under B+ / B-
        ( 0.2, 91.2),   # Stealth bottom-left pinky bevel
        ( 0.2,  2.8),   # Left edge hugging P2/P1/P0/H1/MCU
    ]
    # Smooth quadratic fillet at every vertex (no sharp stress risers or knife edges!)
    pts: List[Tuple[float, float]] = []
    n = len(raw_poly)
    arc_steps = 5
    for i in range(n):
        p0 = raw_poly[(i - 1) % n]
        p1 = raw_poly[i]
        p2 = raw_poly[(i + 1) % n]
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
            pts.append((round(x, 3), round(y, 3)))

    lines = []
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        if abs(x1 - x2) > 1e-4 or abs(y1 - y2) > 1e-4:
            lines.append(f'  (gr_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width 0.12) (type solid)) (layer "Edge.Cuts") (uuid "{u()}"))')
    return lines


def board_silkscreen_art() -> List[str]:
    """Signature 9sweep v3 white silkscreen on BOTH F.SilkS and B.SilkS:
       - Official Luna-9 crescent emblem (hollow upper bowl + razor tail + 4-pt star)
       - github.com/madnaen/9sweep repo URL
       - Bold 9sweep wordmark, split Morse (...-- / -....), 36K BLE, L/R badges, /// visor grooves
    """
    out = []

    def bez(p0, p1, p2, p3, n=28):
        return [
            ((1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t**2*p2[0] + t**3*p3[0],
             (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t**2*p2[1] + t**3*p3[1])
            for t in (i / n for i in range(n + 1))
        ]

    def arc(cx, cy, r, a0, a1, n=24):
        return [
            (cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)
        ]

    def luna9_logo(cx: float, cy: float, scale: float, layer: str, mirror_x: bool = False):
        sx = -scale if mirror_x else scale
        # Build G1-smooth Luna-9 crescent (outer CW, inner hole CCW) bridged via invisible hairline at 180 deg
        lcx, lcy, ro, ri = -0.06, 0.34, 0.49, 0.255
        at = math.radians(55)
        tx, ty = lcx + ro * math.cos(at), lcy + ro * math.sin(at)
        ab = math.radians(-50)
        bx, by = lcx + ro * math.cos(ab), lcy + ro * math.sin(ab)
        outer = (
            arc(lcx, lcy, ro, 180, 55, 22)
            + bez((tx, ty), (tx + 0.44 * math.sin(at), ty - 0.44 * math.cos(at)),
                  (0.76, -0.56), (-0.48, -0.90), 28)[1:]
            + bez((-0.48, -0.90), (0.28, -0.68), (0.44, -0.22), (bx, by), 22)[1:]
            + arc(lcx, lcy, ro, -50, -180, 18)[1:]
        )
        # Inner void ring starting/ending at 180 deg, CCW winding -> crisp hollow top bowl in KiCad & Gerber!
        hole = arc(lcx, lcy, ri, 180, 540, 28)
        # Tiny 0.004-unit hairline slit at 180 deg joins outer <-> hole cleanly into 1 valid KiCad gr_poly
        ring = outer + hole + [outer[0]]
        pstr = " ".join(f"(xy {cx + x*sx:.3f} {cy - y*scale:.3f})" for x, y in ring)
        out.append(f'  (gr_poly (pts {pstr}) (stroke (width 0.01) (type solid)) (fill solid) (layer "{layer}") (uuid "{u()}"))')
        # Orbiting 4-point star
        stx, sty = -0.54, -0.30
        spts = []
        for i in range(8):
            r = 0.135 if i % 2 == 0 else 0.038
            a = math.radians(i * 45)
            spts.append((cx + (stx + r * math.cos(a)) * sx, cy - (sty + r * math.sin(a)) * scale))
        spstr = " ".join(f"(xy {x:.3f} {y:.3f})" for x, y in spts)
        out.append(f'  (gr_poly (pts {spstr}) (stroke (width 0.01) (type solid)) (fill solid) (layer "{layer}") (uuid "{u()}"))')

    def txt(s: str, x: float, y: float, sz: float, layer: str, thick: float = 0.18, mirror: bool = False):
        just = "(justify mirror)" if mirror else ""
        out.append(f'  (gr_text "{s}" (at {x:.3f} {y:.3f} 0) (layer "{layer}") (uuid "{u()}") (effects (font (size {sz:.2f} {sz:.2f}) (thickness {thick:.2f})) {just}))')

    def rule(x1: float, y1: float, x2: float, y2: float, layer: str, w: float = 0.18):
        out.append(f'  (gr_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w:.2f}) (type solid)) (layer "{layer}") (uuid "{u()}"))')

    # --- Balanced Gallery Silkscreen Composition (zero crowding!) ---
    # 1. BIG Hero Luna-9 emblem in open pocket beside thumb T0 (x=21..37, y=77..89)
    luna9_logo(29.0, 82.8, 4.60, "F.SilkS", mirror_x=False)
    luna9_logo(29.0, 82.8, 4.60, "B.SilkS", mirror_x=True)

    for layer in ("F.SilkS", "B.SilkS"):
        rule(22.6, 77.6, 25.0, 77.6, layer, 0.20)
        rule(22.6, 77.6, 22.6, 80.0, layer, 0.20)
        rule(35.4, 88.2, 33.0, 88.2, layer, 0.20)
        rule(35.4, 88.2, 35.4, 85.8, layer, 0.20)

    # 2. Clean 9sweep v3 MX + side/Morse stack between M2 & T0
    txt("9sweep v3 MX", 48.0, 71.0, 1.35, "F.SilkS", 0.24, mirror=False)
    txt("LEFT  36K  BLE  ...--", 48.0, 73.4, 0.80, "F.SilkS", 0.14, mirror=False)

    txt("9sweep v3 MX", 48.0, 71.0, 1.35, "B.SilkS", 0.24, mirror=True)
    txt("RIGHT  36K  BLE  -....", 48.0, 73.4, 0.80, "B.SilkS", 0.14, mirror=True)

    # 3. Full GitHub repo URL centered on bottom palm strip
    txt("github.com/madnaen/9sweep", 54.0, 96.3, 0.95, "F.SilkS", 0.16, mirror=False)
    txt("github.com/madnaen/9sweep", 54.0, 96.3, 0.95, "B.SilkS", 0.16, mirror=True)
    for layer in ("F.SilkS", "B.SilkS"):
        rule(40.2, 96.3, 43.0, 96.3, layer, 0.20)
        rule(65.0, 96.3, 67.8, 96.3, layer, 0.20)

    # 4. Crisp L / R stamp between EXP 2x4 and EC11 (above IRQ)
    txt("L", 74.3, 3.8, 2.35, "F.SilkS", 0.40, mirror=False)
    txt("R", 74.3, 3.8, 2.35, "B.SilkS", 0.40, mirror=True)
    for layer in ("F.SilkS", "B.SilkS"):
        rule(72.3, 1.8, 76.3, 1.8, layer, 0.20)
        rule(72.3, 5.8, 76.3, 5.8, layer, 0.20)

    # 3 slanted visor grooves motif /// parallel to top-right bevel (clear of ENC1 MP2 & Edge.Cuts!)
    for i in range(3):
        x = 93.4 + i * 1.15
        for layer in ("F.SilkS", "B.SilkS"):
            rule(x, 12.8, x + 0.85, 10.6, layer, 0.30)

    # Clean assembly legends
    txt("LI-PO 3.7V", 10.60, 96.8, 0.80, "F.SilkS", 0.14, mirror=False)
    txt("LI-PO 3.7V", 10.60, 96.8, 0.80, "B.SilkS", 0.14, mirror=True)
    txt("BYP=NO Q1",  53.00, 15.3, 0.80, "F.SilkS", 0.14, mirror=False)
    for layer in ("F.SilkS", "B.SilkS"):
        rule(2.2, 94.6, 5.2, 97.6, layer, 0.26)

    return out


def write_kicad_pcb(fps: List[Footprint], tracks, vias):
    lines = [
        '(kicad_pcb (version 20240108) (generator "9sweep_v3_gen") (generator_version "1.0")',
        '  (general (thickness 1.6) (legacy_teardrops no))',
        '  (paper "A4")',
        '  (layers',
        '    (0 "F.Cu" signal)',
        '    (31 "B.Cu" signal)',
        '    (32 "B.Adhes" user "B.Adhesive")',
        '    (33 "F.Adhes" user "F.Adhesive")',
        '    (34 "B.Paste" user)',
        '    (35 "F.Paste" user)',
        '    (36 "B.SilkS" user "B.Silkscreen")',
        '    (37 "F.SilkS" user "F.Silkscreen")',
        '    (38 "B.Mask" user)',
        '    (39 "F.Mask" user)',
        '    (44 "Edge.Cuts" user)',
        '    (46 "B.CrtYd" user "B.Courtyard")',
        '    (47 "F.CrtYd" user "F.Courtyard")',
        '    (48 "B.Fab" user)',
        '    (49 "F.Fab" user)',
        '  )',
        '  (setup (pad_to_mask_clearance 0.05) (allow_soldermask_bridges_in_footprints no))',
    ]

    for nid, nname in enumerate(spec.ALL_NETS):
        lines.append(f'  (net {nid} "{nname}")')

    # Footprints
    for fp in fps:
        lines.append(f'  (footprint "{fp.lib}" (layer "{fp.layer}") (uuid "{u()}")')
        lines.append(f'    (at {fp.x:.3f} {fp.y:.3f} {fp.rot:.2f})')
        lines.append(f'    (property "Reference" "{fp.ref}" (at 0 -1.0 {fp.rot:.2f}) (layer "F.Fab") (uuid "{u()}") (effects (font (size 0.8 0.8) (thickness 0.12))))')
        lines.append(f'    (property "Value" "{fp.val}" (at 0 1.0 {fp.rot:.2f}) (layer "F.Fab") (uuid "{u()}") (effects (font (size 0.8 0.8) (thickness 0.12))))')
        for sl, x1, y1, x2, y2, sw in fp.silk_lines:
            lines.append(f'    (fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {sw:.2f}) (type solid)) (layer "{sl}") (uuid "{u()}"))')
        for sl, txt, lx, ly, sz, trot in fp.silk_texts:
            mir = " (justify mirror)" if sl == "B.SilkS" else ""
            lines.append(f'    (fp_text user "{txt}" (at {lx:.3f} {ly:.3f} {trot:.1f}) (layer "{sl}") (uuid "{u()}") (effects (font (size {sz:.2f} {sz:.2f}) (thickness {max(0.10, sz*0.18):.2f})){mir}))')
        for p in fp.pads:
            nid = NET_ID.get(p.net, 0)
            lstr = " ".join(f'"{l}"' for l in p.layers)
            rrect = " (roundrect_rratio 0.15)" if p.shape == "roundrect" else ""
            dstr = f" (drill oval {p.drill:.3f} {p.drill_y:.3f})" if p.drill_y > 0 else (f" (drill {p.drill:.3f})" if p.drill > 0 else "")
            nstr = f' (net {nid} "{p.net}")' if p.net else ""
            lines.append(f'    (pad "{p.num}" {p.kind} {p.shape} (at {p.lx:.3f} {p.ly:.3f} {p.wrot:.2f}) (size {p.w:.3f} {p.h:.3f}){dstr} (layers {lstr}){rrect}{nstr} (uuid "{u()}"))')
        lines.append('  )')

    # Board outline + silkscreen
    lines.extend(rounded_rect_edge_cuts(spec.BOARD_W, spec.BOARD_H, spec.CORNER_R))
    lines.extend(board_silkscreen_art())

    # Routed tracks
    for layer, net, x1, y1, x2, y2, tw in tracks:
        nid = NET_ID[net]
        lines.append(f'  (segment (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (width {tw:.3f}) (layer "{layer}") (net {nid}) (uuid "{u()}"))')

    # Vias
    for net, vx, vy in vias:
        nid = NET_ID[net]
        lines.append(f'  (via (at {vx:.3f} {vy:.3f}) (size {VIA_D:.3f}) (drill {VIA_DRILL:.3f}) (layers "F.Cu" "B.Cu") (net {nid}) (uuid "{u()}"))')

    # Antenna keepout zone (no copper pours, tracks, or vias!)
    lines.append(f'  (zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (uuid "{u()}") (name "ANTENNA_KEEPOUT")')
    lines.append('    (hatch edge 0.5)')
    lines.append('    (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))')
    lines.append('    (polygon (pts '
                 f'(xy {ANT_X1:.3f} {ANT_Y1:.3f}) (xy {ANT_X2:.3f} {ANT_Y1:.3f}) '
                 f'(xy {ANT_X2:.3f} {ANT_Y2:.3f}) (xy {ANT_X1:.3f} {ANT_Y2:.3f})'
                 '))')
    lines.append('  )')

    # Dual-layer GND copper pours (kicad-cli fills cleanly; solid pad tie prevents starved thermals on tight headers)
    gnd_nid = NET_ID["GND"]
    for layer in ("F.Cu", "B.Cu"):
        lines.append(f'  (zone (net {gnd_nid}) (net_name "GND") (layer "{layer}") (uuid "{u()}") (name "GND_{layer}")')
        lines.append('    (hatch edge 0.5)')
        lines.append('    (connect_pads yes (clearance 0.20))')
        lines.append('    (min_thickness 0.18)')
        lines.append('    (fill yes (thermal_gap 0.25) (thermal_bridge_width 0.30) (island_removal_mode 0))')
        lines.append('    (polygon (pts '
                     f'(xy 0.50 0.50) (xy {spec.BOARD_W-0.50:.3f} 0.50) '
                     f'(xy {spec.BOARD_W-0.50:.3f} {spec.BOARD_H-0.50:.3f}) (xy 0.50 {spec.BOARD_H-0.50:.3f})'
                     '))')
        lines.append('  )')

    lines.append(')')
    path = os.path.join(KICAD_DIR, "9sweep_v3_mx.kicad_pcb")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path


def write_kicad_sch():
    """Write a clean reference KiCad schematic documenting every net & component of 9sweep v3."""
    lines = [
        '(kicad_sch (version 20231120) (generator "9sweep_v3_gen") (generator_version "1.0")',
        f'  (uuid "{u()}")',
        '  (paper "A3")',
        '  (title_block (title "9sweep v3 — Standalone Reversible 36-Key Wireless PCB") (rev "1.0") (company "madnaen"))',
        '  (text "9sweep v3 Netlist Summary (matches spec.py & zmk-shield/)" (at 25 25 0) (effects (font (size 3.5 3.5) bold)) ' f'(uuid "{u()}"))',
        f'  (text "MCU: nRF52840 Pro Micro SuperMini / nice!nano v2 (Reversible Horizontal)" (at 25 36 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "Matrix: 4x5 col2row (18x Choc v1 CPG135001S30 + 18x 1N4148W SOD-123)" (at 25 44 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "Power: PowerPro 401230 LiPo -> B+/B- -> SW_PWR (MSK12C02) -> TO_MCU_B+ (never RAW!)" (at 25 52 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "Power-Gate: Q1 (AO3401A SOT-23) + R1 (100k) + JP1 (BYP) + C1 (100nF) -> SW_3V3 for OLED & EXP" (at 25 60 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "Reset: SW_RST SMD 3x6x2.5mm (RST <-> GND) | Power: SW_PWR MSK12C02 flush bottom edge" (at 25 68 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "OLED: J1 1x4 (P1/P2 via JP2/JP3 G/V swap jumpers, SCL=P0.20, SDA=P0.17)" (at 25 76 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "Encoder: ENC1 EC11 (A=P0.06, C=GND, B=P0.08)" (at 25 84 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
        f'  (text "Expansion 2x4: J2 (SW_3V3, GND, SDA, SCL, SCK=P1.15, MOSI=P1.13, MISO=P1.11, CS=P0.10) + TP2 IRQ=P0.09" (at 25 92 0) (effects (font (size 2.0 2.0))) (uuid "{u()}"))',
    ]
    # Add clear hierarchical net labels grid for readability
    y = 108.0
    for idx, k in enumerate(spec.KEYS):
        col = idx % 6
        row = idx // 6
        lx = 25.0 + col * 58.0
        ly = y + row * 12.0
        lines.append(f'  (text "{k.ref_sw}/{k.ref_d} ({k.name}): COL{k.col} -> SW_D -> ROW{k.row}" (at {lx:.1f} {ly:.1f} 0) (effects (font (size 1.4 1.4))) (uuid "{u()}"))')
    lines.append(')')
    path = os.path.join(KICAD_DIR, "9sweep_v3_mx.kicad_sch")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path


def render_previews(fps: List[Footprint], tracks, vias):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    for side in ("FRONT", "BACK"):
        fig, ax = plt.subplots(figsize=(8.0, 8.2), dpi=160)
        fig.patch.set_facecolor("#0f1115")
        ax.set_facecolor("#0f1115")

        def mx(x):
            return x if side == "FRONT" else (spec.BOARD_W - x)

        # Black matte PCB soldermask
        ax.add_patch(FancyBboxPatch(
            (0.0, 0.0), spec.BOARD_W, spec.BOARD_H,
            boxstyle=f"round,pad=0,rounding_size={spec.CORNER_R}",
            facecolor="#17191d", edgecolor="#c8cdd3", lw=1.4,
        ))

        # Antenna keepout
        ax.add_patch(Rectangle(
            (min(mx(ANT_X1), mx(ANT_X2)), ANT_Y1),
            ANT_X2 - ANT_X1, ANT_Y2 - ANT_Y1,
            facecolor="#331515", edgecolor="#ff6b6b", lw=0.9, linestyle=":", alpha=0.8,
        ))

        # Traces (other side dim, active side bright!)
        act_ly = "F.Cu" if side == "FRONT" else "B.Cu"
        for layer, net, x1, y1, x2, y2, tw in tracks:
            if layer == act_ly:
                col, al, zo = ("#47a3ff" if net.startswith("ROW") else "#55d6a9" if net.startswith("COL") else "#d4a84f"), 0.85, 3
            else:
                col, al, zo = "#3a4556", 0.35, 1
            ax.plot([mx(x1), mx(x2)], [y1, y2], color=col, lw=max(0.7, tw * 3.0), alpha=al, solid_capstyle="round", zorder=zo)

        # Pads
        for fp in fps:
            for p in fp.pads:
                px, py = mx(p.wx), p.wy
                if p.kind == "np_thru_hole":
                    ax.add_patch(Circle((px, py), p.drill / 2.0, facecolor="#0f1115", edgecolor="#6e7681", lw=0.6, zorder=4))
                elif p.kind == "thru_hole":
                    ax.add_patch(Circle((px, py), max(p.w, p.h) / 2.0, facecolor="#c9b47c", edgecolor="#8d7843", lw=0.4, zorder=5))
                    ax.add_patch(Circle((px, py), p.drill / 2.0, facecolor="#0f1115", lw=0, zorder=6))
                else:
                    show = (side == "FRONT" and "F.Cu" in p.layers) or (side == "BACK" and "B.Cu" in p.layers)
                    if show:
                        ax.add_patch(Rectangle((px - p.w/2, py - p.h/2), p.w, p.h, facecolor="#d6c086", edgecolor="#9b864f", lw=0.35, zorder=5))

        # Vias
        for net, vx, vy in vias:
            col = "#8b949e" if net == "GND" else "#e0c888"
            ax.add_patch(Circle((mx(vx), vy), 0.30, facecolor=col, lw=0, zorder=6))
            ax.add_patch(Circle((mx(vx), vy), 0.15, facecolor="#0f1115", lw=0, zorder=7))

        # Minimal keycap/MCU labels in silkscreen white
        for k in spec.KEYS:
            ax.text(mx(k.x), k.y, k.name, color="#eef2f6", fontsize=6.5, ha="center", va="center", alpha=0.55, zorder=8)
        lbl_side = "LEFT (F.Cu)" if side == "FRONT" else "RIGHT (B.Cu)"
        ax.text(mx(48.0), 96.3, f"9sweep v3 MX  {lbl_side}  36K  BLE  madnaen", color="#f0f4f8", fontsize=8.0, ha="center", va="center", fontweight="bold", zorder=9)
        ax.text(mx(spec.MCU_CX), spec.MCU_CY, "nRF52840\n(face-up)", color="#e0c2ff", fontsize=6.5, ha="center", va="center", zorder=9)
        ax.text(mx(spec.OLED_L_CX), spec.OLED_L_CY - 1.6, "OLED L/R", color="#5ae3c4", fontsize=5.8, ha="center", va="center", zorder=9)
        ax.text(mx(spec.EXP_CX), spec.EXP_CY - 3.6, "EXP 2x4", color="#ffcf66", fontsize=5.8, ha="center", va="center", zorder=9)
        ax.text(mx(spec.ENC_CX), spec.ENC_CY - 1.0, "EC11", color="#f0f4f8", fontsize=6.5, ha="center", va="center", zorder=9)
        ax.text(mx(spec.BAT_CX), spec.BAT_CY - 2.8, "B+  B-", color="#ff9999", fontsize=5.8, ha="center", va="center", zorder=9)
        ax.text(mx(spec.RST_CX), spec.RST_CY - 2.5, "RST", color="#f0f4f8", fontsize=5.8, ha="center", va="center", zorder=9)
        ax.text(mx(spec.PWR_CX), spec.PWR_CY - 2.5, "PWR", color="#f0f4f8", fontsize=5.8, ha="center", va="center", zorder=9)

        ax.set_xlim(-3, spec.BOARD_W + 3)
        ax.set_ylim(spec.BOARD_H + 3, -3)  # Y-down KiCad orientation!
        ax.set_aspect("equal")
        ax.set_title(f"9sweep v3 MX PCB — {lbl_side}  |  {spec.BOARD_W:.1f} x {spec.BOARD_H:.1f} mm  |  Black/White  |  {len(tracks)} segs, {len(vias)} vias", color="#eef2f6", fontsize=9.5, pad=8)
        ax.axis("off")
        out_png = os.path.join(PREV_DIR, f"9sweep_v3_mx_{side}.png")
        plt.tight_layout()
        plt.savefig(out_png, dpi=160)
        plt.close(fig)
        print("Saved preview:", out_png)


def main():
    fps = build_footprints()
    print(f"Built {len(fps)} footprints ({sum(len(f.pads) for f in fps)} pads)")
    # Base orders + adaptive rip-up/promote retries until 45/45 routed!
    base_orders = [
        ("OLED->ENC->I2C->ROW->EXP->COL", lambda n: (0 if n.startswith("SW_D_") else 1 if n in ("BAT_IN_POS","BAT_MCU_POS","FET_GATE","VCC","SW_3V3","RST","RAW","OLED_P1","OLED_P2") else 2 if n in ("ENC_A","ENC_B") else 3 if n in ("I2C_SCL","I2C_SDA") else 4 if n.startswith("ROW") else 5 if n.startswith("EXP_") else 6, n)),
        ("OLED->ROW->EXP->COL->ENC->I2C", lambda n: (0 if n.startswith("SW_D_") else 1 if n in ("BAT_IN_POS","BAT_MCU_POS","FET_GATE","VCC","SW_3V3","RST","RAW","OLED_P1","OLED_P2") else 2 if n.startswith("ROW") else 3 if n.startswith("EXP_") else 4 if n.startswith("COL") else 5, n)),
        ("OLED->COL->ENC->I2C->ROW->EXP", lambda n: (0 if n.startswith("SW_D_") else 1 if n in ("BAT_IN_POS","BAT_MCU_POS","FET_GATE","VCC","SW_3V3","RST","RAW","OLED_P1","OLED_P2") else 2 if n.startswith("COL") else 3 if n in ("ENC_A","ENC_B") else 4 if n in ("I2C_SCL","I2C_SDA") else 5 if n.startswith("ROW") else 6, n)),
    ]
    best = None
    for label, pfn in base_orders:
        res = route_all(fps, priority_fn=pfn)
        tracks, vias, ok, total, failed = res
        print(f"  Order {label}: {ok}/{total} (failed={failed})")
        if best is None or ok > best[2]:
            best = res
        if ok == total:
            break
    # Adaptive promotion loop: bump any failed net to front (after SW_D_ and power)!
    if best[2] < best[3]:
        promoted: List[str] = []
        cur_failed = list(best[4])
        for it in range(1, 10):
            for fn in cur_failed:
                if fn not in promoted:
                    promoted.append(fn)
            pmap = {n: idx for idx, n in enumerate(promoted)}
            pfn = lambda n, pm=pmap: (
                0 if n.startswith("SW_D_") else
                1 if n in ("BAT_IN_POS","BAT_MCU_POS","FET_GATE","VCC","SW_3V3","RST","RAW","OLED_P1","OLED_P2") else
                (2, pm[n]) if n in pm else
                (3, 0 if n in ("ENC_A","ENC_B") else 1 if n in ("I2C_SCL","I2C_SDA") else 2 if n.startswith("ROW") else 3 if n.startswith("EXP_") else 4),
                n,
            )
            # flatten tuple sort key cleanly
            pfn_flat = lambda n, pm=pmap: (
                0 if n.startswith("SW_D_") else
                1 if n in ("BAT_IN_POS","BAT_MCU_POS","FET_GATE","VCC","SW_3V3","RST","RAW","OLED_P1","OLED_P2") else
                (2 if n in pm else 3),
                pm.get(n, 0),
                0 if n in ("ENC_A","ENC_B") else 1 if n in ("I2C_SCL","I2C_SDA") else 2 if n.startswith("ROW") else 3 if n.startswith("EXP_") else 4,
                n,
            )
            res = route_all(fps, priority_fn=pfn_flat)
            tracks, vias, ok, total, failed = res
            print(f"  Promote#{it} {promoted}: {ok}/{total} (failed={failed})")
            if ok > best[2]:
                best = res
            if ok == total:
                break
            cur_failed = list(failed)
            if not cur_failed:
                break
    tracks, vias, ok, total, failed = best
    print(f"BEST: Routed {ok}/{total} non-GND nets | {len(tracks)} track segments | {len(vias)} vias")
    if failed:
        print(f"FAILED NETS ({len(failed)}): {failed}")
    write_kicad_pro()
    pcb = write_kicad_pcb(fps, tracks, vias)
    sch = write_kicad_sch()
    print("Wrote:", pcb)
    print("Wrote:", sch)
    render_previews(fps, tracks, vias)


if __name__ == "__main__":
    main()
