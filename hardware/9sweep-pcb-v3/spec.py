"""
9sweep v3 — Standalone Reversible 36-Key Wireless Split Keyboard PCB Spec.
Single source of truth for geometry, pinout, netlist, and mechanical checks.

All coordinates are in millimeters (mm), KiCad PCB convention:
  +X = right (inner/thumb direction on LEFT half)
  +Y = down  (toward palm/bottom edge on LEFT half)
Origin (0, 0) is placed at the top-left corner of the PCB bounding box
so the entire board lies neatly inside [0..W, 0..H] with W <= 100.0, H <= 100.0.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple

# ---------------------------------------------------------------------------
# Board envelope (strictly <= 100.0 x 100.0 mm)
# ---------------------------------------------------------------------------
BOARD_NAME = "9sweep v3"
BOARD_REV = "rev1.0"
KEYCAP_W = 17.5  # Kailh Choc v1 standard keycap width (mm)
KEYCAP_H = 16.5  # Kailh Choc v1 standard keycap height (mm)

# Raw design coordinates (Y-up mathematically, converted to KiCad Y-down via transform)
# Pitch: 18.0 x 17.0 mm => 0.50 mm nominal gap between adjacent Choc keycaps
_PX = 18.0
_PY = 17.0
_COL_STAGGER = [
    ("P", 0.0,      15.5),  # Pinky (natural drop)
    ("R", _PX,       7.5),  # Ring
    ("M", 2 * _PX,   0.0),  # Middle (highest)
    ("I", 3 * _PX,   4.0),  # Index
    ("N", 4 * _PX,   7.5),  # Inner
]

# Raw bbox from verified solver:
#   X: [-10.25 .. 86.27] -> W = 96.52 mm
#   Y_up: [-59.45 .. 39.20] -> H = 98.65 mm
# Shift so KiCad origin (0, 0) is top-left corner with comfortable rounded board.
RAW_XMIN = -10.25
RAW_YMAX = 39.20
BOARD_W = 97.00
BOARD_H = 99.90
CORNER_R = 4.00

def to_kicad(rx: float, ry_up: float) -> Tuple[float, float]:
    """Convert design Y-up coords to KiCad Y-down board coords inside [0..BOARD_W, 0..BOARD_H]."""
    return (round(rx - RAW_XMIN + 0.24, 3), round(RAW_YMAX - ry_up + 1.05, 3))

# ---------------------------------------------------------------------------
# Key switch definitions (36-key total = 18 per half, 4 rows x 5 cols matrix)
# Matrix coordinates: (row, col)
#   row 0 = top finger row   (P0..N0)
#   row 1 = home finger row  (P1..N1)
#   row 2 = bottom finger row(P2..N2)
#   row 3 = thumb row        (T0=col2, T1=col3, T2=col4)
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
    ("T0", 36.0, -41.5, -2.0,  3, 2),
    ("T1", 55.1, -43.2, -9.0,  3, 3),
    ("T2", 73.9, -47.4, -18.0, 3, 4),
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
# Major module centers (KiCad coords, verified >= 0.50 mm keycap clearance)
# ---------------------------------------------------------------------------
MCU_CX, MCU_CY   = to_kicad(8.0, 28.0)     # Reversible double-row Pro Micro (horizontal, USB-C points LEFT)
OLED_CX, OLED_CY = to_kicad(36.5, 35.0)    # 1x4 I2C OLED center (J1R on y=5.25, J1L on y=2.71)
OLED_L_CX, OLED_L_CY = to_kicad(36.5, 37.54) # J1L: LEFT half OLED row (F.Cu face-up: P1, P2, SCL, SDA)
OLED_R_CX, OLED_R_CY = to_kicad(36.5, 35.00) # J1R: RIGHT half OLED row (B.Cu face-up: P1, P2, SCL, SDA)
EXP_CX, EXP_CY   = to_kicad(53.5, 31.8)    # 2x4 Stage-2 expansion header (I2C + SPI + SW_3V3 + GND)
ENC_CX, ENC_CY   = to_kicad(72.5, 29.0)    # EC11 / universal 3-pin rotary encoder + 2-pin push
BAT_CX, BAT_CY   = to_kicad(1.0, -50.5)    # B+ / B- LiPo solder pads
RST_CX, RST_CY   = to_kicad(12.2, -50.5)   # SMD 3x6x2.5mm 2-pin reset switch
PWR_CX, PWR_CY   = to_kicad(21.2, -56.4)   # MSK12C02-HB2.0 flush to bottom edge (actuator sticks OUT +Y!)
# Support SMD parts tucked cleanly in top margin (verified >= 0.50 mm clearance!)
FET_CX, FET_CY   = to_kicad(35.5, 28.4)    # Q1: AO3401A SOT-23 P-MOSFET power gate
JP_BYP_CX, JP_BYP_CY = to_kicad(41.5, 28.4)# JP1: bypass solder jumper across Q1 S-D
RPU_CX, RPU_CY   = to_kicad(48.0, 24.4)    # R1: 100k gate pull-up (0805)
RSDA_CX, RSDA_CY = to_kicad(30.4, 31.2)    # R2: 4.7k I2C SDA pull-up (0805, clear of OLED & antenna!)
RSCL_CX, RSCL_CY = to_kicad(30.4, 28.4)    # R3: 4.7k I2C SCL pull-up (0805, clear of OLED & antenna!)
CAP_CX, CAP_CY   = to_kicad(48.0, 27.1)    # C1: 100nF 0805 decoupling cap on SW_3V3 (optional, helps Stage-2!)
JP_O1_CX, JP_O1_CY = to_kicad(35.8, 32.0)  # JP2: OLED pin 1 select (GND <-> SW_3V3)
JP_O2_CX, JP_O2_CY = to_kicad(41.5, 32.0)  # JP3: OLED pin 2 select (SW_3V3 <-> GND)
TP_IRQ_CX, TP_IRQ_CY = to_kicad(62.0, 32.0)# Pad for EXP_IRQ (P0.09)
TP_GATE_CX, TP_GATE_CY = to_kicad(44.8, 34.5) # GATE_CTRL pad (tie to GND or P1.01)
TP_BPLUS_CX, TP_BPLUS_CY = to_kicad(-0.8, 13.5) # TO_MCU_B+ solder pad right next to MCU bay

# 4x M2.5 mounting holes (dia 2.7 mm drill, 4.4 mm boss keepout)
MOUNT_HOLES: List[Tuple[str, float, float]] = [
    ("H1", *to_kicad(-6.8,  13.5)),  # Outer upper-left below MCU
    ("H2", *to_kicad(-6.8, -48.5)),  # Outer bottom-left corner
    ("H3", *to_kicad(82.5,  24.5)),  # Inner upper-right near ENC
    ("H4", *to_kicad(82.5, -36.5)),  # Inner mid-right below N2
]

# ---------------------------------------------------------------------------
# nRF52840 Pro Micro SuperMini / nice!nano v2 pin mapping
# Standard Pro Micro numbering (1..12 left col top->bottom, 13..24 right col bottom->top)
# In horizontal MCU orientation (USB-C pointing LEFT = -X):
#   MCU "left pin row" (D1..D9: P0.06..P1.06) is on BOTTOM edge (+Y) when viewed face-up
#   MCU "right pin row" (RAW..P0.09)         is on TOP edge (-Y) when viewed face-up
# ---------------------------------------------------------------------------
# Tuple: (mcu_pin_num, label, net_name)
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
    (21, "VCC",    "VCC"),      # nice!nano v2 switched 3.3V output (controlled by P0.13)
    (20, "D21/031","COL2"),
    (19, "D20/029","COL3"),
    (18, "D19/002","COL4"),
    (17, "D18/115","EXP_SCK"),
    (16, "D15/113","EXP_MOSI"),
    (15, "D14/111","EXP_MISO"),
    (14, "D16/010","EXP_CS"),   # NFC2 -> set CONFIG_NFCT_PINS_AS_GPIOS=y in ZMK
    (13, "D10/009","EXP_IRQ"),  # NFC1 -> set CONFIG_NFCT_PINS_AS_GPIOS=y in ZMK
]

# Expansion 2x4 header pinout (Stage-2 trackball / trackpad daughterboard)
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

# OLED 0.91" I2C SSD1306 1x4 header (verify physical OLED order before soldering!)
# Standard order: GND, VCC, SCL, SDA. (Pads 1 & 2 connect via JP2/JP3 solder jumpers if reversed!)
OLED_PINS: List[Tuple[int, str]] = [
    (1, "OLED_P1"),
    (2, "OLED_P2"),
    (3, "I2C_SCL"),
    (4, "I2C_SDA"),
]

# All logical nets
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
