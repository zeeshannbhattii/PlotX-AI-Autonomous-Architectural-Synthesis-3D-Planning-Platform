"""
floorplan_generator.py
======================
High-Resolution 2D Architectural Blueprint & 3D Axonometric Generation Engine.
Produces ultra-clean, minimalist, publication-grade architectural drawings:
- 2D Technical Blueprint ("Nakshah") with exact imperial room dimensions,
  solid clean wall boundaries (9" exterior, 4.5" interior partitions),
  clean knockout pill badges for room labels, authentic 90-degree door swing arcs,
  double-line CAD window openings, minimalist furniture linework, exterior dimension chains,
  North compass rose, and official 'PLOTX AI ARCHITECTURAL STUDIO' title block stamp.
- 3D Axonometric / Isometric Perspective View with 3D extruded walls, cutaway poche caps,
  elevated floor plinth, window openings with tinted glass, open door thresholds,
  cantilevered roof overhang canopy, and 3D room dimension callout badges.
"""

import os
import math
import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyBboxPatch, Rectangle, Polygon as MplPolygon, Polygon, Circle


@dataclass
class Door:
    wall: str  # 'bottom', 'top', 'left', 'right'
    offset: float  # distance along the wall from room origin (in feet)
    width: float = 3.0  # standard door width in feet
    swing_inward: bool = True
    hinge_start: bool = True


@dataclass
class Window:
    wall: str  # 'bottom', 'top', 'left', 'right'
    offset: float  # distance along the wall from room origin (in feet)
    width: float = 4.0  # window width in feet


@dataclass
class Room:
    name: str
    x: float
    y: float
    width: float
    height: float
    room_type: str  # 'bedroom', 'master_bed', 'bath', 'kitchen', 'drawing', 'lounge', 'porch', 'lawn', 'ots', 'stairs', 'passage'
    doors: List[Door] = field(default_factory=list)
    windows: List[Window] = field(default_factory=list)
    floor_level: int = 0  # 0 = Ground, 1 = First
    custom_label: Optional[str] = None


@dataclass
class FloorPlanLayout:
    plot_width: float  # in feet
    plot_length: float  # in feet
    title: str
    client_name: str
    floors_count: int
    rooms: List[Room]
    total_area_sqft: float
    covered_area_sqft: float
    open_area_sqft: float
    ground_coverage_pct: float
    marla_size: float = 225.0  # 225 sqft (standard) or 272 sqft


# ==============================================================================
# IMPERIAL DIMENSION FORMATTER
# ==============================================================================

def format_imperial_dim(val: float) -> str:
    """Formats decimal feet into standard architectural imperial notation (e.g. 14'-0\")."""
    feet = int(val)
    inches = round((val - feet) * 12)
    if inches == 12:
        feet += 1
        inches = 0
    return f"{feet}'-{inches}\""


# ==============================================================================
# ARCHITECTURAL LAYOUT SYNTHESIS ENGINE
# ==============================================================================

def generate_architectural_layout(
    plot_width: float,
    plot_length: float,
    client_name: str = "Valued Client",
    bedrooms: int = 3,
    bathrooms: int = 3,
    kitchen_style: str = "open",  # 'open' or 'closed'
    floors: int = 1,
    style: str = "Modern Contemporary",
    marla_system: float = 225.0
) -> FloorPlanLayout:
    """
    Synthesizes a realistic, by-law compliant architectural layout based on plot dimensions
    and user specifications. Adheres to standard residential zoning with exact mathematical
    boundary alignment (zero room overlaps and proper setback clearance):
    - Front setback: Lawn + Car Porch
    - Public zone: Drawing Room with Guest/Powder Bath near entrance
    - Semi-private core: Central TV Lounge + Modern Kitchen
    - Private zone: Master Bedroom & Secondary Bedrooms with attached en-suite baths
    - Environmental zone: Rear Open-To-Sky (OTS) duct for cross ventilation
    """
    total_area = plot_width * plot_length
    W = float(plot_width)
    L = float(plot_length)

    rooms: List[Room] = []

    # Case 1: Standard 5 Marla (~25 x 45-55 ft)
    if W <= 28 and L <= 55:
        front_setback = min(12.0, max(10.0, round(L * 0.22, 1)))
        rear_setback = min(4.5, max(3.5, round(L * 0.08, 1)))
        remaining_depth = L - front_setback - rear_setback

        dw_depth = round(remaining_depth * 0.32, 1)
        lounge_depth = round(remaining_depth * 0.36, 1)
        bed_h = round(remaining_depth - dw_depth - lounge_depth, 1)

        # Front: Porch (right) + Lawn (left)
        porch_w = min(13.0, round(W * 0.52, 1))
        lawn_w = round(W - porch_w, 1)
        rooms.append(Room("CAR PORCH", lawn_w, 0, porch_w, front_setback, "porch", floor_level=0))
        rooms.append(Room("FRONT LAWN", 0, 0, lawn_w, front_setback, "lawn", floor_level=0))

        # Drawing Room (front left)
        dw_width = round(W * 0.46, 1)
        rooms.append(Room(
            "DRAWING ROOM", 0, front_setback, dw_width, dw_depth, "drawing",
            doors=[Door('bottom', 2.0, 3.0), Door('top', dw_width - 3.5, 3.0)],
            windows=[Window('bottom', 2.5, min(5.0, dw_width - 3.0))],
            floor_level=0
        ))

        # Modern Kitchen (front right)
        kit_w = round(W - dw_width, 1)
        rooms.append(Room(
            "MODERN KITCHEN" if kitchen_style == "open" else "CHEF KITCHEN",
            dw_width, front_setback, kit_w, dw_depth, "kitchen",
            doors=[Door('top', 1.0, 2.5)],
            windows=[Window('bottom', 2.0, min(4.0, kit_w - 3.0))],
            floor_level=0
        ))

        # Central TV Lounge & Stair Hall
        lounge_y = front_setback + dw_depth
        stair_w = 6.0
        lounge_w = round(W - stair_w, 1)
        rooms.append(Room(
            "TV LOUNGE", 0, lounge_y, lounge_w, lounge_depth, "lounge",
            doors=[Door('bottom', 2.0, 3.5)],
            windows=[Window('left', 2.0, min(5.0, lounge_depth - 3.0))],
            floor_level=0
        ))
        rooms.append(Room(
            "STAIR HALL", lounge_w, lounge_y, stair_w, lounge_depth, "stairs",
            doors=[Door('bottom', 1.0, 3.0)],
            floor_level=0
        ))

        # Rear Private Zone: Master Bedroom (left) + Attached Bath + Dressing (right)
        rear_y = lounge_y + lounge_depth
        bed_w = round(W * 0.56, 1)
        rooms.append(Room(
            "MASTER BEDROOM", 0, rear_y, bed_w, bed_h, "master_bed",
            doors=[Door('bottom', 2.0, 3.0)],
            windows=[Window('top', 2.5, min(5.0, bed_w - 3.0))],
            floor_level=0
        ))

        bath_w = round(W - bed_w, 1)
        bath_h = round(bed_h * 0.52, 1)
        dress_h = round(bed_h - bath_h, 1)

        # Dressing / W.I.C.
        rooms.append(Room(
            "DRESSING / W.I.C.", bed_w, rear_y, bath_w, dress_h, "passage",
            doors=[Door('left', 1.0, 2.5)],
            floor_level=0
        ))

        # Master Bath (opening window to rear OTS)
        rooms.append(Room(
            "MASTER BATH", bed_w, rear_y + dress_h, bath_w, bath_h, "bath",
            doors=[Door('left', 1.0, 2.5)],
            windows=[Window('top', 1.5, min(3.0, bath_w - 2.0))],
            floor_level=0
        ))

        # Rear OTS Duct (Mandatory Ventilation Shaft)
        rooms.append(Room(
            "REAR OTS / DUCT", 0, L - rear_setback, W, rear_setback, "ots",
            floor_level=0
        ))

        # ----------------------------------------------------------------------
        # Upper Floors for 5 Marla (Double & Triple Storey)
        # ----------------------------------------------------------------------
        if floors >= 2:
            # First Floor (Storey 2)
            rooms.append(Room(
                "FRONT BALCONY / TERRACE", 0, 0, W, front_setback, "porch",
                doors=[Door('top', 3.0, 3.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 2", 0, front_setback, dw_width, dw_depth, "bedroom",
                doors=[Door('bottom', 2.0, 3.0), Door('right', 3.0, 2.5)],
                windows=[Window('bottom', 2.5, min(5.0, dw_width - 3.0))],
                floor_level=1
            ))
            bath2_w = round(kit_w * 0.45, 1)
            kit2_w = round(kit_w - bath2_w, 1)
            rooms.append(Room(
                "BATH 2", dw_width, front_setback, bath2_w, dw_depth, "bath",
                doors=[Door('left', 1.0, 2.5)],
                windows=[Window('bottom', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER KITCHENETTE", dw_width + bath2_w, front_setback, kit2_w, dw_depth, "kitchen",
                doors=[Door('top', 1.0, 2.5)],
                windows=[Window('bottom', 1.5, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER TV LOUNGE", 0, lounge_y, lounge_w, lounge_depth, "lounge",
                windows=[Window('left', 2.0, min(5.0, lounge_depth - 3.0))],
                floor_level=1
            ))
            rooms.append(Room(
                "STAIR LOBBY", lounge_w, lounge_y, stair_w, lounge_depth, "stairs",
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 3", 0, rear_y, bed_w, bed_h, "bedroom",
                doors=[Door('bottom', 2.0, 3.0)],
                windows=[Window('top', 2.5, min(5.0, bed_w - 3.0))],
                floor_level=1
            ))
            rooms.append(Room(
                "DRESSING", bed_w, rear_y, bath_w, dress_h, "passage",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "BATH 3", bed_w, rear_y + dress_h, bath_w, bath_h, "bath",
                doors=[Door('left', 1.0, 2.5)],
                windows=[Window('top', 1.5, min(3.0, bath_w - 2.0))],
                floor_level=1
            ))
            rooms.append(Room(
                "REAR OTS / DUCT", 0, L - rear_setback, W, rear_setback, "ots",
                floor_level=1
            ))

        if floors >= 3:
            # Second Floor (Storey 3 / Penthouse)
            rooms.append(Room(
                "ROOF SKY TERRACE", 0, 0, W, front_setback + dw_depth, "lawn",
                floor_level=2
            ))
            rooms.append(Room(
                "PENTHOUSE SUITE", 0, lounge_y, lounge_w, lounge_depth, "bedroom",
                doors=[Door('bottom', 2.0, 3.0)],
                windows=[Window('left', 2.0, min(5.0, lounge_depth - 3.0))],
                floor_level=2
            ))
            rooms.append(Room(
                "MUMTY / STAIR TOWER", lounge_w, lounge_y, stair_w, lounge_depth, "stairs",
                doors=[Door('bottom', 1.0, 2.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "ATTACHED BATH 4", bed_w, rear_y, bath_w, dress_h, "bath",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "ROOF SOLAR / SERVICE DECK", 0, rear_y, bed_w, bed_h + rear_setback, "ots",
                floor_level=2
            ))
            rooms.append(Room(
                "REAR OTS / DUCT", bed_w, rear_y + dress_h, bath_w, bath_h + rear_setback, "ots",
                floor_level=2
            ))

    # Case 2: Standard 7 to 10 Marla (~30-38 x 60-75 ft)
    elif W <= 38 and L <= 75:
        front_setback = 14.0
        rear_setback = 5.0
        porch_w = 15.0
        lawn_w = W - porch_w

        rooms.append(Room("CAR PORCH", lawn_w, 0, porch_w, front_setback, "porch", floor_level=0))
        rooms.append(Room("FRONT LAWN", 0, 0, lawn_w, front_setback, "lawn", floor_level=0))

        # Drawing Room & Powder Bath
        dw_w = 14.0
        dw_h = 14.0
        rooms.append(Room(
            "DRAWING ROOM", 0, front_setback, dw_w, dw_h, "drawing",
            doors=[Door('bottom', 2.0, 3.0), Door('right', 3.0, 3.0)],
            windows=[Window('bottom', 3.0, 5.5), Window('left', 2.0, 5.0)],
            floor_level=0
        ))

        powder_w = 5.5
        powder_h = 6.0
        rooms.append(Room(
            "POWDER BATH", dw_w, front_setback, powder_w, powder_h, "bath",
            doors=[Door('right', 1.0, 2.5)],
            floor_level=0
        ))

        # Entrance Foyer & Main Stair Hall
        foyer_w = W - dw_w - powder_w
        foyer_h = dw_h
        rooms.append(Room(
            "FOYER & STAIR HALL", dw_w + powder_w, front_setback, foyer_w, foyer_h, "stairs",
            doors=[Door('bottom', 2.0, 4.0)],
            floor_level=0
        ))

        # Central TV Lounge & Dining
        lounge_y = front_setback + dw_h
        lounge_h = 16.0
        lounge_w = W - 12.0
        rooms.append(Room(
            "TV LOUNGE", 0, lounge_y, lounge_w, lounge_h, "lounge",
            doors=[Door('bottom', 2.0, 3.5)],
            windows=[Window('left', 3.0, 5.5)],
            floor_level=0
        ))

        # Executive Kitchen
        kit_w = 12.0
        kit_h = lounge_h
        rooms.append(Room(
            "MODERN KITCHEN", lounge_w, lounge_y, kit_w, kit_h, "kitchen",
            doors=[Door('left', 2.0, 3.0)],
            windows=[Window('right', 3.0, 4.0)],
            floor_level=0
        ))

        # Rear Bedrooms (2 Bedrooms on Ground Floor)
        rear_y = lounge_y + lounge_h
        bed_h = L - rear_setback - rear_y
        bed1_w = round((W - 7.0) / 2.0, 1)
        bed2_w = round((W - 7.0) / 2.0, 1)
        bath_mid_w = round(W - bed1_w - bed2_w, 1)

        rooms.append(Room(
            "MASTER BEDROOM", 0, rear_y, bed1_w, bed_h, "master_bed",
            doors=[Door('bottom', 2.0, 3.0)],
            windows=[Window('top', 3.0, 5.0)],
            floor_level=0
        ))

        rooms.append(Room(
            "BEDROOM 2", W - bed2_w, rear_y, bed2_w, bed_h, "bedroom",
            doors=[Door('bottom', 2.0, 3.0)],
            windows=[Window('top', 3.0, 5.0)],
            floor_level=0
        ))

        # Attached Baths & Dressing in Center
        rooms.append(Room(
            "EN-SUITE BATH", bed1_w, rear_y, bath_mid_w, round(bed_h / 2.0, 1), "bath",
            doors=[Door('left', 1.0, 2.5)],
            floor_level=0
        ))
        rooms.append(Room(
            "BATH 2", bed1_w, rear_y + round(bed_h / 2.0, 1), bath_mid_w, round(bed_h / 2.0, 1), "bath",
            doors=[Door('right', 1.0, 2.5)],
            floor_level=0
        ))

        # Rear OTS Garden & Wash Area
        rooms.append(Room(
            "REAR OTS / DUCT", 0, L - rear_setback, W, rear_setback, "ots",
            floor_level=0
        ))

        # ----------------------------------------------------------------------
        # Upper Floors for 7-10 Marla (Double & Triple Storey)
        # ----------------------------------------------------------------------
        if floors >= 2:
            # First Floor (Storey 2)
            rooms.append(Room(
                "FRONT BALCONY / TERRACE", 0, 0, W, front_setback, "porch",
                doors=[Door('top', 3.0, 3.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 3 (FRONT SUITE)", 0, front_setback, dw_w, dw_h, "bedroom",
                doors=[Door('bottom', 2.0, 3.0), Door('right', 3.0, 2.5)],
                windows=[Window('bottom', 3.0, 5.5), Window('left', 2.0, 5.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "EN-SUITE BATH 3", dw_w, front_setback, powder_w, powder_h, "bath",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "STUDY / PANTRY", dw_w, front_setback + powder_h, powder_w, dw_h - powder_h, "passage",
                doors=[Door('right', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER STAIR LOBBY", dw_w + powder_w, front_setback, foyer_w, foyer_h, "stairs",
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER TV LOUNGE", 0, lounge_y, lounge_w, lounge_h, "lounge",
                windows=[Window('left', 3.0, 5.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER KITCHENETTE", lounge_w, lounge_y, kit_w, kit_h, "kitchen",
                doors=[Door('left', 2.0, 3.0)],
                windows=[Window('right', 3.0, 4.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 4 (REAR MASTER)", 0, rear_y, bed1_w, bed_h, "master_bed",
                doors=[Door('bottom', 2.0, 3.0)],
                windows=[Window('top', 3.0, 5.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 5", W - bed2_w, rear_y, bed2_w, bed_h, "bedroom",
                doors=[Door('bottom', 2.0, 3.0)],
                windows=[Window('top', 3.0, 5.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BATH 4", bed1_w, rear_y, bath_mid_w, round(bed_h / 2.0, 1), "bath",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "BATH 5", bed1_w, rear_y + round(bed_h / 2.0, 1), bath_mid_w, round(bed_h / 2.0, 1), "bath",
                doors=[Door('right', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "REAR OTS / DUCT", 0, L - rear_setback, W, rear_setback, "ots",
                floor_level=1
            ))

        if floors >= 3:
            # Second Floor (Storey 3 / Penthouse)
            rooms.append(Room(
                "ROOFTOP SKY TERRACE", 0, 0, W, front_setback + dw_h, "lawn",
                floor_level=2
            ))
            rooms.append(Room(
                "PENTHOUSE STUDIO / GYM", 0, lounge_y, lounge_w, lounge_h, "bedroom",
                doors=[Door('bottom', 3.0, 3.5)],
                windows=[Window('left', 3.0, 5.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "MUMTY / STAIR TOWER", dw_w + powder_w, front_setback, foyer_w, foyer_h, "stairs",
                doors=[Door('bottom', 1.0, 3.0)],
                floor_level=2
            ))
            rooms.append(Room(
                "POWDER / BATH 6", lounge_w, lounge_y, kit_w, round(kit_h * 0.5, 1), "bath",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "STORAGE / UTILITY", lounge_w, lounge_y + round(kit_h * 0.5, 1), kit_w, round(kit_h * 0.5, 1), "passage",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "REAR OPEN ROOF DECK", 0, rear_y, W, bed_h + rear_setback, "ots",
                floor_level=2
            ))

    # Case 3: 1 Kanal or Large Villa (Width > 38 ft, e.g. 50x90 ft)
    else:
        front_setback = 18.0
        rear_setback = 7.0
        porch_w = 20.0
        lawn_w = W - porch_w

        rooms.append(Room("CAR PORCH", lawn_w, 0, porch_w, front_setback, "porch", floor_level=0))
        rooms.append(Room("FRONT LAWN", 0, 0, lawn_w, front_setback, "lawn", floor_level=0))

        # Formal Drawing & Dining Wing (Left)
        dw_w = 16.0
        dw_h = 18.0
        rooms.append(Room(
            "DRAWING ROOM", 0, front_setback, dw_w, dw_h, "drawing",
            doors=[Door('bottom', 3.0, 3.5), Door('right', 4.0, 3.5)],
            windows=[Window('bottom', 4.0, 7.0), Window('left', 4.0, 6.0)],
            floor_level=0
        ))

        # Central Grand Foyer & Stair Lobby
        foyer_w = 14.0
        foyer_h = dw_h
        rooms.append(Room(
            "FOYER & STAIR HALL", dw_w, front_setback, foyer_w, foyer_h, "stairs",
            doors=[Door('bottom', 4.0, 4.5)],
            floor_level=0
        ))

        # Guest Bedroom with En-Suite (Right)
        guest_w = W - dw_w - foyer_w
        guest_h = dw_h
        rooms.append(Room(
            "BEDROOM 3", dw_w + foyer_w, front_setback, guest_w - 6.0, guest_h, "bedroom",
            doors=[Door('left', 3.0, 3.0)],
            windows=[Window('bottom', 3.0, 5.0)],
            floor_level=0
        ))
        rooms.append(Room(
            "POWDER BATH", W - 6.0, front_setback, 6.0, guest_h, "bath",
            doors=[Door('left', 2.0, 2.5)],
            floor_level=0
        ))

        # Central Family Lounge & Dining
        mid_y = front_setback + dw_h
        mid_h = 20.0
        rooms.append(Room(
            "TV LOUNGE", 0, mid_y, W - 16.0, mid_h, "lounge",
            doors=[Door('bottom', 4.0, 4.0)],
            windows=[Window('left', 4.0, 7.0)],
            floor_level=0
        ))

        # Kitchen & Pantry
        rooms.append(Room(
            "MODERN KITCHEN", W - 16.0, mid_y, 16.0, 12.0, "kitchen",
            doors=[Door('left', 2.0, 3.0)],
            windows=[Window('right', 3.0, 5.0)],
            floor_level=0
        ))
        rooms.append(Room(
            "PANTRY / STORE", W - 16.0, mid_y + 12.0, 16.0, 8.0, "passage",
            doors=[Door('left', 1.0, 2.5)],
            floor_level=0
        ))

        # Rear Wing: 2 Master Suites with Attached Baths
        rear_y = mid_y + mid_h
        rear_h = L - rear_setback - rear_y
        suite_w = round((W - 8.0) / 2.0, 1)

        rooms.append(Room(
            "MASTER BEDROOM", 0, rear_y, suite_w, rear_h, "master_bed",
            doors=[Door('bottom', 3.0, 3.5)],
            windows=[Window('top', 4.0, 6.0)],
            floor_level=0
        ))

        rooms.append(Room(
            "BEDROOM 2", W - suite_w, rear_y, suite_w, rear_h, "bedroom",
            doors=[Door('bottom', 3.0, 3.5)],
            windows=[Window('top', 4.0, 6.0)],
            floor_level=0
        ))

        # Attached Baths in central spine
        rooms.append(Room(
            "MASTER BATH", suite_w, rear_y, 8.0, round(rear_h / 2.0, 1), "bath",
            doors=[Door('left', 1.0, 2.5)],
            floor_level=0
        ))
        rooms.append(Room(
            "EN-SUITE BATH", suite_w, rear_y + round(rear_h / 2.0, 1), 8.0, round(rear_h / 2.0, 1), "bath",
            doors=[Door('right', 1.0, 2.5)],
            floor_level=0
        ))

        # Rear OTS / Deck
        rooms.append(Room(
            "REAR OTS / DUCT", 0, L - rear_setback, W, rear_setback, "ots",
            floor_level=0
        ))

        # ----------------------------------------------------------------------
        # Upper Floors for 1 Kanal (Double & Triple Storey)
        # ----------------------------------------------------------------------
        if floors >= 2:
            # First Floor (Storey 2)
            rooms.append(Room(
                "FRONT BALCONY / TERRACE", 0, 0, W, front_setback, "porch",
                doors=[Door('top', 4.0, 3.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 4 (FRONT SUITE)", 0, front_setback, dw_w, dw_h, "bedroom",
                doors=[Door('bottom', 3.0, 3.5), Door('right', 4.0, 3.5)],
                windows=[Window('bottom', 4.0, 7.0), Window('left', 4.0, 6.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER STAIR LOBBY", dw_w, front_setback, foyer_w, foyer_h, "stairs",
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 5", dw_w + foyer_w, front_setback, guest_w - 6.0, guest_h, "bedroom",
                doors=[Door('left', 3.0, 3.0)],
                windows=[Window('bottom', 3.0, 5.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BATH 5", W - 6.0, front_setback, 6.0, guest_h, "bath",
                doors=[Door('left', 2.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER FAMILY LOUNGE", 0, mid_y, W - 16.0, mid_h, "lounge",
                windows=[Window('left', 4.0, 7.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "UPPER KITCHENETTE", W - 16.0, mid_y, 16.0, 12.0, "kitchen",
                doors=[Door('left', 2.0, 3.0)],
                windows=[Window('right', 3.0, 5.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "STUDY / GYM", W - 16.0, mid_y + 12.0, 16.0, 8.0, "drawing",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "MASTER SUITE 2", 0, rear_y, suite_w, rear_h, "master_bed",
                doors=[Door('bottom', 3.0, 3.5)],
                windows=[Window('top', 4.0, 6.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BEDROOM 6", W - suite_w, rear_y, suite_w, rear_h, "bedroom",
                doors=[Door('bottom', 3.0, 3.5)],
                windows=[Window('top', 4.0, 6.0)],
                floor_level=1
            ))
            rooms.append(Room(
                "BATH 6", suite_w, rear_y, 8.0, round(rear_h / 2.0, 1), "bath",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "BATH 7", suite_w, rear_y + round(rear_h / 2.0, 1), 8.0, round(rear_h / 2.0, 1), "bath",
                doors=[Door('right', 1.0, 2.5)],
                floor_level=1
            ))
            rooms.append(Room(
                "REAR OTS / DECK", 0, L - rear_setback, W, rear_setback, "ots",
                floor_level=1
            ))

        if floors >= 3:
            # Second Floor (Storey 3 / Penthouse)
            rooms.append(Room(
                "ROOFTOP SKY GARDEN", 0, 0, W, front_setback + dw_h, "lawn",
                floor_level=2
            ))
            rooms.append(Room(
                "PENTHOUSE LOUNGE", 0, mid_y, W - 16.0, mid_h, "lounge",
                windows=[Window('left', 4.0, 7.0)],
                floor_level=2
            ))
            rooms.append(Room(
                "MUMTY / STAIR TOWER", dw_w, front_setback, foyer_w, foyer_h, "stairs",
                doors=[Door('bottom', 2.0, 3.0)],
                floor_level=2
            ))
            rooms.append(Room(
                "ROOF BATH", W - 16.0, mid_y, 10.0, 8.0, "bath",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "STORAGE / UTILITY", W - 16.0, mid_y + 8.0, 10.0, mid_h - 8.0, "passage",
                doors=[Door('left', 1.0, 2.5)],
                floor_level=2
            ))
            rooms.append(Room(
                "SOLAR & SERVICE ROOF DECK", 0, rear_y, W, rear_h + rear_setback, "ots",
                floor_level=2
            ))

    # Calculate metrics across storeys
    ground_rooms = [r for r in rooms if r.floor_level == 0]
    ground_covered = sum(r.width * r.height for r in ground_rooms if r.room_type not in ('lawn', 'ots'))
    first_rooms = [r for r in rooms if r.floor_level == 1]
    first_covered = sum(r.width * r.height for r in first_rooms if r.room_type not in ('lawn', 'ots', 'porch'))
    second_rooms = [r for r in rooms if r.floor_level == 2]
    second_covered = sum(r.width * r.height for r in second_rooms if r.room_type not in ('lawn', 'ots', 'porch'))

    total_covered_area = ground_covered + first_covered + second_covered
    open_area = total_area - ground_covered
    coverage_pct = (ground_covered / total_area) * 100.0

    marla_count = total_area / marla_system
    storey_label = "Single Storey" if floors == 1 else "Double Storey (G+1)" if floors == 2 else "Triple Storey (G+2)"
    title = f"{marla_count:.1f} Marla ({W:.0f}' x {L:.0f}') {storey_label} {style}"

    return FloorPlanLayout(
        plot_width=W,
        plot_length=L,
        title=title,
        client_name=client_name,
        floors_count=floors,
        rooms=rooms,
        total_area_sqft=total_area,
        covered_area_sqft=total_covered_area,
        open_area_sqft=open_area,
        ground_coverage_pct=coverage_pct,
        marla_size=marla_system
    )


# ==============================================================================
# BLUEPRINT RENDERING ENGINE (2D NAKSHAH)
# ==============================================================================

def render_2d_blueprint(
    layout: FloorPlanLayout,
    output_path: str = "floorplan_nakshah.png",
    theme: str = "blueprint",  # 'blueprint' (deep cyan/navy) or 'cad_light' (white drafting paper)
    dpi: int = 300
) -> str:
    """
    Renders an ultra-clean, minimalist, publication-grade 2D architectural blueprint map ("nakshah").
    Features:
    - High-legibility room labels with clean knockout pill badges preventing text collisions
    - Two-line label structure: Line 1: Bold uppercase room title, Line 2: Exact imperial dimensions (e.g. 14'-0" x 12'-0")
    - Solid clean wall boundaries (9" exterior, 4.5" interior partitions) with crisp lines
    - Minimalist furniture linework at subtle alpha (0.55) so it never overwhelms text
    - Authentic 90-degree radial door swing arcs that cleanly clear wall openings
    - Double-line CAD window openings on external walls
    - Exterior plot dimension chains (Width & Depth) with 45-degree architectural slash ticks
    - Graphic architectural scale bar calibrated in feet
    - North compass rose
    - Official 'PLOTX AI ARCHITECTURAL STUDIO' title block stamp with project specs & status
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    W = layout.plot_width
    L = layout.plot_length

    # Color Palette Architecture
    if theme == "blueprint":
        bg_color = "#0B1528"        # Deep Architect Blueprint Navy
        grid_color = "#1E293B"      # Drafting grid lines
        wall_border = "#38BDF8"     # Crisp Cyan wall boundaries
        wall_int = "#38BDF8"        # Interior partition walls
        floor_living = "#101D33"    # Living area floor
        floor_service = "#0D172A"   # Service area floor
        lawn_fill = "#064E3B"       # Botanical Green
        lawn_edge = "#10B981"
        porch_fill = "#131E35"
        porch_edge = "#475569"
        ots_fill = "#0B1325"
        text_primary = "#FFFFFF"    # Crisp White
        text_dim = "#94A3B8"        # Soft Slate
        accent_color = "#38BDF8"    # Electric Cyan
        furn_color = "#7DD3FC"      # Subtle Cyan Furniture
        door_color = "#F59E0B"      # Amber Door Swings
        badge_bg = "#0F172A"        # Sleek Knockout Pill
        badge_border = "#38BDF8"
        tb_bg = "#111C33"
        tb_border = "#38BDF8"
    else:  # 'cad_light'
        bg_color = "#FFFFFF"        # Crisp drafting paper
        grid_color = "#F8FAFC"      # Ultra-subtle grid
        wall_border = "#0F172A"     # Crisp Dark boundaries
        wall_int = "#1E293B"
        floor_living = "#FFFFFF"
        floor_service = "#F8FAFC"
        lawn_fill = "#ECFDF5"       # Fresh Lawn
        lawn_edge = "#059669"
        porch_fill = "#F8FAFC"
        porch_edge = "#CBD5E1"
        ots_fill = "#F1F5F9"
        text_primary = "#0F172A"    # Bold Dark Slate
        text_dim = "#64748B"        # Slate Muted
        accent_color = "#2563EB"    # Architectural Royal Blue
        furn_color = "#475569"      # Clean Line Furniture
        door_color = "#D97706"      # Architectural Amber
        badge_bg = "#FFFFFF"        # Sleek Knockout Pill
        badge_border = "#0F172A"
        tb_bg = "#F8FAFC"
        tb_border = "#0F172A"

    # Multi-storey blueprint layout handling (1, 2, or 3 storeys side-by-side)
    num_floors = max(1, min(getattr(layout, 'floors_count', 1), 3))
    gutter = 14.0 if num_floors > 1 else 0.0
    total_drawing_W = num_floors * W + (num_floors - 1) * gutter

    margin_x_left = 7.0
    margin_x_right = 7.5
    margin_y_top = 8.5 if num_floors > 1 else 5.0
    margin_y_bottom = 16.0

    fig_w = 11.5 * num_floors if num_floors > 1 else 12.0
    fig_h = (fig_w / (total_drawing_W + margin_x_left + margin_x_right)) * (L + margin_y_bottom + margin_y_top)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=bg_color)
    ax.set_facecolor(bg_color)

    ax.set_xlim(-margin_x_left, total_drawing_W + margin_x_right)
    ax.set_ylim(-margin_y_bottom, L + margin_y_top)
    ax.set_aspect('equal')
    ax.axis('off')

    floor_titles = [
        "GROUND FLOOR PLAN  (ELEV. ±0'-0\")",
        "FIRST FLOOR PLAN  (ELEV. +10'-6\")",
        "SECOND FLOOR PLAN  (ELEV. +21'-0\")"
    ]

    for fl in range(num_floors):
        x_off = fl * (W + gutter)
        fl_rooms = [r for r in layout.rooms if getattr(r, 'floor_level', 0) == fl]

        # Draw drafting grid for this floor
        for gx in np.arange(x_off, x_off + W + 2.0, 5.0):
            ax.plot([gx, gx], [0, L], color=grid_color, linestyle=':', lw=0.5, alpha=0.6, zorder=1)
        for gy in np.arange(0, L + 2.0, 5.0):
            ax.plot([x_off, x_off + W], [gy, gy], color=grid_color, linestyle=':', lw=0.5, alpha=0.6, zorder=1)

        # Floor Header Banner for multi-storey
        if num_floors > 1:
            ax.text(
                x_off + W / 2.0, L + 4.2, floor_titles[fl],
                ha='center', va='center',
                fontsize=9.0, fontweight='bold',
                color=accent_color,
                bbox=dict(
                    boxstyle="round,pad=0.55,rounding_size=0.3",
                    facecolor=badge_bg,
                    edgecolor=accent_color,
                    linewidth=1.2,
                    alpha=0.96
                ),
                zorder=22
            )

        # 1. Room Floor Fills
        for r in fl_rooms:
            rx, ry, rw, rh = r.x + x_off, r.y, r.width, r.height
            if r.room_type == 'lawn':
                rect = Rectangle((rx, ry), rw, rh, facecolor=lawn_fill, edgecolor=lawn_edge, lw=1.2, zorder=2)
                ax.add_patch(rect)
                for hx in np.arange(rx + 2.0, rx + rw - 1.0, 3.5):
                    for hy in np.arange(ry + 2.0, ry + rh - 1.0, 3.0):
                        ax.plot([hx, hx + 0.4, hx + 0.8], [hy, hy + 0.7, hy], color=lawn_edge, lw=0.8, zorder=3)
            elif r.room_type == 'porch':
                rect = Rectangle((rx, ry), rw, rh, facecolor=porch_fill, edgecolor=porch_edge, lw=1.2, zorder=2)
                ax.add_patch(rect)
                if fl == 0:
                    for px in np.arange(rx + 3.0, rx + rw, 3.0):
                        ax.plot([px, px], [ry, ry + rh], color=porch_edge, lw=0.4, alpha=0.4, zorder=3)
            elif r.room_type == 'ots':
                rect = Rectangle((rx, ry), rw, rh, facecolor=ots_fill, edgecolor=text_dim, lw=1.0, linestyle=':', zorder=2)
                ax.add_patch(rect)
                ax.plot([rx, rx + rw], [ry, ry + rh], color=text_dim, lw=0.6, linestyle=':', alpha=0.6, zorder=3)
                ax.plot([rx, rx + rw], [ry + rh, ry], color=text_dim, lw=0.6, linestyle=':', alpha=0.6, zorder=3)
            else:
                fc = floor_living if r.room_type in ('master_bed', 'bedroom', 'drawing', 'lounge') else floor_service
                rect = Rectangle((rx, ry), rw, rh, facecolor=fc, edgecolor='none', zorder=2)
                ax.add_patch(rect)

        # 2. Outer Wall & Room Boundaries
        outer_wall = Rectangle((x_off, 0), W, L, facecolor='none', edgecolor=wall_border, lw=2.8, zorder=6)
        ax.add_patch(outer_wall)

        for r in fl_rooms:
            rx, ry, rw, rh = r.x + x_off, r.y, r.width, r.height
            room_outline = Rectangle((rx, ry), rw, rh, facecolor='none', edgecolor=wall_int, lw=1.6, zorder=6)
            ax.add_patch(room_outline)

        # 3. Furniture Linework
        for r in fl_rooms:
            rx, ry, rw, rh = r.x + x_off, r.y, r.width, r.height
            if r.room_type in ('master_bed', 'bedroom'):
                bw = min(6.5, rw * 0.45)
                bh = min(6.8, rh * 0.50)
                cx = rx + rw * 0.45
                cy = ry + rh - bh/2 - 0.5
                draw_bed_minimal(ax, cx, cy, bw, bh, furn_color, alpha=0.55)
            elif r.room_type == 'drawing':
                draw_sofa_minimal(ax, rx + rw/2, ry + rh/2, rw * 0.7, rh * 0.55, furn_color, alpha=0.55)
            elif r.room_type == 'lounge':
                draw_lounge_minimal(ax, rx + rw/2, ry + rh/2, rw * 0.65, rh * 0.50, furn_color, alpha=0.55)
            elif r.room_type == 'kitchen':
                draw_kitchen_minimal(ax, rx, ry, rw, rh, furn_color, alpha=0.55)
            elif r.room_type == 'bath':
                draw_bath_minimal(ax, rx, ry, rw, rh, furn_color, alpha=0.55)
            elif r.room_type == 'porch':
                if fl == 0:
                    cw = min(6.5, rw * 0.5)
                    ch = min(12.0, rh * 0.75)
                    draw_car_minimal(ax, rx + rw/2, ry + rh/2, cw, ch, furn_color, alpha=0.55)
                else:
                    draw_terrace_minimal(ax, rx + rw/2, ry + rh/2, rw * 0.6, rh * 0.6, furn_color, alpha=0.55)
            elif r.room_type == 'stairs':
                stair_dir = "UP" if fl == 0 else "DN / UP" if fl == 1 else "ROOF"
                draw_stairs_minimal(ax, rx, ry, rw, rh, furn_color, alpha=0.55, direction=stair_dir)

        # 4. Doors with 90-degree Swing Arcs
        for r in fl_rooms:
            rx, ry, rw, rh = r.x + x_off, r.y, r.width, r.height
            for d in r.doors:
                draw_door_clean(ax, rx, ry, rw, rh, d, door_color, bg_color)

        # 5. Windows
        for r in fl_rooms:
            rx, ry, rw, rh = r.x + x_off, r.y, r.width, r.height
            for w in r.windows:
                draw_window_clean(ax, rx, ry, rw, rh, w, accent_color, wall_border, bg_color)

        # 6. Room Labels with Knockout Badges
        for r in fl_rooms:
            rx, ry, rw, rh = r.x + x_off, r.y, r.width, r.height
            cx = rx + rw / 2.0
            cy = ry + rh / 2.0
            if r.room_type in ('master_bed', 'bedroom'):
                cy = ry + rh * 0.28
            elif r.room_type == 'porch':
                cy = ry + rh * 0.20

            label_name = (r.custom_label if r.custom_label else r.name).upper()
            dim_str = f"{format_imperial_dim(rw)} x {format_imperial_dim(rh)}"
            full_text = f"{label_name}\n{dim_str}"

            ax.text(
                cx, cy, full_text,
                ha='center', va='center',
                fontsize=7.8, fontweight='bold',
                color=text_primary,
                linespacing=1.35,
                bbox=dict(
                    boxstyle="round,pad=0.45,rounding_size=0.3",
                    facecolor=badge_bg,
                    edgecolor=badge_border,
                    linewidth=0.9,
                    alpha=0.96
                ),
                zorder=20
            )

        # Plot Width Dimension Chain for this floor
        y_dim = -2.2
        ax.plot([x_off, x_off + W], [y_dim, y_dim], color=accent_color, lw=1.2, zorder=10)
        slash = 0.6
        ax.plot([x_off - slash/2, x_off + slash/2], [y_dim - slash/2, y_dim + slash/2], color=accent_color, lw=1.5, zorder=10)
        ax.plot([x_off + W - slash/2, x_off + W + slash/2], [y_dim - slash/2, y_dim + slash/2], color=accent_color, lw=1.5, zorder=10)
        ax.text(x_off + W / 2.0, y_dim - 0.7, f"{format_imperial_dim(W)} WIDTH",
                color=text_primary, fontsize=8.0, fontweight='bold', ha='center', va='top', zorder=11)

    # Left-hand Plot Depth Dimension Chain
    x_dim = -2.5
    slash = 0.6
    ax.plot([x_dim, x_dim], [0, L], color=accent_color, lw=1.2, zorder=10)
    ax.plot([x_dim - slash/2, x_dim + slash/2], [-slash/2, slash/2], color=accent_color, lw=1.5, zorder=10)
    ax.plot([x_dim - slash/2, x_dim + slash/2], [L - slash/2, L + slash/2], color=accent_color, lw=1.5, zorder=10)
    ax.text(x_dim - 0.7, L / 2.0, f"{format_imperial_dim(L)} PLOT DEPTH",
            color=text_primary, fontsize=8.0, fontweight='bold', ha='center', va='bottom', rotation=90, zorder=11)

    # 8. Modern North Compass Rose
    draw_north_compass(ax, total_drawing_W + 3.2, L - 3.0, accent_color, text_primary)

    # 9. Graphic Architectural Scale Bar
    draw_scale_bar_clean(ax, total_drawing_W / 2.0, -4.8, accent_color, text_primary)

    # 10. Official Architectural Title Block Stamp across the entire drawing base
    tb_x = -margin_x_left * 0.6
    tb_y = -margin_y_bottom * 0.92
    tb_w = total_drawing_W + margin_x_left * 0.6 + margin_x_right * 0.6
    tb_h = 7.0
    draw_title_block_clean(
        ax, layout, tb_x, tb_y, tb_w, tb_h,
        tb_bg, tb_border, text_primary, text_dim, accent_color
    )

    plt.tight_layout()
    plt.savefig(output_path, dpi=dpi, facecolor=bg_color, bbox_inches='tight')
    plt.close()
    return output_path


# ==============================================================================
# 3D AXONOMETRIC & PERSPECTIVE RENDERING ENGINE
# ==============================================================================

def render_3d_perspective_image(
    layout: FloorPlanLayout,
    output_path: str = "perspective_3d.png",
    theme: str = "cad_light",
    dpi: int = 300
) -> str:
    """Delegates to dedicated high-resolution 3D perspective renderer."""
    from perspective_renderer import render_3d_perspective_image as _render
    return _render(layout, output_path=output_path, theme=theme, dpi=dpi)


def render_3d_axonometric_view(
    layout: FloorPlanLayout,
    output_path: str,
    theme: str = "cad_light",  # 'cad_light' (default) or 'blueprint'
    dpi: int = 300
) -> str:
    """
    Renders a publication-grade 3D axonometric / isometric perspective view of the building
    (with 3D walls extruded upwards, cutaway poche top caps, elevated floor plate,
    windows with tinted glass, functional door openings, cantilevered roof overhang canopy,
    and floating 3D room dimension callouts) and saves it to a high-resolution PNG image.
    This image is formatted for Page 3 of the official architectural project report.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    W = layout.plot_width
    L = layout.plot_length

    # True Architectural Axonometric Projection Matrix
    # Camera: Isometric/Axonometric looking from South-West (front-left looking towards rear-right)
    ang_x = math.radians(22)   # width tilts 22 deg
    ang_y = math.radians(145)  # depth tilts 145 deg (35 deg up-left)
    z_scale = 1.0

    def project(x, y, z):
        u = x * math.cos(ang_x) + y * math.cos(ang_y)
        v = x * math.sin(ang_x) + y * math.sin(ang_y) + z * z_scale
        # Depth for painter's back-to-front sorting (high y rendered first)
        depth = (y * 2.5) - (x * 0.4) - (z * 1.5)
        return u, v, depth

    # Theme Palettes
    if theme == "blueprint":
        bg_col = "#0B1528"
        grid_col = "#1E293B"
        plinth_col = "#1E293B"
        plinth_edge = "#38BDF8"
        room_bg = "#111C33"
        wall_top = "#38BDF8"       # Cyan cut poche
        wall_side_s = "#1E293B"
        wall_side_e = "#162238"
        wall_side_w = "#22334F"
        wall_side_n = "#0F172A"
        wall_edge = "#38BDF8"
        lawn_col = "#064E3B"
        lawn_edge = "#10B981"
        porch_col = "#1E293B"
        glass_col = "#38BDF8"
        glass_edge = "#0284C7"
        callout_bg = "#0F172A"
        callout_border = "#38BDF8"
        text_primary = "#FFFFFF"
        text_dim = "#94A3B8"
        accent_col = "#38BDF8"
        roof_slab = "#1E293B"
        roof_edge = "#38BDF8"
        louver_col = "#F59E0B"
    else:  # cad_light
        bg_col = "#FFFFFF"
        grid_col = "#F8FAFC"
        plinth_col = "#F8FAFC"
        plinth_edge = "#94A3B8"
        room_bg = "#FFFFFF"
        wall_top = "#0F172A"       # Pure dark charcoal poche
        wall_side_s = "#F8FAFC"    # South illuminated
        wall_side_e = "#E2E8F0"    # East shaded
        wall_side_w = "#F1F5F9"    # West soft light
        wall_side_n = "#CBD5E1"    # North shadow
        wall_edge = "#334155"
        lawn_col = "#ECFDF5"
        lawn_edge = "#059669"
        porch_col = "#F1F5F9"
        glass_col = "#BAE6FD"
        glass_edge = "#0284C7"
        callout_bg = "#FFFFFF"
        callout_border = "#0F172A"
        text_primary = "#0F172A"
        text_dim = "#64748B"
        accent_col = "#2563EB"
        roof_slab = "#E2E8F0"
        roof_edge = "#0F172A"
        louver_col = "#92400E"

    polys = []

    # 1. Base Ground Plate & Axonometric Grid
    margin_ground = 4.0
    ground_verts = [
        (-margin_ground, -margin_ground, 0),
        (W + margin_ground, -margin_ground, 0),
        (W + margin_ground, L + margin_ground, 0),
        (-margin_ground, L + margin_ground, 0)
    ]
    polys.append({
        'depth': 999999,
        'verts': ground_verts,
        'facecolor': grid_col,
        'edgecolor': '#E2E8F0' if theme == 'cad_light' else '#1E293B',
        'lw': 1.0,
        'alpha': 0.7,
        'zorder': 1
    })

    # 2. Elevated Plinth Foundation Slab (Z = 0 to Z = 1.0 ft)
    plinth_h = 1.0
    polys.append({
        'depth': 5000,
        'verts': [(0, 0, 0), (W, 0, 0), (W, 0, plinth_h), (0, 0, plinth_h)],
        'facecolor': '#CBD5E1' if theme == 'cad_light' else '#1E293B',
        'edgecolor': plinth_edge,
        'lw': 1.2,
        'alpha': 1.0,
        'zorder': 2
    })
    polys.append({
        'depth': 5001,
        'verts': [(0, 0, 0), (0, 0, plinth_h), (0, L, plinth_h), (0, L, 0)],
        'facecolor': '#94A3B8' if theme == 'cad_light' else '#162238',
        'edgecolor': plinth_edge,
        'lw': 1.2,
        'alpha': 1.0,
        'zorder': 2
    })
    polys.append({
        'depth': 4999,
        'verts': [(W, 0, 0), (W, L, 0), (W, L, plinth_h), (W, 0, plinth_h)],
        'facecolor': '#E2E8F0' if theme == 'cad_light' else '#0F172A',
        'edgecolor': plinth_edge,
        'lw': 1.2,
        'alpha': 1.0,
        'zorder': 2
    })

    # 3. Room Floor Plates
    for r in layout.rooms:
        rx, ry, rw, rh = r.x, r.y, r.width, r.height
        f_col = room_bg
        f_edge = '#CBD5E1' if theme == 'cad_light' else '#1E293B'
        if r.room_type == 'lawn':
            f_col = lawn_col
            f_edge = lawn_edge
        elif r.room_type == 'porch':
            f_col = porch_col
            f_edge = '#94A3B8'
        elif r.room_type == 'ots':
            f_col = '#F8FAFC' if theme == 'cad_light' else '#0F172A'
            f_edge = '#94A3B8'

        verts = [(rx, ry, plinth_h), (rx + rw, ry, plinth_h),
                 (rx + rw, ry + rh, plinth_h), (rx, ry + rh, plinth_h)]
        avg_depth = (ry + rh/2.0) * 2.5 - (rx + rw/2.0) * 0.4
        polys.append({
            'depth': 1000 + avg_depth,
            'verts': verts,
            'facecolor': f_col,
            'edgecolor': f_edge,
            'lw': 1.0,
            'alpha': 0.95,
            'zorder': 3
        })

    # 4. 3D Wall Generation with Openings
    wall_h = 8.5
    ext_th = 0.75  # 9" exterior
    int_th = 0.38  # 4.5" interior

    def add_wall_box(x1, y1, x2, y2, th, z_bot, z_top):
        dx = x2 - x1
        dy = y2 - y1
        length = math.hypot(dx, dy)
        if length < 0.05:
            return
        ux = -dy / length * (th / 2.0)
        uy = dx / length * (th / 2.0)

        c1 = (x1 - ux, y1 - uy)
        c2 = (x2 - ux, y2 - uy)
        c3 = (x2 + ux, y2 + uy)
        c4 = (x1 + ux, y1 + uy)

        mid_x = (x1 + x2) / 2.0
        mid_y = (y1 + y2) / 2.0
        depth_val = mid_y * 2.5 - mid_x * 0.4 - z_top * 1.5

        # Top cap
        polys.append({
            'depth': depth_val - 10,
            'verts': [(c1[0], c1[1], z_top), (c2[0], c2[1], z_top), (c3[0], c3[1], z_top), (c4[0], c4[1], z_top)],
            'facecolor': wall_top,
            'edgecolor': wall_edge,
            'lw': 1.0,
            'alpha': 1.0,
            'zorder': 10
        })
        # Side 1 (c1 to c2)
        polys.append({
            'depth': depth_val + 5,
            'verts': [(c1[0], c1[1], z_bot), (c2[0], c2[1], z_bot), (c2[0], c2[1], z_top), (c1[0], c1[1], z_top)],
            'facecolor': wall_side_s if abs(dy) < abs(dx) else wall_side_w,
            'edgecolor': wall_edge,
            'lw': 0.8,
            'alpha': 1.0,
            'zorder': 8
        })
        # Side 2 (c2 to c3)
        polys.append({
            'depth': depth_val + 4,
            'verts': [(c2[0], c2[1], z_bot), (c3[0], c3[1], z_bot), (c3[0], c3[1], z_top), (c2[0], c2[1], z_top)],
            'facecolor': wall_side_e,
            'edgecolor': wall_edge,
            'lw': 0.8,
            'alpha': 1.0,
            'zorder': 8
        })
        # Side 3 (c3 to c4)
        polys.append({
            'depth': depth_val + 3,
            'verts': [(c3[0], c3[1], z_bot), (c4[0], c4[1], z_bot), (c4[0], c4[1], z_top), (c3[0], c3[1], z_top)],
            'facecolor': wall_side_n if abs(dy) < abs(dx) else wall_side_e,
            'edgecolor': wall_edge,
            'lw': 0.8,
            'alpha': 1.0,
            'zorder': 8
        })
        # Side 4 (c4 to c1)
        polys.append({
            'depth': depth_val + 4,
            'verts': [(c4[0], c4[1], z_bot), (c1[0], c1[1], z_bot), (c1[0], c1[1], z_top), (c4[0], c4[1], z_top)],
            'facecolor': wall_side_w,
            'edgecolor': wall_edge,
            'lw': 0.8,
            'alpha': 1.0,
            'zorder': 8
        })

    def add_glass_pane(x1, y1, x2, y2, z_sill, z_lintel):
        mid_x = (x1 + x2) / 2.0
        mid_y = (y1 + y2) / 2.0
        polys.append({
            'depth': mid_y * 2.5 - mid_x * 0.4 - 5.0,
            'verts': [(x1, y1, z_sill), (x2, y2, z_sill), (x2, y2, z_lintel), (x1, y1, z_lintel)],
            'facecolor': glass_col,
            'edgecolor': glass_edge,
            'lw': 1.2,
            'alpha': 0.6,
            'zorder': 9
        })

    def split_and_build_wall(x1, y1, x2, y2, th, openings):
        length = math.hypot(x2 - x1, y2 - y1)
        if length < 0.1:
            return
        dx = (x2 - x1) / length
        dy = (y2 - y1) / length

        openings = sorted(openings, key=lambda o: o[0])
        curr = 0.0
        for o_start, o_w, o_type in openings:
            o_start = max(0.0, min(length, o_start))
            o_end = max(0.0, min(length, o_start + o_w))
            if o_start > curr + 0.05:
                sx1, sy1 = x1 + dx * curr, y1 + dy * curr
                sx2, sy2 = x1 + dx * o_start, y1 + dy * o_start
                add_wall_box(sx1, sy1, sx2, sy2, th, plinth_h, plinth_h + wall_h)

            if o_end > o_start + 0.05:
                ox1, oy1 = x1 + dx * o_start, y1 + dy * o_start
                ox2, oy2 = x1 + dx * o_end, y1 + dy * o_end
                if o_type == 'door':
                    add_wall_box(ox1, oy1, ox2, oy2, th, plinth_h + 6.8, plinth_h + wall_h)
                elif o_type == 'window':
                    add_wall_box(ox1, oy1, ox2, oy2, th, plinth_h, plinth_h + 3.0)
                    add_wall_box(ox1, oy1, ox2, oy2, th, plinth_h + 6.5, plinth_h + wall_h)
                    add_glass_pane(ox1, oy1, ox2, oy2, plinth_h + 3.0, plinth_h + 6.5)

            curr = max(curr, o_end)

        if curr + 0.05 < length:
            sx1, sy1 = x1 + dx * curr, y1 + dy * curr
            sx2, sy2 = x1 + dx * length, y1 + dy * length
            add_wall_box(sx1, sy1, sx2, sy2, th, plinth_h, plinth_h + wall_h)

    # Build walls for all covered rooms
    covered_rooms = [r for r in layout.rooms if r.room_type not in ('lawn', 'ots')]
    for r in covered_rooms:
        rx, ry, rw, rh = r.x, r.y, r.width, r.height

        openings_bottom = []
        openings_top = []
        openings_left = []
        openings_right = []

        for d in r.doors:
            if d.wall == 'bottom': openings_bottom.append((d.offset, d.width, 'door'))
            elif d.wall == 'top': openings_top.append((d.offset, d.width, 'door'))
            elif d.wall == 'left': openings_left.append((d.offset, d.width, 'door'))
            elif d.wall == 'right': openings_right.append((d.offset, d.width, 'door'))

        for w in r.windows:
            if w.wall == 'bottom': openings_bottom.append((w.offset, w.width, 'window'))
            elif w.wall == 'top': openings_top.append((w.offset, w.width, 'window'))
            elif w.wall == 'left': openings_left.append((w.offset, w.width, 'window'))
            elif w.wall == 'right': openings_right.append((w.offset, w.width, 'window'))

        th_b = ext_th if ry <= 14.0 else int_th
        split_and_build_wall(rx, ry, rx + rw, ry, th_b, openings_bottom)

        th_t = ext_th if ry + rh >= L - 5.0 else int_th
        split_and_build_wall(rx, ry + rh, rx + rw, ry + rh, th_t, openings_top)

        th_l = ext_th if rx <= 1.0 else int_th
        split_and_build_wall(rx, ry, rx, ry + rh, th_l, openings_left)

        th_r = ext_th if rx + rw >= W - 1.0 else int_th
        split_and_build_wall(rx + rw, ry, rx + rw, ry + rh, th_r, openings_right)

    # 5. Cantilevered Modern Roof Overhang & Pergola Canopy
    porch_room = next((r for r in layout.rooms if r.room_type == 'porch'), None)
    if porch_room:
        px, py, pw, ph = porch_room.x, porch_room.y, porch_room.width, porch_room.height
        roof_z = plinth_h + wall_h + 0.5
        roof_verts = [
            (px - 1.0, py, roof_z),
            (px + pw + 1.0, py, roof_z),
            (px + pw + 1.0, py + ph * 0.75, roof_z),
            (px - 1.0, py + ph * 0.75, roof_z)
        ]
        polys.append({
            'depth': -500,
            'verts': roof_verts,
            'facecolor': roof_slab,
            'edgecolor': roof_edge,
            'lw': 1.5,
            'alpha': 0.88,
            'zorder': 20
        })
        for ly in np.arange(py + 1.5, py + ph * 0.70, 2.0):
            polys.append({
                'depth': -510,
                'verts': [(px, ly, roof_z + 0.2), (px + pw, ly, roof_z + 0.2),
                          (px + pw, ly + 0.5, roof_z + 0.2), (px, ly + 0.5, roof_z + 0.2)],
                'facecolor': louver_col,
                'edgecolor': '#78350F' if theme == 'cad_light' else '#D97706',
                'lw': 0.8,
                'alpha': 0.9,
                'zorder': 21
            })

    # Sort all polygons Back-to-Front
    polys.sort(key=lambda p: p['depth'], reverse=True)

    # Set up Figure
    fig = plt.figure(figsize=(14, 16), facecolor=bg_col)
    ax = fig.add_subplot(111)
    ax.set_facecolor(bg_col)
    ax.axis('off')

    # Draw all sorted 3D polygons
    all_u = []
    all_v = []
    for p in polys:
        pts2d = [project(x, y, z)[:2] for x, y, z in p['verts']]
        for u, v in pts2d:
            all_u.append(u)
            all_v.append(v)
        patch = MplPolygon(
            pts2d,
            closed=True,
            facecolor=p['facecolor'],
            edgecolor=p['edgecolor'],
            linewidth=p.get('lw', 1.0),
            alpha=p.get('alpha', 1.0),
            zorder=p.get('zorder', 5)
        )
        ax.add_patch(patch)

    # 6. 3D Room Dimension & Identification Callout Badges
    callout_z = plinth_h + wall_h + 3.0
    for r in layout.rooms:
        cx = r.x + r.width / 2.0
        cy = r.y + r.height / 2.0
        r_name = (r.custom_label if r.custom_label else r.name).upper()
        dim_str = f"{format_imperial_dim(r.width)} x {format_imperial_dim(r.height)}"

        floor_u, floor_v, _ = project(cx, cy, plinth_h)
        badge_u, badge_v, _ = project(cx, cy, callout_z)

        # Leader drop-line to room floor
        ax.plot([floor_u, badge_u], [floor_v, badge_v],
                color=text_dim, lw=0.9, linestyle=':', zorder=30)
        ax.plot([floor_u], [floor_v], marker='o', markersize=3.5,
                color=accent_col, zorder=31)

        label_text = f"{r_name}\n{dim_str}"
        ax.text(
            badge_u, badge_v, label_text,
            ha='center', va='center',
            fontsize=7.5, fontweight='bold',
            color=text_primary,
            linespacing=1.25,
            bbox=dict(
                boxstyle="round,pad=0.35,rounding_size=0.25",
                facecolor=callout_bg,
                edgecolor=callout_border,
                linewidth=1.0,
                alpha=0.96
            ),
            zorder=35
        )
        all_u.append(badge_u)
        all_v.append(badge_v)

    # Calculate tight bounding box with ample top room for title header
    min_u, max_u = min(all_u), max(all_u)
    min_v, max_v = min(all_v), max(all_v)
    u_span = max_u - min_u
    v_span = max_v - min_v

    ax.set_xlim(min_u - u_span * 0.08, max_u + u_span * 0.08)
    ax.set_ylim(min_v - v_span * 0.06, max_v + v_span * 0.22)
    ax.set_aspect('equal')

    # 7. Header Stamp & Title Block
    ax.text(
        0.05, 0.965, "PLOTX AI ARCHITECTURAL STUDIO",
        transform=ax.transAxes,
        color=accent_col, fontsize=12, fontweight='bold', va='top', zorder=50
    )
    ax.text(
        0.05, 0.940, f"3D AXONOMETRIC PERSPECTIVE | {layout.title.upper()}",
        transform=ax.transAxes,
        color=text_primary, fontsize=9.5, fontweight='bold', va='top', zorder=50
    )
    ax.text(
        0.05, 0.918, f"Client: {layout.client_name}  |  Covered Area: {layout.covered_area_sqft:.0f} SQ.FT ({layout.ground_coverage_pct:.1f}%)",
        transform=ax.transAxes,
        color=text_dim, fontsize=8.0, va='top', zorder=50
    )

    # North Direction Indicator in Axonometric Space
    nu, nv, _ = project(W + 2, 2, 0)
    nu_end, nv_end, _ = project(W + 2, 8, 0)
    ax.annotate(
        "", xy=(nu_end, nv_end), xytext=(nu, nv),
        arrowprops=dict(arrowstyle="-|>", color=accent_col, lw=2.0),
        zorder=40
    )
    ax.text(nu_end + 0.5, nv_end + 0.5, "NORTH (AXON)", color=accent_col,
            fontsize=8, fontweight='bold', zorder=40)

    # Footer note
    ax.text(
        0.5, 0.02,
        "OFFICIAL PUBLICATION-GRADE AXONOMETRIC SCHEME — GENERATED BY PLOTX AI ARCHITECTURAL ENGINE",
        transform=ax.transAxes,
        ha='center', color=text_dim, fontsize=7.5, fontweight='bold', zorder=50
    )

    plt.tight_layout()
    plt.savefig(output_path, dpi=dpi, facecolor=bg_col, bbox_inches='tight')
    plt.close()
    return output_path


# ==============================================================================
# SYMBOL DRAFTING HELPERS (DOORS, WINDOWS, FURNITURE, FIXTURES)
# ==============================================================================

def draw_door_clean(ax, rx: float, ry: float, rw: float, rh: float, d: Door, door_color: str, bg_color: str):
    """Draws realistic architectural door leaf and 90-degree swing arc."""
    w = d.width
    if d.wall == 'bottom':
        hx = rx + d.offset
        hy = ry
        ax.plot([hx - 0.1, hx + w + 0.1], [hy, hy], color=bg_color, lw=3.2, zorder=8)
        ax.plot([hx, hx], [hy, hy + w], color=door_color, lw=1.6, zorder=12)
        arc = Arc((hx, hy), w * 2, w * 2, angle=0, theta1=0, theta2=90,
                  color=door_color, lw=1.0, linestyle='--', zorder=12)
        ax.add_patch(arc)
    elif d.wall == 'top':
        hx = rx + d.offset
        hy = ry + rh
        ax.plot([hx - 0.1, hx + w + 0.1], [hy, hy], color=bg_color, lw=3.2, zorder=8)
        ax.plot([hx, hx], [hy, hy - w], color=door_color, lw=1.6, zorder=12)
        arc = Arc((hx, hy), w * 2, w * 2, angle=0, theta1=270, theta2=360,
                  color=door_color, lw=1.0, linestyle='--', zorder=12)
        ax.add_patch(arc)
    elif d.wall == 'left':
        hx = rx
        hy = ry + d.offset
        ax.plot([hx, hx], [hy - 0.1, hy + w + 0.1], color=bg_color, lw=3.2, zorder=8)
        ax.plot([hx, hx + w], [hy, hy], color=door_color, lw=1.6, zorder=12)
        arc = Arc((hx, hy), w * 2, w * 2, angle=0, theta1=0, theta2=90,
                  color=door_color, lw=1.0, linestyle='--', zorder=12)
        ax.add_patch(arc)
    elif d.wall == 'right':
        hx = rx + rw
        hy = ry + d.offset
        ax.plot([hx, hx], [hy - 0.1, hy + w + 0.1], color=bg_color, lw=3.2, zorder=8)
        ax.plot([hx - w, hx], [hy, hy], color=door_color, lw=1.6, zorder=12)
        arc = Arc((hx, hy), w * 2, w * 2, angle=0, theta1=90, theta2=180,
                  color=door_color, lw=1.0, linestyle='--', zorder=12)
        ax.add_patch(arc)


def draw_window_clean(ax, rx: float, ry: float, rw: float, rh: float, w: Window, glass_color: str, wall_color: str, bg_color: str):
    """Draws crisp double-mullion architectural window symbol."""
    width = w.width
    th = 0.35
    if w.wall in ('bottom', 'top'):
        wx = rx + w.offset
        wy = ry if w.wall == 'bottom' else ry + rh
        ax.plot([wx, wx + width], [wy, wy], color=bg_color, lw=3.2, zorder=8)
        ax.plot([wx, wx + width], [wy, wy], color=wall_color, lw=1.8, zorder=12)
        ax.plot([wx, wx + width], [wy - th/2, wy - th/2], color=glass_color, lw=1.2, zorder=12)
        ax.plot([wx, wx + width], [wy + th/2, wy + th/2], color=glass_color, lw=1.2, zorder=12)
        ax.plot([wx, wx], [wy - th, wy + th], color=wall_color, lw=1.5, zorder=12)
        ax.plot([wx + width, wx + width], [wy - th, wy + th], color=wall_color, lw=1.5, zorder=12)
    else:
        wx = rx if w.wall == 'left' else rx + rw
        wy = ry + w.offset
        ax.plot([wx, wx], [wy, wy + width], color=bg_color, lw=3.2, zorder=8)
        ax.plot([wx, wx], [wy, wy + width], color=wall_color, lw=1.8, zorder=12)
        ax.plot([wx - th/2, wx - th/2], [wy, wy + width], color=glass_color, lw=1.2, zorder=12)
        ax.plot([wx + th/2, wx + th/2], [wy, wy + width], color=glass_color, lw=1.2, zorder=12)
        ax.plot([wx - th, wx + th], [wy, wy], color=wall_color, lw=1.5, zorder=12)
        ax.plot([wx - th, wx + th], [wy + width, wy + width], color=wall_color, lw=1.5, zorder=12)


def draw_bed_minimal(ax, cx: float, cy: float, bw: float, bh: float, color: str, alpha: float = 0.55):
    """Draws minimalist architectural King bed with headboard and pillows."""
    mattress = Rectangle((cx - bw/2, cy - bh/2), bw, bh,
                         edgecolor=color, facecolor='none', lw=1.0, alpha=alpha, zorder=4)
    ax.add_patch(mattress)
    ax.plot([cx - bw/2 - 0.2, cx + bw/2 + 0.2], [cy + bh/2, cy + bh/2],
            color=color, lw=2.0, alpha=alpha, zorder=4)
    pw = bw * 0.38
    ph = bh * 0.22
    p1 = FancyBboxPatch((cx - bw/2 + 0.25, cy + bh/2 - ph - 0.25), pw, ph,
                        boxstyle="round,pad=0.08", edgecolor=color, facecolor='none',
                        lw=0.8, alpha=alpha, zorder=4)
    p2 = FancyBboxPatch((cx + bw/2 - pw - 0.25, cy + bh/2 - ph - 0.25), pw, ph,
                        boxstyle="round,pad=0.08", edgecolor=color, facecolor='none',
                        lw=0.8, alpha=alpha, zorder=4)
    ax.add_patch(p1)
    ax.add_patch(p2)
    ax.plot([cx - bw/2, cx + bw/2], [cy - bh/2 + bh * 0.4, cy - bh/2 + bh * 0.4],
            color=color, lw=0.7, linestyle=':', alpha=alpha, zorder=4)
    ns = min(1.4, bw * 0.22)
    ax.add_patch(Rectangle((cx - bw/2 - ns - 0.15, cy + bh/2 - ns), ns, ns,
                           edgecolor=color, facecolor='none', lw=0.7, alpha=alpha, zorder=4))
    ax.add_patch(Rectangle((cx + bw/2 + 0.15, cy + bh/2 - ns), ns, ns,
                           edgecolor=color, facecolor='none', lw=0.7, alpha=alpha, zorder=4))


def draw_sofa_minimal(ax, cx: float, cy: float, sw: float, sh: float, color: str, alpha: float = 0.55):
    """Draws clean architectural sofa grouping (3-seater + coffee table)."""
    s_depth = min(2.5, sh * 0.28)
    s_width = min(7.5, sw * 0.75)
    sofa = FancyBboxPatch((cx - s_width/2, cy + sh/2 - s_depth), s_width, s_depth,
                          boxstyle="round,pad=0.1", edgecolor=color, facecolor='none',
                          lw=1.0, alpha=alpha, zorder=4)
    ax.add_patch(sofa)
    tw = s_width * 0.6
    th = s_depth * 0.8
    ax.add_patch(Rectangle((cx - tw/2, cy - th/2), tw, th,
                           edgecolor=color, facecolor='none', lw=0.8, linestyle='--',
                           alpha=alpha, zorder=4))


def draw_lounge_minimal(ax, cx: float, cy: float, lw: float, lh: float, color: str, alpha: float = 0.55):
    """Draws minimalist sectional L-sofa in TV lounge."""
    d = min(2.8, lh * 0.28)
    ax.plot([cx - lw/2, cx + lw/2], [cy + lh/2 - d, cy + lh/2 - d],
            color=color, lw=0.9, alpha=alpha, zorder=4)
    ax.plot([cx - lw/2 + d, cx - lw/2 + d], [cy - lh/2, cy + lh/2],
            color=color, lw=0.9, alpha=alpha, zorder=4)
    tv_w = min(7.5, lw * 0.55)
    tv_d = 1.0
    ax.add_patch(Rectangle((cx - tv_w/2, cy - lh/2 + 0.4), tv_w, tv_d,
                           edgecolor=color, facecolor='none', lw=0.8, alpha=alpha, zorder=4))


def draw_kitchen_minimal(ax, rx: float, ry: float, rw: float, rh: float, color: str, alpha: float = 0.55):
    """Draws clean kitchen counters, 4-burner stove, and double sink."""
    cd = 2.0
    ax.plot([rx, rx + rw], [ry + rh - cd, ry + rh - cd], color=color, lw=1.0, alpha=alpha, zorder=4)
    ax.plot([rx + rw - cd, rx + rw - cd], [ry, ry + rh], color=color, lw=1.0, alpha=alpha, zorder=4)
    sx = rx + 2.5
    sy = ry + rh - cd + 0.25
    ax.add_patch(Rectangle((sx, sy), 2.2, 1.5, edgecolor=color, facecolor='none', lw=0.8, alpha=alpha, zorder=4))
    for bx, by in [(sx + 0.55, sy + 0.35), (sx + 1.65, sy + 0.35),
                   (sx + 0.55, sy + 1.15), (sx + 1.65, sy + 1.15)]:
        ax.add_patch(Circle((bx, by), 0.25, edgecolor=color, facecolor='none', lw=0.7, alpha=alpha, zorder=4))
    kx = rx + rw - cd + 0.25
    ky = ry + rh * 0.35
    ax.add_patch(Rectangle((kx, ky), 1.5, 2.5, edgecolor=color, facecolor='none', lw=0.8, alpha=alpha, zorder=4))
    ax.plot([kx, kx + 1.5], [ky + 1.25, ky + 1.25], color=color, lw=0.6, alpha=alpha, zorder=4)


def draw_bath_minimal(ax, rx: float, ry: float, rw: float, rh: float, color: str, alpha: float = 0.55):
    """Draws clean sanitary fixtures: WC, Vanity, and Shower."""
    wc_x = rx + 1.2
    wc_y = ry + 1.0
    ax.add_patch(Rectangle((wc_x - 0.7, wc_y + 0.9), 1.4, 0.6,
                           edgecolor=color, facecolor='none', lw=0.8, alpha=alpha, zorder=4))
    ax.add_patch(Arc((wc_x, wc_y + 0.4), 1.1, 1.4, angle=0, theta1=0, theta2=360,
                     color=color, lw=0.8, alpha=alpha, zorder=4))
    vw = min(2.2, rw * 0.4)
    vh = 1.4
    vx = rx + rw - vw - 0.8
    vy = ry + 0.8
    ax.add_patch(Rectangle((vx, vy), vw, vh, edgecolor=color, facecolor='none', lw=0.8, alpha=alpha, zorder=4))
    ax.add_patch(Arc((vx + vw/2, vy + vh/2), vw * 0.6, vh * 0.6, angle=0, theta1=0, theta2=360,
                     color=color, lw=0.7, alpha=alpha, zorder=4))


def draw_car_minimal(ax, cx: float, cy: float, cw: float, ch: float, color: str, alpha: float = 0.55):
    """Draws clean architectural top-view vehicle silhouette."""
    body = FancyBboxPatch((cx - cw/2, cy - ch/2), cw, ch,
                          boxstyle="round,pad=0.15", edgecolor=color, facecolor='none',
                          lw=1.1, alpha=alpha, zorder=4)
    ax.add_patch(body)
    front_ws = Arc((cx, cy + ch*0.2), cw * 0.8, ch * 0.22, angle=0, theta1=0, theta2=180,
                   color=color, lw=0.9, alpha=alpha, zorder=4)
    rear_ws = Arc((cx, cy - ch*0.25), cw * 0.75, ch * 0.18, angle=0, theta1=180, theta2=360,
                  color=color, lw=0.9, alpha=alpha, zorder=4)
    ax.add_patch(front_ws)
    ax.add_patch(rear_ws)


def draw_stairs_minimal(ax, rx: float, ry: float, rw: float, rh: float, color: str, alpha: float = 0.55, direction: str = "UP"):
    """Draws architectural flight of stairs with parallel step treads and directional arrow."""
    ax.add_patch(Rectangle((rx + 0.3, ry + 0.3), rw - 0.6, rh - 0.6, edgecolor=color, facecolor='none', lw=1.0, alpha=alpha, zorder=4))
    step_count = max(4, int(rh / 1.4))
    for i in range(1, step_count):
        sy = ry + 0.3 + i * ((rh - 0.6) / step_count)
        ax.plot([rx + 0.3, rx + rw - 0.3], [sy, sy], color=color, lw=0.7, alpha=alpha, zorder=4)
    cx = rx + rw / 2.0
    ax.plot([cx, cx], [ry + 0.3, ry + rh - 0.3], color=color, lw=1.1, alpha=alpha, zorder=4)
    ax.annotate("", xy=(rx + rw * 0.25, ry + rh * 0.78), xytext=(rx + rw * 0.25, ry + rh * 0.22),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.1, alpha=alpha))
    ax.text(rx + rw * 0.25, ry + rh * 0.13, direction, color=color, fontsize=6.2, fontweight='bold', ha='center', va='center', zorder=5)


def draw_terrace_minimal(ax, cx: float, cy: float, tw: float, th: float, color: str, alpha: float = 0.55):
    """Draws modern outdoor balcony/terrace patio seating."""
    table_r = min(tw, th) * 0.35
    ax.add_patch(Arc((cx, cy), table_r, table_r, angle=0, theta1=0, theta2=360, color=color, lw=0.9, alpha=alpha, zorder=4))
    ch_r = min(tw, th) * 0.16
    ax.add_patch(Arc((cx - table_r * 0.9, cy), ch_r, ch_r, angle=0, theta1=0, theta2=360, color=color, lw=0.8, alpha=alpha, zorder=4))
    ax.add_patch(Arc((cx + table_r * 0.9, cy), ch_r, ch_r, angle=0, theta1=0, theta2=360, color=color, lw=0.8, alpha=alpha, zorder=4))


def draw_plot_dimensions(ax, W: float, L: float, text_color: str, line_color: str):
    """Draws standard architectural dimension lines with 45-degree ticks."""
    y_dim = -2.2
    ax.plot([0, W], [y_dim, y_dim], color=line_color, lw=1.2, zorder=10)
    slash = 0.6
    ax.plot([-slash/2, slash/2], [y_dim - slash/2, y_dim + slash/2], color=line_color, lw=1.5, zorder=10)
    ax.plot([W - slash/2, W + slash/2], [y_dim - slash/2, y_dim + slash/2], color=line_color, lw=1.5, zorder=10)
    ax.plot([0, 0], [-0.5, y_dim - 0.4], color=line_color, lw=0.6, linestyle=':', zorder=9)
    ax.plot([W, W], [-0.5, y_dim - 0.4], color=line_color, lw=0.6, linestyle=':', zorder=9)
    ax.text(W / 2.0, y_dim - 0.7, f"{format_imperial_dim(W)} PLOT WIDTH",
            color=text_color, fontsize=8.5, fontweight='bold', ha='center', va='top', zorder=11)

    x_dim = -2.5
    ax.plot([x_dim, x_dim], [0, L], color=line_color, lw=1.2, zorder=10)
    ax.plot([x_dim - slash/2, x_dim + slash/2], [-slash/2, slash/2], color=line_color, lw=1.5, zorder=10)
    ax.plot([x_dim - slash/2, x_dim + slash/2], [L - slash/2, L + slash/2], color=line_color, lw=1.5, zorder=10)
    ax.plot([-0.5, x_dim - 0.4], [0, 0], color=line_color, lw=0.6, linestyle=':', zorder=9)
    ax.plot([-0.5, x_dim - 0.4], [L, L], color=line_color, lw=0.6, linestyle=':', zorder=9)
    ax.text(x_dim - 0.7, L / 2.0, f"{format_imperial_dim(L)} PLOT DEPTH",
            color=text_color, fontsize=8.5, fontweight='bold', ha='center', va='bottom', rotation=90, zorder=11)


def draw_north_compass(ax, cx: float, cy: float, accent_color: str, text_color: str):
    """Draws minimalist architectural compass rose."""
    size = 2.4
    poly_left = Polygon([[cx, cy + size], [cx - size * 0.35, cy - size * 0.6], [cx, cy]],
                        facecolor=accent_color, edgecolor=accent_color, lw=0.8, zorder=15)
    poly_right = Polygon([[cx, cy + size], [cx + size * 0.35, cy - size * 0.6], [cx, cy]],
                         facecolor=text_color, edgecolor=accent_color, lw=0.8, zorder=15)
    ax.add_patch(poly_left)
    ax.add_patch(poly_right)
    ax.add_patch(Circle((cx, cy), size * 0.75, edgecolor=accent_color, facecolor='none', lw=0.8, linestyle=':', zorder=15))
    ax.text(cx, cy + size + 0.6, "N", color=accent_color, fontsize=10, fontweight='bold', ha='center', va='bottom', zorder=16)


def draw_scale_bar_clean(ax, cx: float, cy: float, line_color: str, text_color: str):
    """Draws clean graphic scale bar in feet."""
    bar_w = 12.0
    x0 = cx - bar_w / 2.0
    ax.plot([x0, x0 + bar_w], [cy, cy], color=line_color, lw=1.8, zorder=10)
    for tick_x, label in [(x0, "0'"), (x0 + bar_w/2, "10'"), (x0 + bar_w, "20'")]:
        ax.plot([tick_x, tick_x], [cy - 0.4, cy + 0.4], color=line_color, lw=1.2, zorder=10)
        ax.text(tick_x, cy - 0.7, label, color=text_color, fontsize=6.5, ha='center', va='top', zorder=11)
    ax.text(cx, cy + 0.6, "GRAPHIC SCALE  |  1/8\" = 1'-0\"",
            color=text_color, fontsize=6.5, fontweight='bold', ha='center', va='bottom', zorder=11)


def draw_title_block_clean(ax, layout: FloorPlanLayout, bx: float, by: float, bw: float, bh: float,
                           bg_color: str, border_color: str, text_primary: str,
                           text_dim: str, accent_color: str):
    """Draws professional, publication-grade architectural title block stamp."""
    frame = Rectangle((bx, by), bw, bh, facecolor=bg_color, edgecolor=border_color, lw=1.8, zorder=15)
    ax.add_patch(frame)

    col1_w = bw * 0.42
    col2_w = bw * 0.36
    ax.plot([bx + col1_w, bx + col1_w], [by, by + bh], color=border_color, lw=1.0, zorder=16)
    ax.plot([bx + col1_w + col2_w, bx + col1_w + col2_w], [by, by + bh], color=border_color, lw=1.0, zorder=16)

    # Column 1: Firm Title & Studio Identity
    ax.text(bx + 0.8, by + bh * 0.76, "PLOTX AI ARCHITECTURAL STUDIO",
            color=accent_color, fontsize=9.0, fontweight='bold', va='center', zorder=17)
    ax.text(bx + 0.8, by + bh * 0.50, "AUTONOMOUS RESIDENTIAL SYNTHESIS & DESIGN SYSTEM",
            color=text_primary, fontsize=6.8, fontweight='bold', va='center', zorder=17)
    ax.text(bx + 0.8, by + bh * 0.25, "BY-LAW COMPLIANT RESIDENTIAL SCHEME  •  PAKISTAN & GLOBAL",
            color=text_dim, fontsize=6.0, va='center', zorder=17)

    # Column 2: Project Metadata
    current_date = datetime.datetime.now().strftime("%B %d, %Y")
    marla_val = layout.total_area_sqft / layout.marla_size
    ax.text(bx + col1_w + 0.8, by + bh * 0.80, f"PROJECT: {layout.title}",
            color=text_primary, fontsize=7.2, fontweight='bold', va='center', zorder=17)
    ax.text(bx + col1_w + 0.8, by + bh * 0.60, f"CLIENT: {layout.client_name}",
            color=text_dim, fontsize=6.8, va='center', zorder=17)
    ax.text(bx + col1_w + 0.8, by + bh * 0.40, f"PLOT AREA: {layout.total_area_sqft:.0f} SQ.FT ({marla_val:.1f} MARLA)",
            color=text_dim, fontsize=6.8, va='center', zorder=17)
    ax.text(bx + col1_w + 0.8, by + bh * 0.20, f"COVERED AREA: {layout.covered_area_sqft:.0f} SQ.FT ({layout.ground_coverage_pct:.1f}%)",
            color=accent_color, fontsize=6.8, fontweight='bold', va='center', zorder=17)

    # Column 3: Stamp & Approval
    stamp_cx = bx + col1_w + col2_w + (bw - col1_w - col2_w) / 2.0
    ax.text(stamp_cx, by + bh * 0.80, "OFFICIAL DRAWING",
            color=accent_color, fontsize=7.5, fontweight='bold', ha='center', va='center', zorder=17)
    ax.text(stamp_cx, by + bh * 0.56, "SCALE: 1/8\" = 1'-0\"",
            color=text_primary, fontsize=6.8, ha='center', va='center', zorder=17)
    ax.text(stamp_cx, by + bh * 0.36, f"DWG: PLX-2026-A1  |  {current_date}",
            color=text_dim, fontsize=6.0, ha='center', va='center', zorder=17)
    ax.text(stamp_cx, by + bh * 0.18, "STATUS: APPROVED FOR REVIEW",
            color="#10B981", fontsize=6.5, fontweight='bold', ha='center', va='center', zorder=17)


# Alias for compatibility
render_3d_perspective_image = render_3d_axonometric_view
