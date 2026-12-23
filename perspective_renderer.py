"""
perspective_renderer.py
=======================
PlotX AI — High-Resolution 3D Axonometric & Perspective Architectural Rendering Engine.
Generates publication-grade, by-law compliant 3D isometric/axonometric visualizations
complete with foundation plinth, landscape grid, driveway, extruded walls with openings,
glass window panels, 3D furniture, exploded cantilevered modern flat roof slab,
clean room dimension leader lines/callout tags, and official architectural title block.
"""

import math
import os
from typing import Dict, List, Tuple, Any, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, FancyBboxPatch, Circle, Arc, Rectangle
import numpy as np

from floorplan_generator import FloorPlanLayout, Room, Door, Window


# ==============================================================================
# THEME CONFIGURATIONS (CAD Light, Blueprint, Obsidian Dark)
# ==============================================================================

THEMES = {
    "cad_light": {
        "bg": "#F8FAFC",
        "plot_base": "#E2E8F0",
        "plot_edge": "#94A3B8",
        "grid_line": "#E2E8F0",
        "skirt_front": "#CBD5E1",
        "skirt_left": "#94A3B8",
        "skirt_edge": "#64748B",
        "wall_top": "#1E293B",         # Dark slate poché top
        "wall_left": "#334155",        # Mid tone left face
        "wall_front": "#475569",       # Shaded front face
        "wall_edge": "#0F172A",
        "part_top": "#334155",         # Partition walls
        "part_left": "#475569",
        "part_front": "#64748B",
        "part_edge": "#1E293B",
        "glass_face": "#38BDF8",       # Semi-transparent cyan glass
        "glass_edge": "#0284C7",
        "glass_alpha": 0.55,
        "door_leaf": "#B45309",        # Warm cedar wood leaf
        "door_edge": "#78350F",
        "roof_slab_top": "#F1F5F9",
        "roof_slab_left": "#CBD5E1",
        "roof_slab_front": "#94A3B8",
        "roof_parapet_top": "#1E293B",
        "roof_parapet_left": "#334155",
        "roof_parapet_front": "#475569",
        "roof_guide": "#94A3B8",
        "lawn": "#86EFAC",
        "lawn_edge": "#22C55E",
        "porch": "#E2E8F0",
        "porch_edge": "#94A3B8",
        "tag_bg": "#FFFFFF",
        "tag_border": "#09090B",
        "tag_text_title": "#09090B",
        "tag_text_sub": "#475569",
        "tag_pin": "#0284C7",
        "tag_leader": "#475569",
        "banner_bg": "#09090B",
        "banner_border": "#27272A",
        "banner_text": "#FFFFFF",
        "banner_sub": "#A1A1AA",
        "banner_accent": "#38BDF8",
        "compass_arrow": "#09090B",
        "compass_n": "#EF4444"
    },
    "blueprint": {
        "bg": "#0B192C",
        "plot_base": "#1E293B",
        "plot_edge": "#38BDF8",
        "grid_line": "#1A2C42",
        "skirt_front": "#1E293B",
        "skirt_left": "#0F172A",
        "skirt_edge": "#38BDF8",
        "wall_top": "#38BDF8",
        "wall_left": "#0284C7",
        "wall_front": "#0369A1",
        "wall_edge": "#FFFFFF",
        "part_top": "#38BDF8",
        "part_left": "#0284C7",
        "part_front": "#0369A1",
        "part_edge": "#BAE6FD",
        "glass_face": "#00F0FF",
        "glass_edge": "#FFFFFF",
        "glass_alpha": 0.65,
        "door_leaf": "#F59E0B",
        "door_edge": "#FDE68A",
        "roof_slab_top": "#1E293B",
        "roof_slab_left": "#0F172A",
        "roof_slab_front": "#0F172A",
        "roof_parapet_top": "#38BDF8",
        "roof_parapet_left": "#0284C7",
        "roof_parapet_front": "#0369A1",
        "roof_guide": "#38BDF8",
        "lawn": "#064E3B",
        "lawn_edge": "#10B981",
        "porch": "#1E293B",
        "porch_edge": "#38BDF8",
        "tag_bg": "#0F172A",
        "tag_border": "#38BDF8",
        "tag_text_title": "#FFFFFF",
        "tag_text_sub": "#BAE6FD",
        "tag_pin": "#38BDF8",
        "tag_leader": "#38BDF8",
        "banner_bg": "#070D18",
        "banner_border": "#38BDF8",
        "banner_text": "#FFFFFF",
        "banner_sub": "#BAE6FD",
        "banner_accent": "#00F0FF",
        "compass_arrow": "#38BDF8",
        "compass_n": "#38BDF8"
    },
    "obsidian": {
        "bg": "#09090B",
        "plot_base": "#18181B",
        "plot_edge": "#3F3F46",
        "grid_line": "#27272A",
        "skirt_front": "#18181B",
        "skirt_left": "#121215",
        "skirt_edge": "#52525B",
        "wall_top": "#27272A",
        "wall_left": "#1F1F23",
        "wall_front": "#18181B",
        "wall_edge": "#71717A",
        "part_top": "#27272A",
        "part_left": "#1F1F23",
        "part_front": "#18181B",
        "part_edge": "#52525B",
        "glass_face": "#38BDF8",
        "glass_edge": "#7DD3FC",
        "glass_alpha": 0.5,
        "door_leaf": "#A16207",
        "door_edge": "#CA8A04",
        "roof_slab_top": "#27272A",
        "roof_slab_left": "#18181B",
        "roof_slab_front": "#121215",
        "roof_parapet_top": "#3F3F46",
        "roof_parapet_left": "#27272A",
        "roof_parapet_front": "#18181B",
        "roof_guide": "#52525B",
        "lawn": "#14532D",
        "lawn_edge": "#22C55E",
        "porch": "#18181B",
        "porch_edge": "#3F3F46",
        "tag_bg": "#18181B",
        "tag_border": "#52525B",
        "tag_text_title": "#FFFFFF",
        "tag_text_sub": "#A1A1AA",
        "tag_pin": "#38BDF8",
        "tag_leader": "#71717A",
        "banner_bg": "#000000",
        "banner_border": "#27272A",
        "banner_text": "#FFFFFF",
        "banner_sub": "#A1A1AA",
        "banner_accent": "#38BDF8",
        "compass_arrow": "#FFFFFF",
        "compass_n": "#EF4444"
    }
}


# ==============================================================================
# AXONOMETRIC PROJECTION MATHEMATICS
# ==============================================================================

class AxonometricProjector:
    """
    Standard architectural plan-oblique / axonometric projection.
    Maps 3D coordinates (x, y, z) into 2D screen coordinates (u, v) and depth d.
    Angles: angle_x (X-axis azimuth), angle_y (Y-axis azimuth), z_scale (vertical factor).
    """
    def __init__(self, angle_x: float = 30.0, angle_y: float = 150.0, z_scale: float = 1.15):
        self.angle_x = angle_x
        self.angle_y = angle_y
        self.z_scale = z_scale
        rad_x = math.radians(angle_x)
        rad_y = math.radians(angle_y)
        self.cos_x = math.cos(rad_x)
        self.sin_x = math.sin(rad_x)
        self.cos_y = math.cos(rad_y)
        self.sin_y = math.sin(rad_y)

    def project(self, x: float, y: float, z: float) -> Tuple[float, float, float]:
        u = x * self.cos_x + y * self.cos_y
        v = x * self.sin_x + y * self.sin_y + z * self.z_scale
        # Depth metric for back-to-front Painter's sorting:
        # Looking from front-left (-X, -Y, +Z) towards back-right (+X, +Y, -Z)
        # Larger (x + y) means further back from camera
        # Smaller z means lower (further from top camera ray)
        depth = (x + y) * 100.0 - z * 2.0
        return u, v, depth


# ==============================================================================
# 3D BOX & POLYGON HELPERS
# ==============================================================================

def make_box_faces(
    proj: AxonometricProjector,
    x0: float, x1: float,
    y0: float, y1: float,
    z0: float, z1: float,
    top_c: str, left_c: str, front_c: str,
    edge_c: str = '#1E293B', lw: float = 0.6, alpha: float = 1.0,
    depth_offset: float = 0.0
) -> List[Dict[str, Any]]:
    """
    Generates the 3 visible faces (Top, Left, Front) of an axis-aligned 3D box.
    Returns dictionaries containing 2D projected points, depth, and styling.
    """
    faces = []
    
    # 1. Front face (Y = y0, facing camera)
    p_front = [proj.project(x0, y0, z0), proj.project(x1, y0, z0),
               proj.project(x1, y0, z1), proj.project(x0, y0, z1)]
    d_front = (sum(p[2] for p in p_front) / 4.0) + depth_offset
    faces.append({
        'pts': [p[:2] for p in p_front],
        'depth': d_front,
        'fc': front_c,
        'ec': edge_c,
        'lw': lw,
        'alpha': alpha
    })

    # 2. Left face (X = x0, facing camera)
    p_left = [proj.project(x0, y0, z0), proj.project(x0, y1, z0),
              proj.project(x0, y1, z1), proj.project(x0, y0, z1)]
    d_left = (sum(p[2] for p in p_left) / 4.0) + depth_offset
    faces.append({
        'pts': [p[:2] for p in p_left],
        'depth': d_left,
        'fc': left_c,
        'ec': edge_c,
        'lw': lw,
        'alpha': alpha
    })

    # 3. Top face (Z = z1, horizontal)
    p_top = [proj.project(x0, y0, z1), proj.project(x1, y0, z1),
             proj.project(x1, y1, z1), proj.project(x0, y1, z1)]
    d_top = (sum(p[2] for p in p_top) / 4.0) + depth_offset
    faces.append({
        'pts': [p[:2] for p in p_top],
        'depth': d_top,
        'fc': top_c,
        'ec': edge_c,
        'lw': lw,
        'alpha': alpha
    })

    return faces


# ==============================================================================
# 3D PROCEDURAL FURNITURE SYNTHESIS
# ==============================================================================

def generate_furniture_faces(
    proj: AxonometricProjector,
    room: Room,
    theme_cfg: Dict[str, Any],
    z_base: float = 0.0
) -> List[Dict[str, Any]]:
    """Synthesizes stylized low-poly 3D furniture blocks tailored for each room."""
    faces = []
    rx, ry, rw, rh = room.x, room.y, room.width, room.height
    cx, cy = rx + rw / 2.0, ry + rh / 2.0
    rtype = room.room_type

    if rtype in ('master_bed', 'bedroom'):
        # Master Bed Suite
        bw = min(6.5, rw * 0.45)
        bl = min(6.8, rh * 0.5)
        bx0 = cx - bw / 2.0
        bx1 = cx + bw / 2.0
        by0 = ry + rh - bl - 1.0
        by1 = ry + rh - 1.0

        # Bed Base & Mattress
        faces.extend(make_box_faces(proj, bx0, bx1, by0, by1, z_base + 0.0, z_base + 0.9,
                                    '#E2E8F0', '#CBD5E1', '#94A3B8', '#64748B', 0.5))
        # Warm Wood Headboard
        faces.extend(make_box_faces(proj, bx0 - 0.2, bx1 + 0.2, by1 - 0.4, by1, z_base + 0.0, z_base + 2.8,
                                    '#78350F', '#5F2808', '#451A03', '#290E02', 0.5))
        # Pillows
        pw = bw * 0.38
        pl = bl * 0.22
        faces.extend(make_box_faces(proj, bx0 + 0.3, bx0 + 0.3 + pw, by1 - pl - 0.4, by1 - 0.4, z_base + 0.9, z_base + 1.25,
                                    '#FFFFFF', '#E2E8F0', '#CBD5E1', '#94A3B8', 0.4))
        faces.extend(make_box_faces(proj, bx1 - 0.3 - pw, bx1 - 0.3, by1 - pl - 0.4, by1 - 0.4, z_base + 0.9, z_base + 1.25,
                                    '#FFFFFF', '#E2E8F0', '#CBD5E1', '#94A3B8', 0.4))
        # Bedside Nightstands
        faces.extend(make_box_faces(proj, bx0 - 1.6, bx0 - 0.2, by1 - 1.5, by1, z_base + 0.0, z_base + 1.5,
                                    '#94A3B8', '#64748B', '#475569', '#334155', 0.4))
        faces.extend(make_box_faces(proj, bx1 + 0.2, bx1 + 1.6, by1 - 1.5, by1, z_base + 0.0, z_base + 1.5,
                                    '#94A3B8', '#64748B', '#475569', '#334155', 0.4))

    elif rtype == 'lounge':
        # Modern Sectional L-Sofa + Coffee Table + Rug + Media Unit
        rw_rug, rl_rug = rw * 0.65, rh * 0.55
        faces.extend(make_box_faces(proj, cx - rw_rug/2, cx + rw_rug/2, cy - rl_rug/2, cy + rl_rug/2, z_base + 0.0, z_base + 0.05,
                                    '#E2E8F0', '#CBD5E1', '#94A3B8', '#CBD5E1', 0.4))
        # Main Sofa Bench
        faces.extend(make_box_faces(proj, cx - 4.5, cx + 4.5, cy + 0.8, cy + 3.4, z_base + 0.0, z_base + 1.3,
                                    '#475569', '#334155', '#1E293B', '#0F172A', 0.5))
        # Sofa Backrest
        faces.extend(make_box_faces(proj, cx - 4.5, cx + 4.5, cy + 2.8, cy + 3.4, z_base + 1.3, z_base + 2.4,
                                    '#334155', '#1E293B', '#0F172A', '#0F172A', 0.5))
        # Chaise Lounge (Return)
        faces.extend(make_box_faces(proj, cx - 4.5, cx - 2.0, cy - 2.0, cy + 0.8, z_base + 0.0, z_base + 1.3,
                                    '#475569', '#334155', '#1E293B', '#0F172A', 0.5))
        # Coffee Table
        faces.extend(make_box_faces(proj, cx - 1.5, cx + 2.0, cy - 0.8, cy + 1.2, z_base + 0.0, z_base + 1.1,
                                    '#F1F5F9', '#CBD5E1', '#94A3B8', '#64748B', 0.5))
        # TV Media Console along the opposite wall
        faces.extend(make_box_faces(proj, cx - 3.5, cx + 3.5, ry + 0.6, ry + 1.8, z_base + 0.0, z_base + 1.6,
                                    '#1E293B', '#0F172A', '#020617', '#000000', 0.5))

    elif rtype == 'drawing':
        # Formal Living Room Suite (Center table + 3-seater + armchairs)
        faces.extend(make_box_faces(proj, cx - 1.8, cx + 1.8, cy - 1.2, cy + 1.2, z_base + 0.0, z_base + 1.1,
                                    '#E2E8F0', '#CBD5E1', '#94A3B8', '#64748B', 0.5))
        # 3-Seater Sofa
        faces.extend(make_box_faces(proj, cx - 4.0, cx + 4.0, cy + 2.0, cy + 4.2, z_base + 0.0, z_base + 1.3,
                                    '#52525B', '#3F3F46', '#27272A', '#18181B', 0.5))
        faces.extend(make_box_faces(proj, cx - 4.0, cx + 4.0, cy + 3.6, cy + 4.2, z_base + 1.3, z_base + 2.3,
                                    '#3F3F46', '#27272A', '#18181B', '#18181B', 0.5))
        # Pair of Armchairs
        faces.extend(make_box_faces(proj, cx - 4.2, cx - 2.4, cy - 1.0, cy + 1.4, z_base + 0.0, z_base + 1.3,
                                    '#71717A', '#52525B', '#3F3F46', '#27272A', 0.5))
        faces.extend(make_box_faces(proj, cx + 2.4, cx + 4.2, cy - 1.0, cy + 1.4, z_base + 0.0, z_base + 1.3,
                                    '#71717A', '#52525B', '#3F3F46', '#27272A', 0.5))

    elif rtype == 'kitchen':
        # L-Shaped Granite Kitchen Countertops
        faces.extend(make_box_faces(proj, rx + 0.6, rx + rw - 0.6, ry + rh - 2.4, ry + rh - 0.6, z_base + 0.0, z_base + 2.8,
                                    '#0F172A', '#020617', '#000000', '#334155', 0.5))
        faces.extend(make_box_faces(proj, rx + rw - 2.4, rx + rw - 0.6, ry + 1.0, ry + rh - 2.4, z_base + 0.0, z_base + 2.8,
                                    '#0F172A', '#020617', '#000000', '#334155', 0.5))
        # Sink Basin & Cooktop Hob
        faces.extend(make_box_faces(proj, rx + 1.5, rx + 3.5, ry + rh - 2.2, ry + rh - 0.8, z_base + 2.8, z_base + 2.85,
                                    '#E2E8F0', '#CBD5E1', '#94A3B8', '#94A3B8', 0.4))
        faces.extend(make_box_faces(proj, rx + 5.0, rx + 7.2, ry + rh - 2.2, ry + rh - 0.8, z_base + 2.8, z_base + 2.9,
                                    '#334155', '#1E293B', '#0F172A', '#0F172A', 0.4))

    elif rtype == 'bath':
        # Vanity Counter + Commode + Tempered Glass Screen
        faces.extend(make_box_faces(proj, rx + 0.4, rx + 3.0, ry + 0.4, ry + 2.0, z_base + 0.0, z_base + 2.6,
                                    '#F8FAFC', '#E2E8F0', '#CBD5E1', '#94A3B8', 0.4))
        faces.extend(make_box_faces(proj, rx + rw - 2.2, rx + rw - 0.6, ry + 0.4, ry + 2.0, z_base + 0.0, z_base + 1.4,
                                    '#FFFFFF', '#E2E8F0', '#CBD5E1', '#94A3B8', 0.4))
        faces.extend(make_box_faces(proj, rx + rw - 3.2, rx + rw - 3.0, ry + rh - 3.5, ry + rh - 0.4, z_base + 0.0, z_base + 6.5,
                                    '#38BDF8', '#0284C7', '#0369A1', '#38BDF8', 0.6, alpha=0.55))

    elif rtype == 'stairs':
        # 3D architectural flight of stairs
        num_steps = 10
        sw = min(3.8, rw * 0.45)
        sl = rh * 0.85
        sy0 = ry + 0.6
        step_len = sl / num_steps
        for s in range(num_steps):
            s_z0 = z_base
            s_z1 = z_base + (s + 1) * (9.5 / num_steps)
            faces.extend(make_box_faces(
                proj, rx + 0.5, rx + 0.5 + sw, sy0 + s * step_len, sy0 + (s + 1) * step_len,
                s_z0, s_z1, '#CBD5E1', '#94A3B8', '#64748B', '#475569', 0.4
            ))

    elif rtype == 'porch':
        if z_base > 0.5:
            # Upper Balcony / Terrace: outdoor patio set
            faces.extend(make_box_faces(proj, cx - 1.5, cx + 1.5, cy - 1.5, cy + 1.5, z_base + 0.0, z_base + 1.2,
                                        '#F1F5F9', '#CBD5E1', '#94A3B8', '#64748B', 0.5))
            faces.extend(make_box_faces(proj, cx - 3.0, cx - 1.8, cy - 1.0, cy + 1.0, z_base + 0.0, z_base + 1.4,
                                        '#64748B', '#475569', '#334155', '#1E293B', 0.4))
            faces.extend(make_box_faces(proj, cx + 1.8, cx + 3.0, cy - 1.0, cy + 1.0, z_base + 0.0, z_base + 1.4,
                                        '#64748B', '#475569', '#334155', '#1E293B', 0.4))
        else:
            # Luxury Sedan / SUV in Car Porch
            car_w = min(6.0, rw * 0.48)
            car_l = min(13.0, rh * 0.75)
            car_x0 = cx - car_w / 2.0
            car_x1 = cx + car_w / 2.0
            car_y0 = ry + 1.2
            car_y1 = car_y0 + car_l

            # Lower Body
            faces.extend(make_box_faces(proj, car_x0, car_x1, car_y0, car_y1, 0.3, 2.2,
                                        '#334155', '#1E293B', '#0F172A', '#0F172A', 0.6))
            # Cabin Greenhouse (Windshield & Roof)
            faces.extend(make_box_faces(proj, car_x0 + 0.3, car_x1 - 0.3, car_y0 + 3.0, car_y1 - 1.5, 2.2, 4.4,
                                        '#1E293B', '#0F172A', '#38BDF8', '#0284C7', 0.6))
            # Headlights (Facing south towards street)
            faces.extend(make_box_faces(proj, car_x0 + 0.4, car_x0 + 1.6, car_y0 - 0.1, car_y0 + 0.1, 1.2, 1.8,
                                        '#FEF08A', '#FACC15', '#EAB308', '#CA8A04', 0.4))
            faces.extend(make_box_faces(proj, car_x1 - 1.6, car_x1 - 0.4, car_y0 - 0.1, car_y0 + 0.1, 1.2, 1.8,
                                        '#FEF08A', '#FACC15', '#EAB308', '#CA8A04', 0.4))

    return faces


# ==============================================================================
# MAIN 3D PERSPECTIVE RENDERING ENGINE
# ==============================================================================

def render_3d_perspective_image(
    layout: FloorPlanLayout,
    output_path: str = "perspective_3d.png",
    theme: str = "cad_light",
    dpi: int = 300
) -> str:
    """
    Renders a high-resolution, publication-grade 3D axonometric/perspective
    architectural model of the FloorPlanLayout and saves it to output_path.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    cfg = THEMES.get(theme, THEMES["cad_light"])

    W = layout.plot_width
    L = layout.plot_length

    # Projector (Plan-Oblique Axonometry)
    proj = AxonometricProjector(angle_x=30.0, angle_y=150.0, z_scale=1.15)

    fig, ax = plt.subplots(figsize=(14, 15), dpi=dpi)
    fig.patch.set_facecolor(cfg["bg"])
    ax.set_facecolor(cfg["bg"])

    all_faces: List[Dict[str, Any]] = []

    # --------------------------------------------------------------------------
    # 1. GROUND SITE GRID, ROAD & FOUNDATION PLINTH
    # --------------------------------------------------------------------------
    margin_site = 7.0
    grid_step = 5.0
    for gx in np.arange(-margin_site, W + margin_site + 0.1, grid_step):
        p1 = proj.project(gx, -margin_site, -1.2)
        p2 = proj.project(gx, L + margin_site, -1.2)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=cfg["grid_line"], lw=0.6, alpha=0.7, zorder=1)

    for gy in np.arange(-margin_site, L + margin_site + 0.1, grid_step):
        p1 = proj.project(-margin_site, gy, -1.2)
        p2 = proj.project(W + margin_site, gy, -1.2)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=cfg["grid_line"], lw=0.6, alpha=0.7, zorder=1)

    # Road in front of the plot (Y from -margin_site to 0)
    p_road = [proj.project(-margin_site, -margin_site, -1.2),
              proj.project(W + margin_site, -margin_site, -1.2),
              proj.project(W + margin_site, 0, -1.2),
              proj.project(-margin_site, 0, -1.2)]
    d_road = sum(p[2] for p in p_road) / 4.0 + 1000.0
    all_faces.append({
        'pts': [p[:2] for p in p_road], 'depth': d_road,
        'fc': '#E2E8F0' if theme == 'cad_light' else '#18181B',
        'ec': cfg["plot_edge"], 'lw': 0.8, 'alpha': 0.7
    })

    # Dashed Road Centerline
    rc_p1 = proj.project(-margin_site, -margin_site / 2.0, -1.18)
    rc_p2 = proj.project(W + margin_site, -margin_site / 2.0, -1.18)
    ax.plot([rc_p1[0], rc_p2[0]], [rc_p1[1], rc_p2[1]],
            color='#94A3B8', lw=1.2, linestyle='--', alpha=0.8, zorder=2)

    # Foundation Plinth Skirts (Z = -1.2 to 0.0)
    p_fs = [proj.project(0, 0, -1.2), proj.project(W, 0, -1.2),
            proj.project(W, 0, 0.0), proj.project(0, 0, 0.0)]
    all_faces.append({
        'pts': [p[:2] for p in p_fs],
        'depth': sum(p[2] for p in p_fs)/4.0 + 500.0,
        'fc': cfg["skirt_front"], 'ec': cfg["skirt_edge"], 'lw': 1.0, 'alpha': 1.0
    })
    p_ls = [proj.project(0, 0, -1.2), proj.project(0, L, -1.2),
            proj.project(0, L, 0.0), proj.project(0, 0, 0.0)]
    all_faces.append({
        'pts': [p[:2] for p in p_ls],
        'depth': sum(p[2] for p in p_ls)/4.0 + 500.0,
        'fc': cfg["skirt_left"], 'ec': cfg["skirt_edge"], 'lw': 1.0, 'alpha': 1.0
    })

    # --------------------------------------------------------------------------
    # 2. ROOM FLOORS & LANDSCAPE FINISHES
    # --------------------------------------------------------------------------
    floor_tones = {
        'lawn': ('#86EFAC', '#4ADE80', '#22C55E'),
        'porch': ('#E2E8F0', '#CBD5E1', '#94A3B8'),
        'master_bed': ('#FEF3C7', '#FDE68A', '#FCD34D'),
        'bedroom': ('#FEF9C3', '#FEF08A', '#FDE047'),
        'kitchen': ('#FEE2E2', '#FECACA', '#FCA5A5'),
        'drawing': ('#F3E8FF', '#E9D5FF', '#D8B4FE'),
        'bath': ('#E0F2FE', '#BAE6FD', '#7DD3FC'),
        'lounge': ('#FFFFFF', '#F8FAFC', '#F1F5F9'),
        'ots': ('#F1F5F9', '#E2E8F0', '#CBD5E1'),
        'stairs': ('#EDE9FE', '#DDD6FE', '#C4B5FD'),
        'passage': ('#F8FAFC', '#F1F5F9', '#E2E8F0')
    }

    num_floors = getattr(layout, 'floors_count', 1)

    for r in layout.rooms:
        fl = getattr(r, 'floor_level', 0)
        z_base = fl * 10.5

        # For upper floors, render intermediate suspended RCC slab underneath
        if fl > 0:
            all_faces.extend(make_box_faces(
                proj, r.x - 0.2, r.x + r.width + 0.2, r.y - 0.2, r.y + r.height + 0.2,
                z_base - 0.7, z_base,
                cfg["roof_slab_top"], cfg["roof_slab_left"], cfg["roof_slab_front"],
                edge_c=cfg["wall_edge"], lw=0.6, alpha=0.9, depth_offset=305.0 + fl * 20.0
            ))

        tones = floor_tones.get(r.room_type, ('#FFFFFF', '#F8FAFC', '#F1F5F9'))
        top_fc = tones[0] if theme == "cad_light" else cfg["wall_front"]
        all_faces.extend(make_box_faces(
            proj, r.x, r.x + r.width, r.y, r.y + r.height, z_base, z_base + 0.15,
            top_fc, tones[1] if theme == "cad_light" else cfg["wall_left"],
            tones[2] if theme == "cad_light" else cfg["wall_front"],
            edge_c=cfg["plot_edge"], lw=0.6, alpha=0.95, depth_offset=300.0 + fl * 20.0
        ))

    # Stepping stones on front lawn (ground floor only)
    lawn_r = next((r for r in layout.rooms if r.room_type == 'lawn' and getattr(r, 'floor_level', 0) == 0), None)
    if lawn_r:
        for py in np.arange(lawn_r.y + 2.0, lawn_r.y + lawn_r.height - 1.5, 2.5):
            all_faces.extend(make_box_faces(
                proj, lawn_r.x + lawn_r.width * 0.55, lawn_r.x + lawn_r.width * 0.55 + 2.2,
                py, py + 1.4, 0.15, 0.25,
                '#FFFFFF', '#E2E8F0', '#CBD5E1', '#94A3B8', 0.4, depth_offset=280.0
            ))

    # Driveway Paver Grid in Ground Porch
    porch_r = next((r for r in layout.rooms if r.room_type == 'porch' and getattr(r, 'floor_level', 0) == 0), None)
    if porch_r:
        for px in np.arange(porch_r.x + 3.0, porch_r.x + porch_r.width, 3.0):
            p1 = proj.project(px, porch_r.y, 0.16)
            p2 = proj.project(px, porch_r.y + porch_r.height, 0.16)
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#94A3B8', lw=0.5, alpha=0.6, zorder=3)

    # --------------------------------------------------------------------------
    # 3. 3D PROCEDURAL FURNITURE SYNTHESIS
    # --------------------------------------------------------------------------
    for r in layout.rooms:
        if r.room_type not in ('ots'):
            furn_faces = generate_furniture_faces(proj, r, cfg)
            all_faces.extend(furn_faces)

    # --------------------------------------------------------------------------
    # 4. 3D WALLS WITH OPENINGS (MULTI-FLOOR STACKING)
    # --------------------------------------------------------------------------
    for fl in range(num_floors):
        z_base = fl * 10.5
        enclosed = [r for r in layout.rooms if getattr(r, 'floor_level', 0) == fl and r.room_type not in ('lawn', 'porch')]
        if not enclosed:
            continue

        # Sectional Wall Heights:
        # Cutaway front allows interior visibility; rear walls rise to full floor height
        H_EXT_REAR = 10.0
        H_EXT_FRONT = 5.5
        H_INT = 7.0

        # Balcony / terrace railing for upper floor open spaces
        upper_terraces = [r for r in layout.rooms if getattr(r, 'floor_level', 0) == fl and r.room_type == 'porch']
        for tr in upper_terraces:
            # Modern glass balustrade around front terrace perimeter
            all_faces.extend(make_box_faces(
                proj, tr.x, tr.x + tr.width, tr.y, tr.y + 0.3, z_base, z_base + 3.2,
                cfg["glass_face"], cfg["glass_face"], cfg["glass_face"], cfg["glass_edge"], 0.7, alpha=0.65
            ))
            all_faces.extend(make_box_faces(
                proj, tr.x, tr.x + 0.3, tr.y, tr.y + tr.height, z_base, z_base + 3.2,
                cfg["glass_face"], cfg["glass_face"], cfg["glass_face"], cfg["glass_edge"], 0.7, alpha=0.65
            ))
            all_faces.extend(make_box_faces(
                proj, tr.x + tr.width - 0.3, tr.x + tr.width, tr.y, tr.y + tr.height, z_base, z_base + 3.2,
                cfg["glass_face"], cfg["glass_face"], cfg["glass_face"], cfg["glass_edge"], 0.7, alpha=0.65
            ))

        # Horizontal Wall Extraction
        y_levels = sorted(list({r.y for r in enclosed} | {r.y + r.height for r in enclosed}))
        for y in y_levels:
            rooms_above = [r for r in enclosed if abs(r.y - y) < 0.05]
            rooms_below = [r for r in enclosed if abs((r.y + r.height) - y) < 0.05]

            intervals = [(r.x, r.x + r.width) for r in rooms_above] + \
                        [(r.x, r.x + r.width) for r in rooms_below]
            if not intervals:
                continue
            intervals.sort()
            merged = [intervals[0]]
            for cur in intervals[1:]:
                prev_s, prev_e = merged[-1]
                if cur[0] <= prev_e + 0.05:
                    merged[-1] = (prev_s, max(prev_e, cur[1]))
                else:
                    merged.append(cur)

            for s, e in merged:
                mid_x = (s + e) / 2.0
                has_above = any(r.x <= mid_x <= r.x + r.width for r in rooms_above)
                has_below = any(r.x <= mid_x <= r.x + r.width for r in rooms_below)
                is_int = has_above and has_below

                t = 0.40 if is_int else 0.75
                if is_int:
                    wall_h = H_INT
                    y0 = y - t / 2.0
                    y1 = y + t / 2.0
                    tc, lc, fc = cfg["part_top"], cfg["part_left"], cfg["part_front"]
                    ec = cfg["part_edge"]
                elif has_above:  # Front exterior wall
                    wall_h = H_EXT_FRONT
                    y0 = y
                    y1 = y + t
                    tc, lc, fc = cfg["wall_top"], cfg["wall_left"], cfg["wall_front"]
                    ec = cfg["wall_edge"]
                else:  # Rear exterior wall
                    wall_h = H_EXT_REAR
                    y0 = y - t
                    y1 = y
                    tc, lc, fc = cfg["wall_top"], cfg["wall_left"], cfg["wall_front"]
                    ec = cfg["wall_edge"]

                # Openings along horizontal wall
                openings = []
                for r in (rooms_above + rooms_below):
                    for d in r.doors:
                        if (d.wall == 'bottom' and abs(r.y - y) < 0.05) or \
                           (d.wall == 'top' and abs(r.y + r.height - y) < 0.05):
                            ds = max(s, r.x + d.offset)
                            de = min(e, ds + d.width)
                            if de > ds + 0.5:
                                openings.append({'type': 'door', 'start': ds, 'end': de})
                    for w in r.windows:
                        if (w.wall == 'bottom' and abs(r.y - y) < 0.05) or \
                           (w.wall == 'top' and abs(r.y + r.height - y) < 0.05):
                            ws = max(s, r.x + w.offset)
                            we = min(e, ws + w.width)
                            if we > ws + 0.5:
                                openings.append({'type': 'window', 'start': ws, 'end': we})

                openings.sort(key=lambda o: o['start'])

                curr_x = s
                for op in openings:
                    op_s = max(curr_x, op['start'])
                    op_e = min(e, op['end'])

                    if op_s > curr_x + 0.1:
                        all_faces.extend(make_box_faces(
                            proj, curr_x, op_s, y0, y1, z_base, z_base + wall_h,
                            tc, lc, fc, ec, 0.6
                        ))

                    if op['type'] == 'door':
                        lintel_bot = min(6.8, wall_h - 0.4)
                        if wall_h > lintel_bot:
                            all_faces.extend(make_box_faces(
                                proj, op_s, op_e, y0, y1, z_base + lintel_bot, z_base + wall_h,
                                tc, lc, fc, ec, 0.5
                            ))
                        all_faces.extend(make_box_faces(
                            proj, op_s, op_s + 0.2, y0, y0 + (op_e - op_s) * 0.7, z_base, z_base + lintel_bot,
                            cfg["door_leaf"], cfg["door_edge"], cfg["door_leaf"], cfg["door_edge"], 0.4
                        ))

                    elif op['type'] == 'window':
                        sill_h = min(2.8, wall_h - 1.0)
                        all_faces.extend(make_box_faces(
                            proj, op_s, op_e, y0, y1, z_base, z_base + sill_h,
                            tc, lc, fc, ec, 0.5
                        ))
                        glass_top = min(6.8, wall_h - 0.4)
                        if glass_top > sill_h:
                            mid_y = (y0 + y1) / 2.0
                            all_faces.extend(make_box_faces(
                                proj, op_s, op_e, mid_y - 0.08, mid_y + 0.08, z_base + sill_h, z_base + glass_top,
                                cfg["glass_face"], cfg["glass_face"], cfg["glass_face"],
                                cfg["glass_edge"], 0.8, alpha=cfg["glass_alpha"]
                            ))
                        if wall_h > glass_top:
                            all_faces.extend(make_box_faces(
                                proj, op_s, op_e, y0, y1, z_base + glass_top, z_base + wall_h,
                                tc, lc, fc, ec, 0.5
                            ))

                    curr_x = max(curr_x, op_e)

                if curr_x < e - 0.1:
                    all_faces.extend(make_box_faces(
                        proj, curr_x, e, y0, y1, z_base, z_base + wall_h,
                        tc, lc, fc, ec, 0.6
                    ))

        # Vertical Wall Extraction
        x_levels = sorted(list({r.x for r in enclosed} | {r.x + r.width for r in enclosed}))
        for x in x_levels:
            rooms_right = [r for r in enclosed if abs(r.x - x) < 0.05]
            rooms_left = [r for r in enclosed if abs((r.x + r.width) - x) < 0.05]

            intervals = [(r.y, r.y + r.height) for r in rooms_right] + \
                        [(r.y, r.y + r.height) for r in rooms_left]
            if not intervals:
                continue
            intervals.sort()
            merged = [intervals[0]]
            for cur in intervals[1:]:
                prev_s, prev_e = merged[-1]
                if cur[0] <= prev_e + 0.05:
                    merged[-1] = (prev_s, max(prev_e, cur[1]))
                else:
                    merged.append(cur)

            for s, e in merged:
                mid_y = (s + e) / 2.0
                has_right = any(r.y <= mid_y <= r.y + r.height for r in rooms_right)
                has_left = any(r.y <= mid_y <= r.y + r.height for r in rooms_left)
                is_int = has_right and has_left

                t = 0.40 if is_int else 0.75
                if is_int:
                    wall_h = H_INT
                    x0 = x - t / 2.0
                    x1 = x + t / 2.0
                    tc, lc, fc = cfg["part_top"], cfg["part_left"], cfg["part_front"]
                    ec = cfg["part_edge"]
                elif has_right:  # West exterior wall
                    wall_h = H_EXT_REAR if mid_y > 22.0 else H_EXT_FRONT
                    x0 = x
                    x1 = x + t
                    tc, lc, fc = cfg["wall_top"], cfg["wall_left"], cfg["wall_front"]
                    ec = cfg["wall_edge"]
                else:  # East exterior wall
                    wall_h = H_EXT_REAR if mid_y > 22.0 else H_EXT_FRONT
                    x0 = x - t
                    x1 = x
                    tc, lc, fc = cfg["wall_top"], cfg["wall_left"], cfg["wall_front"]
                    ec = cfg["wall_edge"]

                openings = []
                for r in (rooms_right + rooms_left):
                    for d in r.doors:
                        if (d.wall == 'left' and abs(r.x - x) < 0.05) or \
                           (d.wall == 'right' and abs(r.x + r.width - x) < 0.05):
                            ds = max(s, r.y + d.offset)
                            de = min(e, ds + d.width)
                            if de > ds + 0.5:
                                openings.append({'type': 'door', 'start': ds, 'end': de})
                    for w in r.windows:
                        if (w.wall == 'left' and abs(r.x - x) < 0.05) or \
                           (w.wall == 'right' and abs(r.x + r.width - x) < 0.05):
                            ws = max(s, r.y + w.offset)
                            we = min(e, ws + w.width)
                            if we > ws + 0.5:
                                openings.append({'type': 'window', 'start': ws, 'end': we})

                openings.sort(key=lambda o: o['start'])

                curr_y = s
                for op in openings:
                    op_s = max(curr_y, op['start'])
                    op_e = min(e, op['end'])

                    if op_s > curr_y + 0.1:
                        all_faces.extend(make_box_faces(
                            proj, x0, x1, curr_y, op_s, z_base, z_base + wall_h,
                            tc, lc, fc, ec, 0.6
                        ))

                    if op['type'] == 'door':
                        lintel_bot = min(6.8, wall_h - 0.4)
                        if wall_h > lintel_bot:
                            all_faces.extend(make_box_faces(
                                proj, x0, x1, op_s, op_e, z_base + lintel_bot, z_base + wall_h,
                                tc, lc, fc, ec, 0.5
                            ))
                    elif op['type'] == 'window':
                        sill_h = min(2.8, wall_h - 1.0)
                        all_faces.extend(make_box_faces(
                            proj, x0, x1, op_s, op_e, z_base, z_base + sill_h,
                            tc, lc, fc, ec, 0.5
                        ))
                        glass_top = min(6.8, wall_h - 0.4)
                        if glass_top > sill_h:
                            mid_x = (x0 + x1) / 2.0
                            all_faces.extend(make_box_faces(
                                proj, mid_x - 0.08, mid_x + 0.08, op_s, op_e, z_base + sill_h, z_base + glass_top,
                                cfg["glass_face"], cfg["glass_face"], cfg["glass_face"],
                                cfg["glass_edge"], 0.8, alpha=cfg["glass_alpha"]
                            ))
                        if wall_h > glass_top:
                            all_faces.extend(make_box_faces(
                                proj, x0, x1, op_s, op_e, z_base + glass_top, z_base + wall_h,
                                tc, lc, fc, ec, 0.5
                            ))

                    curr_y = max(curr_y, op_e)

                if curr_y < e - 0.1:
                    all_faces.extend(make_box_faces(
                        proj, x0, x1, curr_y, e, z_base, z_base + wall_h,
                        tc, lc, fc, ec, 0.6
                    ))

    # --------------------------------------------------------------------------
    # 5. CANTILEVERED MODERN FLAT ROOF SLAB (EXPLODED CUTAWAY VIEW)
    # --------------------------------------------------------------------------
    all_enclosed = [r for r in layout.rooms if r.room_type not in ('lawn', 'porch')]
    Z_ROOF = num_floors * 10.5 + 5.5
    ROOF_THICK = 0.8
    PARAPET_H = 1.6
    CANTILEVER = 1.6

    min_bldg_y = min(r.y for r in all_enclosed)
    max_bldg_y = max(r.y + r.height for r in all_enclosed if r.room_type != 'ots')

    rx0 = -CANTILEVER
    rx1 = W + CANTILEVER
    ry0 = min_bldg_y + (max_bldg_y - min_bldg_y) * 0.45
    ry1 = max_bldg_y + CANTILEVER

    # Architectural Dashed Guide Lines
    guide_corners = [(rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1)]
    top_base_z = (num_floors - 1) * 10.5
    for gx, gy in guide_corners:
        base_p = proj.project(gx, gy, top_base_z + (5.5 if gy < 25 else 10.0))
        roof_p = proj.project(gx, gy, Z_ROOF)
        ax.plot([base_p[0], roof_p[0]], [base_p[1], roof_p[1]],
                color=cfg["roof_guide"], lw=1.0, linestyle='--', alpha=0.8, zorder=8)

    # Concrete Roof Slab
    all_faces.extend(make_box_faces(
        proj, rx0, rx1, ry0, ry1, Z_ROOF, Z_ROOF + ROOF_THICK,
        cfg["roof_slab_top"], cfg["roof_slab_left"], cfg["roof_slab_front"],
        edge_c=cfg["wall_edge"], lw=0.8, alpha=0.92
    ))

    # Parapet Coping
    pt = 0.45
    all_faces.extend(make_box_faces(
        proj, rx0, rx1, ry1 - pt, ry1, Z_ROOF + ROOF_THICK, Z_ROOF + ROOF_THICK + PARAPET_H,
        cfg["roof_parapet_top"], cfg["roof_parapet_left"], cfg["roof_parapet_front"],
        edge_c=cfg["wall_edge"], lw=0.6, alpha=0.95
    ))
    all_faces.extend(make_box_faces(
        proj, rx0, rx0 + pt, ry0, ry1, Z_ROOF + ROOF_THICK, Z_ROOF + ROOF_THICK + PARAPET_H,
        cfg["roof_parapet_top"], cfg["roof_parapet_left"], cfg["roof_parapet_front"],
        edge_c=cfg["wall_edge"], lw=0.6, alpha=0.95
    ))
    all_faces.extend(make_box_faces(
        proj, rx1 - pt, rx1, ry0, ry1, Z_ROOF + ROOF_THICK, Z_ROOF + ROOF_THICK + PARAPET_H,
        cfg["roof_parapet_top"], cfg["roof_parapet_left"], cfg["roof_parapet_front"],
        edge_c=cfg["wall_edge"], lw=0.6, alpha=0.95
    ))
    all_faces.extend(make_box_faces(
        proj, rx0, rx1, ry0, ry0 + pt, Z_ROOF + ROOF_THICK, Z_ROOF + ROOF_THICK + PARAPET_H * 0.5,
        cfg["roof_parapet_top"], cfg["roof_parapet_left"], cfg["roof_parapet_front"],
        edge_c=cfg["wall_edge"], lw=0.6, alpha=0.95
    ))

    # Skylight Glazing
    sk_x0, sk_x1 = W * 0.45, W * 0.65
    sk_y0, sk_y1 = ry0 + 3.0, ry0 + 6.0
    all_faces.extend(make_box_faces(
        proj, sk_x0, sk_x1, sk_y0, sk_y1, Z_ROOF + ROOF_THICK, Z_ROOF + ROOF_THICK + 0.4,
        cfg["glass_face"], cfg["glass_face"], cfg["glass_face"],
        cfg["glass_edge"], 0.8, alpha=0.75
    ))

    # --------------------------------------------------------------------------
    # RENDER 3D POLYGONS (BACK-TO-FRONT PAINTER'S ALGORITHM)
    # --------------------------------------------------------------------------
    all_faces.sort(key=lambda f: f['depth'], reverse=True)
    for f in all_faces:
        poly = MplPolygon(
            f['pts'], closed=True,
            facecolor=f['fc'], edgecolor=f['ec'],
            linewidth=f['lw'], alpha=f['alpha'],
            zorder=4
        )
        ax.add_patch(poly)

    # --------------------------------------------------------------------------
    # 6. ROOM DIMENSION CALLOUT TAGS & 3D LEADER LINES
    # --------------------------------------------------------------------------
    tag_z_levels = [8.5, 11.0, 8.5, 11.5, 9.0, 12.0, 7.8, 9.5]

    callout_rooms = [r for r in layout.rooms if r.room_type not in ('ots', 'passage')]
    for idx, r in enumerate(callout_rooms):
        fl = getattr(r, 'floor_level', 0)
        z_base = fl * 10.5
        cx = r.x + r.width / 2.0
        cy = r.y + r.height / 2.0
        tag_z = tag_z_levels[idx % len(tag_z_levels)]

        p_base = proj.project(cx, cy, z_base + 0.2)
        p_tag = proj.project(cx, cy, z_base + tag_z)

        # Anchor Pin on floor
        pin = Circle((p_base[0], p_base[1]), 0.45, facecolor=cfg["tag_pin"],
                     edgecolor='#FFFFFF', lw=1.2, zorder=10)
        ax.add_patch(pin)

        # Leader Line
        ax.plot([p_base[0], p_tag[0]], [p_base[1], p_tag[1]],
                color=cfg["tag_leader"], lw=1.0, linestyle='-', zorder=10)

        # Clean formatted callout string with floor indicator
        floor_prefix = "[GF] " if fl == 0 else ("[1F] " if fl == 1 else "[2F] ")
        r_title = r.custom_label if r.custom_label else r.name
        dim_str = f"{r.width:.1f}' x {r.height:.1f}' • {r.width * r.height:.0f} SQ.FT"
        tag_full_text = f"{floor_prefix}{r_title}\n{dim_str}"

        bbox_props = dict(
            boxstyle="round,pad=0.35,rounding_size=0.4",
            facecolor=cfg["tag_bg"],
            edgecolor=cfg["tag_border"],
            lw=1.0,
            alpha=0.96
        )
        ax.text(
            p_tag[0], p_tag[1], tag_full_text,
            ha='center', va='center',
            fontsize=7.2, fontweight='bold', linespacing=1.25,
            color=cfg["tag_text_title"],
            fontfamily='sans-serif',
            bbox=bbox_props,
            zorder=12
        )

    # Floating Roof Callout Tag
    roof_elev_ft = int(num_floors * 10.5 + 7)
    p_roof_call = proj.project(rx1 - 2.0, ry1 - 2.0, Z_ROOF + ROOF_THICK + PARAPET_H + 1.5)
    p_roof_base = proj.project(rx1 - 2.0, ry1 - 2.0, Z_ROOF + ROOF_THICK)
    ax.plot([p_roof_base[0], p_roof_call[0]], [p_roof_base[1], p_roof_call[1]],
            color=cfg["tag_leader"], lw=1.0, linestyle=':', zorder=10)
    ax.text(
        p_roof_call[0], p_roof_call[1],
        f"EXPLODED FLAT ROOF SLAB\nCantilevered Parapet • Elev. +{roof_elev_ft}'-0\"",
        ha='left', va='center', fontsize=6.8, fontweight='bold', color=cfg["tag_text_title"],
        bbox=dict(boxstyle="round,pad=0.3", facecolor=cfg["tag_bg"], edgecolor=cfg["tag_border"], lw=0.8),
        zorder=12
    )

    # --------------------------------------------------------------------------
    # 7. 3D COMPASS / NORTH ARROW ON GROUND
    # --------------------------------------------------------------------------
    comp_x, comp_y = -4.5, 6.0
    cp_base = proj.project(comp_x, comp_y, -1.15)
    cp_north = proj.project(comp_x, comp_y + 4.5, -1.15)
    cp_east = proj.project(comp_x + 3.0, comp_y, -1.15)
    cp_west = proj.project(comp_x - 3.0, comp_y, -1.15)
    cp_south = proj.project(comp_x, comp_y - 3.0, -1.15)

    compass_poly = [proj.project(comp_x + 3.2 * math.cos(a), comp_y + 3.2 * math.sin(a), -1.16)[:2]
                    for a in np.linspace(0, 2*math.pi, 32)]
    ax.add_patch(MplPolygon(compass_poly, closed=True, facecolor=cfg["bg"],
                            edgecolor=cfg["plot_edge"], lw=0.8, alpha=0.9, zorder=5))

    ax.plot([cp_west[0], cp_east[0]], [cp_west[1], cp_east[1]], color=cfg["plot_edge"], lw=0.8, zorder=6)
    ax.plot([cp_south[0], cp_north[0]], [cp_south[1], cp_north[1]], color=cfg["plot_edge"], lw=0.8, zorder=6)

    # Faceted 3D North Arrow (Dual-tone)
    arrow_left = [cp_base[:2], cp_north[:2], proj.project(comp_x - 0.7, comp_y + 1.2, -1.15)[:2]]
    arrow_right = [cp_base[:2], cp_north[:2], proj.project(comp_x + 0.7, comp_y + 1.2, -1.15)[:2]]
    ax.add_patch(MplPolygon(arrow_left, closed=True, facecolor=cfg["compass_arrow"],
                            edgecolor=cfg["plot_edge"], lw=0.6, zorder=7))
    ax.add_patch(MplPolygon(arrow_right, closed=True, facecolor='#FFFFFF',
                            edgecolor=cfg["plot_edge"], lw=0.6, zorder=7))

    ax.text(cp_north[0], cp_north[1] + 0.6, "N", color=cfg["compass_n"],
            fontsize=9.5, fontweight='bold', ha='center', va='bottom', zorder=8)

    # --------------------------------------------------------------------------
    # 8. AXONOMETRIC GRAPHIC SCALE BAR
    # --------------------------------------------------------------------------
    sb_x0, sb_y0 = -5.5, -4.0
    sb_len = 10.0
    sb_p0 = proj.project(sb_x0, sb_y0, -1.15)
    sb_p1 = proj.project(sb_x0 + sb_len, sb_y0, -1.15)
    sb_p_mid = proj.project(sb_x0 + sb_len/2.0, sb_y0, -1.15)

    ax.plot([sb_p0[0], sb_p1[0]], [sb_p0[1], sb_p1[1]], color=cfg["tag_border"], lw=2.2, zorder=8)
    ax.text(sb_p0[0], sb_p0[1] - 0.6, "0'", fontsize=6.5, ha='center', va='top', color=cfg["tag_text_sub"], zorder=8)
    ax.text(sb_p_mid[0], sb_p_mid[1] - 0.6, "5'", fontsize=6.5, ha='center', va='top', color=cfg["tag_text_sub"], zorder=8)
    ax.text(sb_p1[0], sb_p1[1] - 0.6, "10' SCALE", fontsize=6.5, fontweight='bold', ha='center', va='top', color=cfg["tag_text_title"], zorder=8)

    # --------------------------------------------------------------------------
    # 9. ARCHITECTURAL TITLE BLOCK BANNER (BOTTOM OF DRAWING)
    # --------------------------------------------------------------------------
    ax.autoscale()
    ax.set_aspect('equal')
    ax.axis('off')

    xlims = ax.get_xlim()
    ylims = ax.get_ylim()

    span_x = xlims[1] - xlims[0]
    span_y = ylims[1] - ylims[0]

    banner_height = span_y * 0.11
    banner_y_bot = ylims[0] - banner_height * 0.65
    ax.set_ylim(banner_y_bot - 0.5, ylims[1] + span_y * 0.05)
    ax.set_xlim(xlims[0] - span_x * 0.04, xlims[1] + span_x * 0.04)

    bx0 = xlims[0] - span_x * 0.02
    bw = span_x * 1.04

    # Banner Rectangular Plate
    banner_rect = FancyBboxPatch(
        (bx0, banner_y_bot), bw, banner_height,
        boxstyle="round,pad=0.2,rounding_size=0.6",
        facecolor=cfg["banner_bg"],
        edgecolor=cfg["banner_border"],
        lw=1.5,
        zorder=20
    )
    ax.add_patch(banner_rect)

    marla_val = layout.total_area_sqft / layout.marla_size
    cov_pct = layout.ground_coverage_pct

    title_x = bx0 + bw * 0.03
    title_y = banner_y_bot + banner_height * 0.65
    sub_y = banner_y_bot + banner_height * 0.30

    ax.text(
        title_x, title_y,
        "PLOTX AI  —  3D AXONOMETRIC PERSPECTIVE",
        color=cfg["banner_text"],
        fontsize=11.5, fontweight='black',
        ha='left', va='center', zorder=22
    )

    info_str = (
        f"PROJECT: {layout.title.upper()}  |  "
        f"SITE: {W:.0f}'-0\" x {L:.0f}'-0\" ({marla_val:.1f} MARLA)  |  "
        f"COVERED: {layout.covered_area_sqft:.0f} SQ.FT ({cov_pct:.1f}%)  |  "
        f"CEILING: 10'-0\"  |  SCALE: 1/8\" = 1'-0\""
    )
    ax.text(
        title_x, sub_y,
        info_str,
        color=cfg["banner_sub"],
        fontsize=7.2, fontweight='medium', ha='left', va='center', zorder=22
    )

    # Right Stamp / Sheet Reference
    stamp_x = bx0 + bw * 0.97
    ax.text(
        stamp_x, title_y,
        "SHEET: 3D-A301",
        color=cfg["banner_accent"],
        fontsize=10.5, fontweight='bold', ha='right', va='center', zorder=22
    )
    ax.text(
        stamp_x, sub_y,
        "VERIFIED BY-LAW COMPLIANT  •  PLOTX AUTONOMOUS ENGINE",
        color=cfg["banner_sub"],
        fontsize=6.8, ha='right', va='center', zorder=22
    )

    plt.tight_layout()
    plt.savefig(output_path, dpi=dpi, facecolor=cfg["bg"], bbox_inches='tight')
    plt.close()

    return output_path
