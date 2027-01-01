"""
9sweep v3 MX — Standalone Reversible 36-Key Wireless Split Keyboard PCB Spec.
Supports:
  - Outemu Low-Profile (MX-compatible 3-pin, e.g. Dustproof Brown/Red/Blue)
  - ALL standard Cherry MX / Outemu / Gateron / Akko 3-pin & 5-pin switches
  - Reversible Kailh / Outemu MX hotswap sockets (CPG151101S11 footprint)
  - Standard 19.05 x 19.05 mm (1u) pitch for universal MX keycaps

Pinout is 100% identical to hardware/9sweep-pcb-v3 (Choc v1), so the exact same
ZMK firmware (`9sweep_v3_left` / `9sweep_v3_right`) works on BOTH PCBs!

Board envelope strictly <= 100.0 x 100.0 mm for minimum JLCPCB pricing.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple

# ---------------------------------------------------------------------------
# Board envelope (strictly <= 100.0 x 100.0 mm)
# ---------------------------------------------------------------------------
BOARD_NAME = "9sweep v3 MX"
BOARD_REV = "rev1.0"
KEYCAP_W = 18.0  # Standard MX 1u keycap base width (mm)
KEYCAP_H = 18.0  # Standard MX 1u keycap base height (mm)

# Raw design coordinates (Y-up mathematically, converted to KiCad Y-down via to_kicad)
# Standard MX 1u pitch: 19.05 x 19.05 mm => 1.05 mm gap between adjacent finger keys
_PX = 19.05
_PY = 19.05
_COL_STAGGER = [
    ("P", 0.0,      12.0),  # Pinky (drops cleanly so MCU fits above P0/R0)
    ("R", _PX,       7.8),  # Ring (gives 3.2mm below MCU + 2.5mm highway above MCU!)
    ("M", 2 * _PX,   0.0),  # Middle (highest)
    ("I", 3 * _PX,   2.5),  # Index
    ("N", 4 * _PX,   4.5),  # Inner
]

# Raw bbox:
#   Keycaps X: [-9.00 .. +88.80]
#   Board X:   [-9.80 .. +89.40] -> 99.20 mm
#   Board Y_up:[-57.00 .. +42.60] -> 99.60 mm
RAW_XMIN = -9.80
RAW_YMAX = 42.60
BOARD_W = 99.20
BOARD_H = 99.60
CORNER_R = 3.50


def to_kicad(rx: float, ry_up: float) -> Tuple[float, float]:
    """Convert design Y-up coords to KiCad Y-down board coords inside [0..BOARD_W, 0..BOARD_H]."""
    return (round(rx - RAW_XMIN, 3), round(RAW_YMAX - ry_up, 3))


# ---------------------------------------------------------------------------
# Key switch definitions (36-key total = 18 per half, 4 rows x 5 cols matrix)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class KeyDef:
    name: str
    ref_sw: str
    ref_d: str
    x: float
    y: float
    rot_deg: float  # KiCad CCW rotation
    row: int
    col: int


KEYS: List[KeyDef] = []
_sw_idx = 1
for _c_idx, (_cname, _rx, _stag) in enumerate(_COL_STAGGER):
    for _r_idx, _ry in enumerate([_PY, 0.0, -_PY]):
        kx, ky = to_kicad(_rx, _ry - _stag)
        KEYS.append(KeyDef(
            name=f"{_cname}{_r_idx}",
            ref_sw=f"SW{_sw_idx}",
            ref_d=f"D{_sw_idx}",
            x=kx, y=ky, rot_deg=0.0,
            row=_r_idx, col=_c_idx,
        ))
        _sw_idx += 1

_THUMBS = [
    ("T0", 38.2, -39.9,  -2.0, 3, 2),
    ("T1", 57.9, -41.9,  -9.0, 3, 3),
    ("T2", 77.5, -45.2, -16.0, 3, 4),
]
for _tname, _rx, _ry, _deg, _row, _col in _THUMBS:
    kx, ky = to_kicad(_rx, _ry)
    KEYS.append(KeyDef(
        name=_tname,
        ref_sw=f"SW{_sw_idx}",
        ref_d=f"D{_sw_idx}",
        x=kx, y=ky, rot_deg=_deg,
        row=_row, col=_col,
    ))
    _sw_idx += 1

# ---------------------------------------------------------------------------
# Major module centers (KiCad coords, verified inside [0..99.2, 0..99.6])
# ---------------------------------------------------------------------------
MCU_CX, MCU_CY       = to_kicad(9.6, 30.4)      # MCU_CY=12.20 matches Choc v3 -> open top escape highway!
OLED_CX, OLED_CY     = to_kicad(38.0, 37.35)    # Dual reversible OLED 0.91" center
OLED_L_CX, OLED_L_CY = to_kicad(38.0, 39.89)    # J1L: LEFT half OLED row (y=2.71)
OLED_R_CX, OLED_R_CY = to_kicad(38.0, 37.35)    # J1R: RIGHT half OLED row (y=5.25)
EXP_CX, EXP_CY       = to_kicad(55.5, 34.15)    # 2x4 Stage-2 expansion header
ENC_CX, ENC_CY       = to_kicad(76.0, 31.2)     # EC11 rotary encoder
BAT_CX, BAT_CY       = to_kicad(0.8, -50.2)     # B+ / B- LiPo solder pads
RST_CX, RST_CY       = to_kicad(12.2, -50.2)    # SMD 3x6x2.5mm 2-pin reset switch
PWR_CX, PWR_CY       = to_kicad(21.6, -55.25)   # MSK12C02-HB2.0 flush bottom edge (y=97.85)

# Support SMD parts tucked cleanly in top margin (y = 8..14.0 mm, above M0 cap top = 14.55 mm!)
FET_CX, FET_CY       = to_kicad(37.0, 30.8)     # Q1: AO3401A SOT-23 P-MOSFET
JP_BYP_CX, JP_BYP_CY = to_kicad(43.2, 30.8)     # JP1: bypass jumper across Q1 S-D
RPU_CX, RPU_CY       = to_kicad(49.5, 29.8)     # R1: 100k gate pull-up (0805)
RSDA_CX, RSDA_CY     = to_kicad(32.6, 33.6)     # R2: 4.7k I2C SDA pull-up (0805, clear of ANT keepout)
RSCL_CX, RSCL_CY     = to_kicad(32.6, 30.9)     # R3: 4.7k I2C SCL pull-up (0805, clear of ANT keepout)
CAP_CX, CAP_CY       = to_kicad(49.5, 32.6)     # C1: 100nF 0805 decoupling on SW_3V3
JP_O1_CX, JP_O1_CY   = to_kicad(37.3, 34.4)     # JP2: OLED pin 1 select (GND <-> SW_3V3)
JP_O2_CX, JP_O2_CY   = to_kicad(43.2, 34.4)     # JP3: OLED pin 2 select (SW_3V3 <-> GND)
TP_IRQ_CX, TP_IRQ_CY = to_kicad(64.5, 34.4)     # Pad for EXP_IRQ (P0.09)
TP_GATE_CX, TP_GATE_CY = to_kicad(46.5, 36.85)  # GATE_CTRL pad (clear of J1R & EXP)
TP_BPLUS_CX, TP_BPLUS_CY = to_kicad(-0.8, 16.5) # TO_MCU_B+ solder pad below MCU bay

# 4x M2.5 mounting holes (dia 2.7 mm drill, 4.4 mm boss keepout)
MOUNT_HOLES: List[Tuple[str, float, float]] = [
    ("H1", *to_kicad(-6.6,  16.5)),  # Outer upper-left below MCU
    ("H2", *to_kicad(-6.6, -48.5)),  # Outer bottom-left corner
    ("H3", *to_kicad(85.8,  25.5)),  # Inner upper-right below ENC
    ("H4", *to_kicad(85.8, -32.8)),  # Inner mid-right below N2
]

# ---------------------------------------------------------------------------
# Identical pin mapping to 9sweep v3 (Choc v1) — shared ZMK firmware!
# ---------------------------------------------------------------------------
MCU_LEFT_ROW: List[Tuple[int, str, str]] = [
    (1,  "D1/006", "ENC_A"),
    (2,  "D0/008", "ENC_B"),
    (3,  "GND",    "GND"),
    (4,  "GND",    "GND"),
    (5,  "D2/017", "I2C_SDA"),
    (6,  "D3/020", "I2C_SCL"),
    (7,  "D4/022", "ROW0"),
    (8,  "D5/024", "ROW1"),
    (9,  "D6/100", "ROW2"),
    (10, "D7/011", "ROW3"),
    (11, "D8/104", "COL0"),
    (12, "D9/106", "COL1"),
]

MCU_RIGHT_ROW: List[Tuple[int, str, str]] = [
    (24, "RAW",    "RAW"),
    (23, "GND",    "GND"),
    (22, "RST",    "RST"),
    (21, "VCC",    "VCC"),
    (20, "D21/031","COL2"),
    (19, "D20/029","COL3"),
    (18, "D19/002","COL4"),
    (17, "D18/115","EXP_SCK"),
    (16, "D15/113","EXP_MOSI"),
    (15, "D14/111","EXP_MISO"),
    (14, "D16/010","EXP_CS"),
    (13, "D10/009","EXP_IRQ"),
]

EXP_PINS: List[Tuple[int, str]] = [
    (1, "SW_3V3"),
    (2, "GND"),
    (3, "I2C_SDA"),
    (4, "I2C_SCL"),
    (5, "EXP_SCK"),
    (6, "EXP_MOSI"),
    (7, "EXP_MISO"),
    (8, "EXP_CS"),
]

OLED_PINS: List[Tuple[int, str]] = [
    (1, "OLED_P1"),
    (2, "OLED_P2"),
    (3, "I2C_SCL"),
    (4, "I2C_SDA"),
]

ALL_NETS: List[str] = [
    "",
    "GND",
    "VCC",
    "SW_3V3",
    "RAW",
    "RST",
    "BAT_IN_POS",
    "BAT_MCU_POS",
    "FET_GATE",
    "OLED_P1",
    "OLED_P2",
    "I2C_SDA",
    "I2C_SCL",
    "ENC_A",
    "ENC_B",
    "EXP_SCK",
    "EXP_MOSI",
    "EXP_MISO",
    "EXP_CS",
    "EXP_IRQ",
    "ROW0", "ROW1", "ROW2", "ROW3",
    "COL0", "COL1", "COL2", "COL3", "COL4",
] + [f"SW_D_{k.ref_sw}" for k in KEYS]
