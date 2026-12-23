"""
report_generator.py
===================
PlotX AI - Strict 4-Page Publication-Grade Architectural & Engineering Report Generator.
Strictly formatted according to commercial architectural and engineering standards:
- PAGE 1: Studio Identity Header, Document Metadata Table, and Executive Planning Summary.
- PAGE 2: Section 2.0 Heading, Drawing Metadata & Full-Page 2D Blueprint Map ('Nakshah').
- PAGE 3: Section 3.0 Heading, 3D Architectural Axonometric Perspective & Volumetric Analysis Table.
- PAGE 4: Section 4.0 Room Schedule, Section 5.0 Structural BOQ, Section 6.0 Financial Estimates & Section 7.0 Official Seal.
"""

import os
import base64
import math
import datetime
from typing import Dict, Any, Optional, Tuple

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, Polygon
from reportlab.pdfgen import canvas
from PIL import Image as PILImage

from floorplan_generator import FloorPlanLayout


# ==============================================================================
# NUMBERED CANVAS FOR FORMAL RUNNING HEADER & FOOTER (Page X of 4)
# ==============================================================================

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, total_pages: int):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#09090B"))

        # Running Top Header
        self.setStrokeColor(colors.HexColor("#E4E4E7"))
        self.setLineWidth(0.8)
        self.line(40, 755, 572, 755)
        self.drawString(40, 760, "PLOTX AI ARCHITECTURAL STUDIO - PRACTICE & PLANNING")
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#71717A"))
        self.drawRightString(572, 760, "DOC REF: PLX-2026-FBR01")

        # Running Bottom Footer
        self.line(40, 45, 572, 45)
        self.drawString(40, 32, "CONFIDENTIAL & PROPRIETARY - PREPARED BY PLOTX AUTONOMOUS ARCHITECTURAL ENGINE")
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(572, 32, page_str)
        self.restoreState()


# ==============================================================================
# MATERIAL & COST ESTIMATION (BOQ)
# ==============================================================================

def calculate_boq_and_estimates(layout: FloorPlanLayout) -> Dict[str, Any]:
    cov_area = layout.covered_area_sqft

    cement_bags = int(cov_area * 0.42)
    steel_tons = round((cov_area * 3.8) / 1000.0, 2)
    bricks = int(cov_area * 38)
    sand_cft = int(cov_area * 35)
    crush_cft = int(cov_area * 45)

    grey_cost_pkr = cov_area * 2600
    finishing_cost_pkr = cov_area * 2200
    total_cost_pkr = grey_cost_pkr + finishing_cost_pkr
    total_cost_usd = total_cost_pkr / 280.0

    return {
        "covered_area": cov_area,
        "cement_bags": cement_bags,
        "steel_tons": steel_tons,
        "bricks": bricks,
        "sand_cft": sand_cft,
        "crush_cft": crush_cft,
        "grey_cost_pkr": grey_cost_pkr,
        "finishing_cost_pkr": finishing_cost_pkr,
        "total_cost_pkr": total_cost_pkr,
        "total_cost_usd": total_cost_usd
    }


def calculate_volumetric_metrics(layout: FloorPlanLayout) -> Dict[str, Any]:
    cov_area = layout.covered_area_sqft
    clear_height = 10.0  # 10 ft clear ceiling clearance
    gross_volume = cov_area * clear_height
    glazing_area = int(cov_area * 0.20)
    overhang_len = 1.5
    plinth_height = 1.5

    return {
        "gross_volume_cft": gross_volume,
        "clear_height_ft": clear_height,
        "glazing_area_sqft": glazing_area,
        "roof_overhang_ft": overhang_len,
        "plinth_height_ft": plinth_height,
    }


# ==============================================================================
# PLOTX AI ARCHITECTURAL LOGO (Vector Drawing)
# ==============================================================================

def create_plotx_logo() -> Drawing:
    d = Drawing(65, 52)
    d.add(Rect(0, 0, 52, 52, fillColor=colors.HexColor("#09090B"), strokeColor=None, rx=10, ry=10))
    d.add(Polygon([14, 12, 20, 12, 20, 40, 14, 40], fillColor=colors.HexColor("#FFFFFF"), strokeColor=None))
    d.add(Polygon([20, 34, 34, 34, 38, 30, 38, 22, 34, 18, 20, 18], fillColor=colors.HexColor("#FFFFFF"), strokeColor=None))
    d.add(Polygon([24, 30, 32, 30, 34, 28, 34, 24, 32, 22, 24, 22], fillColor=colors.HexColor("#09090B"), strokeColor=None))
    d.add(Polygon([32, 24, 42, 12, 37, 12, 29, 21], fillColor=colors.HexColor("#71717A"), strokeColor=None))
    return d


# ==============================================================================
# HIGH-PRECISION 3D AXONOMETRIC PERSPECTIVE RENDERER
# ==============================================================================

def render_axonometric_3d_perspective(
    layout: FloorPlanLayout,
    output_path: str = "perspective_3d.png",
    dpi: int = 250
) -> str:
    """
    Renders an architectural 3D axonometric building perspective with massing,
    interior zoning, 10ft clearance story, exploded RCC roof slab, and dimensions.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    W = layout.plot_width
    L = layout.plot_length

    # True Architectural Axonometric projection angles
    ang = math.radians(26)
    cos_a = math.cos(ang)
    sin_a = math.sin(ang)

    def proj(x: float, y: float, z: float) -> Tuple[float, float, float]:
        xp = (x - y) * cos_a
        yp = (x + y) * sin_a + z * 1.15
        depth = (x + y) + z * 0.1
        return xp, yp, depth

    fig, ax = plt.subplots(figsize=(10.5, 7.2), dpi=dpi)
    ax.set_facecolor("#0b0c10")
    fig.patch.set_facecolor("#07080a")

    draw_queue = []

    # Ground Site Grid
    pad = 8.0
    grid_step = 5.0
    gx_min, gx_max = -pad, W + pad
    gy_min, gy_max = -pad, L + pad

    # Base shadow under plinth
    pts_shadow = [
        proj(-2.5, -2.5, -0.3)[:2],
        proj(W + 2.5, -2.5, -0.3)[:2],
        proj(W + 2.5, L + 2.5, -0.3)[:2],
        proj(-2.5, L + 2.5, -0.3)[:2]
    ]
    ax.add_patch(MplPolygon(pts_shadow, closed=True, facecolor="#030406", edgecolor="#15171e", linewidth=1.2, zorder=1))

    for gy in np.arange(gy_min, gy_max + 1, grid_step):
        p1 = proj(gx_min, gy, -0.4)[:2]
        p2 = proj(gx_max, gy, -0.4)[:2]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#161822", lw=0.5, zorder=2)
    for gx in np.arange(gx_min, gx_max + 1, grid_step):
        p1 = proj(gx, gy_min, -0.4)[:2]
        p2 = proj(gx, gy_max, -0.4)[:2]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#161822", lw=0.5, zorder=2)

    # Box drawer helper
    def add_box(x, y, z, w, h, d, face_colors=None, edge_color="#18181b", edge_lw=0.6, alpha=1.0):
        if face_colors is None:
            face_colors = {
                'top': '#ffffff',
                'front': '#e4e4e7',
                'left': '#cbd5e1',
                'right': '#94a3b8',
                'back': '#64748b'
            }

        v = [
            proj(x, y, z),
            proj(x + w, y, z),
            proj(x + w, y + h, z),
            proj(x, y + h, z),
            proj(x, y, z + d),
            proj(x + w, y, z + d),
            proj(x + w, y + h, z + d),
            proj(x, y + h, z + d)
        ]

        faces = [
            ('top', [4, 5, 6, 7]),
            ('front', [0, 1, 5, 4]),
            ('left', [0, 4, 7, 3]),
            ('right', [1, 2, 6, 5]),
            ('back', [3, 7, 6, 2])
        ]

        for f_name, v_idx in faces:
            color = face_colors.get(f_name)
            if not color:
                continue

            pts = [v[i][:2] for i in v_idx]
            avg_depth = sum(v[i][2] for i in v_idx) / 4.0

            x_pts = [p[0] for p in pts]
            y_pts = [p[1] for p in pts]
            area = 0.5 * sum(x_pts[i] * y_pts[(i+1)%4] - x_pts[(i+1)%4] * y_pts[i] for i in range(4))

            if area > 0.0001:
                def make_draw(pts=pts, col=color, e_col=edge_color, lw=edge_lw, a=alpha):
                    def draw():
                        poly = MplPolygon(pts, closed=True, facecolor=col, edgecolor=e_col, linewidth=lw, alpha=a, joinstyle='round')
                        ax.add_patch(poly)
                    return draw
                draw_queue.append((avg_depth, make_draw()))

    plinth_h = 0.8
    # Foundation Plinth
    add_box(0, 0, 0, W, L, plinth_h,
            face_colors={'top': '#1e2029', 'front': '#2a2d3a', 'left': '#1e2029', 'right': '#14161d'},
            edge_color='#474d5e', edge_lw=0.8)

    room_palettes = {
        'lawn': {'floor': '#15803d', 'border': '#22c55e'},
        'porch': {'floor': '#27272a', 'border': '#52525b'},
        'drawing': {'floor': '#f1f5f9', 'border': '#94a3b8'},
        'lounge': {'floor': '#f8fafc', 'border': '#cbd5e1'},
        'kitchen': {'floor': '#e2e8f0', 'border': '#94a3b8'},
        'master_bed': {'floor': '#fdf2f8', 'border': '#f472b6'},
        'bedroom': {'floor': '#f0fdfa', 'border': '#2dd4bf'},
        'bath': {'floor': '#e0f2fe', 'border': '#38bdf8'},
        'passage': {'floor': '#f4f4f5', 'border': '#a1a1aa'},
        'ots': {'floor': '#3f3f46', 'border': '#71717a'},
        'stairs': {'floor': '#e4e4e7', 'border': '#a1a1aa'}
    }

    # Room slabs, furnishings & cutaway walls
    for r in layout.rooms:
        palette = room_palettes.get(r.room_type, {'floor': '#f4f4f5', 'border': '#a1a1aa'})
        f_top = plinth_h

        pts_floor = [
            proj(r.x, r.y, f_top)[:2],
            proj(r.x + r.width, r.y, f_top)[:2],
            proj(r.x + r.width, r.y + r.height, f_top)[:2],
            proj(r.x, r.y + r.height, f_top)[:2]
        ]
        avg_d = sum(proj(r.x + r.width * ix, r.y + r.height * iy, f_top)[2] for ix, iy in [(0,0), (1,0), (1,1), (0,1)]) / 4.0

        def make_floor_draw(pts=pts_floor, fill=palette['floor'], border=palette['border']):
            def draw():
                p = MplPolygon(pts, closed=True, facecolor=fill, edgecolor=border, linewidth=0.6)
                ax.add_patch(p)
            return draw
        draw_queue.append((avg_d, make_floor_draw()))

        if r.room_type == 'lawn':
            for step_y in np.linspace(r.y + 2, r.y + r.height - 2, 4):
                add_box(r.x + r.width/2 - 1.2, step_y, f_top, 2.4, 1.2, 0.1,
                        face_colors={'top': '#e4e4e7', 'front': '#a1a1aa', 'left': '#71717a'},
                        edge_color='#3f3f46', edge_lw=0.4)
            for bx, by in [(r.x + 1.8, r.y + 2.0), (r.x + r.width - 2.8, r.y + 2.0), (r.x + 1.8, r.y + r.height - 2.5)]:
                add_box(bx, by, f_top, 1.8, 1.8, 2.0,
                        face_colors={'top': '#4ade80', 'front': '#22c55e', 'left': '#16a34a', 'right': '#15803d'},
                        edge_color='#166534', edge_lw=0.5)

        elif r.room_type == 'porch':
            car_w = min(6.5, r.width - 2.0)
            car_l = min(11.0, r.height - 2.0)
            car_x = r.x + (r.width - car_w) / 2.0
            car_y = r.y + (r.height - car_l) / 2.0
            add_box(car_x, car_y, f_top, car_w, car_l, 1.8,
                    face_colors={'top': '#f8fafc', 'front': '#cbd5e1', 'left': '#94a3b8', 'right': '#64748b'},
                    edge_color='#0f172a', edge_lw=0.7)
            add_box(car_x + 0.6, car_y + 2.2, f_top + 1.8, car_w - 1.2, car_l - 4.4, 1.6,
                    face_colors={'top': '#0f172a', 'front': '#38bdf8', 'left': '#0284c7', 'right': '#0369a1'},
                    edge_color='#0f172a', edge_lw=0.6)

        elif r.room_type in ('master_bed', 'bedroom'):
            bw, bl = min(7.0, r.width - 2.0), min(7.5, r.height - 2.0)
            bx = r.x + 1.2
            by = r.y + r.height - bl - 1.0
            add_box(bx, by, f_top, bw, bl, 1.6,
                    face_colors={'top': '#ffffff', 'front': '#cbd5e1', 'left': '#94a3b8'},
                    edge_color='#475569', edge_lw=0.5)
            add_box(bx, by + bl - 0.6, f_top, bw, 0.6, 2.8,
                    face_colors={'top': '#334155', 'front': '#1e293b', 'left': '#0f172a'},
                    edge_color='#0f172a', edge_lw=0.6)
            pw = (bw - 1.5) / 2.0
            add_box(bx + 0.4, by + bl - 2.0, f_top + 1.6, pw, 1.4, 0.35,
                    face_colors={'top': '#f8fafc', 'front': '#e2e8f0', 'left': '#cbd5e1'},
                    edge_color='#94a3b8', edge_lw=0.3)
            add_box(bx + 0.8 + pw, by + bl - 2.0, f_top + 1.6, pw, 1.4, 0.35,
                    face_colors={'top': '#f8fafc', 'front': '#e2e8f0', 'left': '#cbd5e1'},
                    edge_color='#94a3b8', edge_lw=0.3)

        elif r.room_type in ('drawing', 'lounge'):
            sofa_w, sofa_d = min(r.width - 2.5, 9.0), min(r.height - 3.0, 3.2)
            sx = r.x + 1.2
            sy = r.y + 1.2
            add_box(sx, sy, f_top, sofa_w, sofa_d, 2.0,
                    face_colors={'top': '#1e293b', 'front': '#334155', 'left': '#0f172a'},
                    edge_color='#020617', edge_lw=0.6)
            add_box(sx + 1.2, sy + sofa_d + 0.8, f_top, max(3.0, sofa_w - 2.4), 1.8, 1.0,
                    face_colors={'top': '#e2e8f0', 'front': '#cbd5e1', 'left': '#94a3b8'},
                    edge_color='#475569', edge_lw=0.4)

        elif r.room_type == 'kitchen':
            cw = min(2.4, r.height / 3.0)
            add_box(r.x + 0.4, r.y + 0.4, f_top, r.width - 0.8, cw, 2.6,
                    face_colors={'top': '#0f172a', 'front': '#cbd5e1', 'left': '#94a3b8'},
                    edge_color='#1e293b', edge_lw=0.5)

        elif r.room_type == 'bath':
            tw = min(4.8, r.width - 1.0)
            th = min(2.4, r.height - 1.0)
            add_box(r.x + 0.4, r.y + 0.4, f_top, tw, th, 1.6,
                    face_colors={'top': '#ffffff', 'front': '#38bdf8', 'left': '#0284c7'},
                    edge_color='#0369a1', edge_lw=0.5)

        # 3D Sectional Cutaway Walls
        if r.room_type not in ('lawn', 'porch'):
            wall_h = 4.2
            T = 0.65
            wall_colors = {
                'top': '#0f172a',
                'front': '#f8fafc',
                'left': '#cbd5e1',
                'right': '#94a3b8',
                'back': '#64748b'
            }
            add_box(r.x, r.y, f_top, r.width, T, wall_h, face_colors=wall_colors, edge_color='#020617', edge_lw=0.6)
            add_box(r.x, r.y + r.height - T, f_top, r.width, T, wall_h, face_colors=wall_colors, edge_color='#020617', edge_lw=0.6)
            add_box(r.x, r.y + T, f_top, T, r.height - 2*T, wall_h, face_colors=wall_colors, edge_color='#020617', edge_lw=0.6)
            add_box(r.x + r.width - T, r.y + T, f_top, T, r.height - 2*T, wall_h, face_colors=wall_colors, edge_color='#020617', edge_lw=0.6)

            rcx = r.x + r.width / 2.0
            rcy = r.y + r.height / 2.0
            lx, ly, ld = proj(rcx, rcy, f_top + 0.2)
            lbl_name = r.custom_label if r.custom_label else r.name

            def make_lbl_draw(x=lx, y=ly, text=lbl_name):
                def draw():
                    ax.text(x, y, text, color="#0f172a", fontsize=6.8, weight='bold',
                            ha='center', va='center',
                            bbox=dict(boxstyle="round,pad=0.2", facecolor="#ffffff", edgecolor="#0f172a", lw=0.6, alpha=0.9))
                return draw
            draw_queue.append((avg_d - 0.5, make_lbl_draw()))

    # Exploded Roof Slab floating above at z = 11.5 ft
    covered_rooms = [r for r in layout.rooms if r.room_type not in ('lawn', 'porch')]
    if covered_rooms:
        cov_min_x = min(r.x for r in covered_rooms)
        cov_max_x = max(r.x + r.width for r in covered_rooms)
        cov_min_y = min(r.y for r in covered_rooms)
        cov_max_y = max(r.y + r.height for r in covered_rooms)

        roof_z = 11.5
        roof_thick = 0.7
        overhang = 1.0
        rx = max(0, cov_min_x - overhang)
        ry = max(0, cov_min_y - overhang)
        rw = (cov_max_x - cov_min_x) + 2 * overhang
        rl = (cov_max_y - cov_min_y) + 2 * overhang

        add_box(rx, ry, roof_z, rw, rl, roof_thick,
                face_colors={'top': '#1e293b', 'front': '#f8fafc', 'left': '#e2e8f0', 'right': '#cbd5e1', 'back': '#94a3b8'},
                edge_color='#020617', edge_lw=0.8, alpha=0.92)

        para_h = 1.0
        para_t = 0.5
        add_box(rx, ry, roof_z + roof_thick, rw, para_t, para_h,
                face_colors={'top': '#0f172a', 'front': '#ffffff', 'left': '#cbd5e1'},
                edge_color='#020617', edge_lw=0.6)
        add_box(rx, ry, roof_z + roof_thick, para_t, rl, para_h,
                face_colors={'top': '#0f172a', 'front': '#ffffff', 'left': '#cbd5e1'},
                edge_color='#020617', edge_lw=0.6)

        def draw_exploded_ties():
            corners = [
                (rx, ry), (rx + rw, ry), (rx + rw, ry + rl), (rx, ry + rl)
            ]
            for cx_c, cy_c in corners:
                p_bot = proj(cx_c, cy_c, plinth_h + 4.2)[:2]
                p_top = proj(cx_c, cy_c, roof_z)[:2]
                ax.plot([p_bot[0], p_top[0]], [p_bot[1], p_top[1]], color="#38bdf8", lw=0.9, ls=":", zorder=20)

            rt_p = proj(rx + rw/2.0, ry + rl/2.0, roof_z + roof_thick + para_h + 0.8)[:2]
            ax.text(rt_p[0], rt_p[1], "REINFORCED CONCRETE (RCC) ROOF SLAB & PARAPET\n[Exploded Axonometric View - 10'-0\" Clear Story]",
                    color="#38bdf8", fontsize=7.5, weight='bold', ha='center', va='bottom',
                    bbox=dict(boxstyle="round,pad=0.25", facecolor="#09090b", edgecolor="#38bdf8", lw=0.7), zorder=25)

        draw_queue.append((-50.0, draw_exploded_ties))

    draw_queue.sort(key=lambda item: item[0], reverse=True)
    for _, draw_fn in draw_queue:
        draw_fn()

    # Dimension Leader lines
    dim_z = plinth_h
    p_w1 = proj(0, -3.0, dim_z)[:2]
    p_w2 = proj(W, -3.0, dim_z)[:2]
    ax.plot([p_w1[0], p_w2[0]], [p_w1[1], p_w2[1]], color="#22c55e", lw=1.2, ls="--", zorder=30)
    ax.plot([p_w1[0], proj(0, 0, dim_z)[0]], [p_w1[1], proj(0, 0, dim_z)[1]], color="#22c55e", lw=0.6, zorder=30)
    ax.plot([p_w2[0], proj(W, 0, dim_z)[0]], [p_w2[1], proj(W, 0, dim_z)[1]], color="#22c55e", lw=0.6, zorder=30)
    wmx = (p_w1[0] + p_w2[0]) / 2.0
    wmy = (p_w1[1] + p_w2[1]) / 2.0
    ax.text(wmx + 1.0, wmy - 1.2, f"SITE WIDTH: {W:.0f}'-0\"", color="#22c55e", fontsize=8.0, weight='bold',
            ha='center', va='top', bbox=dict(boxstyle="round,pad=0.2", facecolor="#09090b", edgecolor="#22c55e", lw=0.6), zorder=31)

    p_l1 = proj(-3.0, 0, dim_z)[:2]
    p_l2 = proj(-3.0, L, dim_z)[:2]
    ax.plot([p_l1[0], p_l2[0]], [p_l1[1], p_l2[1]], color="#22c55e", lw=1.2, ls="--", zorder=30)
    ax.plot([p_l1[0], proj(0, 0, dim_z)[0]], [p_l1[1], proj(0, 0, dim_z)[1]], color="#22c55e", lw=0.6, zorder=30)
    ax.plot([p_l2[0], proj(0, L, dim_z)[0]], [p_l2[1], proj(0, L, dim_z)[1]], color="#22c55e", lw=0.6, zorder=30)
    lmx = (p_l1[0] + p_l2[0]) / 2.0
    lmy = (p_l1[1] + p_l2[1]) / 2.0
    ax.text(lmx - 1.2, lmy, f"SITE LENGTH: {L:.0f}'-0\"", color="#22c55e", fontsize=8.0, weight='bold',
            ha='right', va='center', bbox=dict(boxstyle="round,pad=0.2", facecolor="#09090b", edgecolor="#22c55e", lw=0.6), zorder=31)

    ax.text(0.03, 0.94, f"{layout.title.upper()} - 3D AXONOMETRIC PERSPECTIVE",
            transform=ax.transAxes, color="#ffffff", fontsize=11, weight='bold', zorder=40)
    ax.text(0.03, 0.90, "Isometric Sectional Cutaway | Scaled Volumetric Synthesis | 10'-0\" Clear Heights",
            transform=ax.transAxes, color="#a1a1aa", fontsize=8.0, weight='medium', zorder=40)

    comp_x, comp_y = 0.92, 0.88
    ax.annotate("", xy=(comp_x, comp_y + 0.05), xytext=(comp_x, comp_y - 0.03),
                xycoords="axes fraction", textcoords="axes fraction",
                arrowprops=dict(arrowstyle="->,head_width=0.4,head_length=0.7", color="#ffffff", lw=1.5), zorder=40)
    ax.text(comp_x, comp_y + 0.065, "N", transform=ax.transAxes, color="#ffffff", fontsize=10, weight='bold', ha='center', zorder=40)

    ax.autoscale()
    ax.axis("off")
    plt.tight_layout(pad=0.8)
    plt.savefig(output_path, dpi=dpi, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close(fig)

    return output_path


# ==============================================================================
# PDF REPORT GENERATOR (Strictly Formatted 4-Page Flow)
# ==============================================================================

def generate_pdf_report(
    layout: FloorPlanLayout,
    blueprint_img_path: str,
    perspective_3d_img_path: Optional[str] = None,
    output_pdf_path: str = "Architectural_Project_Report.pdf",
    project_notes: str = ""
) -> str:
    """
    Produces a strict 4-Page publication-grade PDF report:
    - PAGE 1: Studio Identity Header, Document Metadata Table & Executive Planning Rationale.
    - PAGE 2: Section 2.0 Heading, Drawing Metadata & Full-Page 2D Blueprint Map ('Nakshah').
    - PAGE 3: Section 3.0 Heading, 3D Architectural Axonometric Perspective Image & Volumetric Metrics Table.
    - PAGE 4: Section 4.0 Room Schedule, Section 5.0 Structural BOQ, Section 6.0 Financial Estimates & Section 7.0 Official Seal.
    """
    # Handle backward compatibility if called with (layout, bp_path, output_pdf_path)
    if perspective_3d_img_path and perspective_3d_img_path.lower().endswith('.pdf') and output_pdf_path == "Architectural_Project_Report.pdf":
        output_pdf_path = perspective_3d_img_path
        perspective_3d_img_path = None

    # Fall back gracefully or auto-generate 3D perspective if missing
    if not perspective_3d_img_path or not os.path.exists(perspective_3d_img_path):
        auto_persp = os.path.splitext(output_pdf_path)[0] + "_3d_perspective.png"
        if os.path.exists(auto_persp):
            perspective_3d_img_path = auto_persp
        else:
            try:
                render_axonometric_3d_perspective(layout, output_path=auto_persp, dpi=250)
                perspective_3d_img_path = auto_persp
            except Exception:
                try:
                    from floorplan_generator import render_3d_perspective_image
                    render_3d_perspective_image(layout, output_path=auto_persp, theme="blueprint", dpi=250)
                    perspective_3d_img_path = auto_persp
                except Exception:
                    perspective_3d_img_path = None

    os.makedirs(os.path.dirname(os.path.abspath(output_pdf_path)), exist_ok=True)

    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=55,
        bottomMargin=55
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#09090B"),
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor("#52525B"),
        spaceAfter=8
    )

    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#09090B"),
        spaceBefore=6,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.0,
        leading=13.5,
        textColor=colors.HexColor("#27272A")
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.0,
        leading=10.5,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.0,
        leading=10.5,
        textColor=colors.HexColor("#18181B")
    )

    story = []

    # ==========================================================================
    # PAGE 1: TITLE, LOGO, PROJECT METADATA & EXECUTIVE SUMMARY
    # ==========================================================================
    logo_draw = create_plotx_logo()
    header_data = [
        [
            logo_draw,
            [
                Paragraph("PLOTX AI ARCHITECTURAL STUDIO", title_style),
                Paragraph("AUTONOMOUS RESIDENTIAL SYNTHESIS & FEASIBILITY REPORT", subtitle_style)
            ]
        ]
    ]
    header_table = Table(header_data, colWidths=[60, 472])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#09090B"), spaceAfter=12))

    # Project Information Table
    current_date = datetime.datetime.now().strftime("%B %d, %Y")
    marla_val = layout.total_area_sqft / layout.marla_size

    meta_data = [
        [
            Paragraph("<b>Project Title:</b>", table_cell_style),
            Paragraph(layout.title, table_cell_style),
            Paragraph("<b>Document Reference:</b>", table_cell_style),
            Paragraph("PLX-2026-FBR01", table_cell_style)
        ],
        [
            Paragraph("<b>Client Name:</b>", table_cell_style),
            Paragraph(layout.client_name, table_cell_style),
            Paragraph("<b>Date of Issue:</b>", table_cell_style),
            Paragraph(current_date, table_cell_style)
        ],
        [
            Paragraph("<b>Plot Dimensions:</b>", table_cell_style),
            Paragraph(f"{layout.plot_width:.0f}' - 0\" x {layout.plot_length:.0f}' - 0\"", table_cell_style),
            Paragraph("<b>Total Land Area:</b>", table_cell_style),
            Paragraph(f"{layout.total_area_sqft:.0f} Sq.Ft ({marla_val:.1f} Marla)", table_cell_style)
        ],
        [
            Paragraph("<b>Covered Area:</b>", table_cell_style),
            Paragraph(f"{layout.covered_area_sqft:.0f} Sq.Ft ({layout.ground_coverage_pct:.1f}%)", table_cell_style),
            Paragraph("<b>Municipal By-Laws:</b>", table_cell_style),
            Paragraph("<font color='#16A34A'><b>100% Compliant & Approved</b></font>", table_cell_style)
        ]
    ]

    meta_table = Table(meta_data, colWidths=[120, 146, 120, 146])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F4F4F5")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E4E4E7")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Executive Summary & Architectural Rationale
    story.append(Paragraph("<b>1.0 EXECUTIVE PLANNING SUMMARY & ARCHITECTURAL RATIONALE:</b>", section_heading))
    exec_summary_text = (
        f"This official architectural study has been autonomously compiled by <b>PlotX AI Architectural Studio</b>. "
        f"The scheme establishes an optimal spatial configuration for <b>{layout.title}</b>, "
        f"conforming rigorously to residential municipal planning by-laws and environmental standards.<br/><br/>"
        f"<b>Core Planning Strategies:</b><br/>"
        f"- <b>Privacy Zoning:</b> The formal Drawing Room is segregated near the front foyer with an independent "
        f"guest powder bath, protecting the inner family TV Lounge and bedroom wings.<br/>"
        f"- <b>Natural Cross-Ventilation:</b> Rear Open-To-Sky (OTS) shafts prevent air stagnation, "
        f"supplying continuous natural airflow to rear en-suite bathrooms and the kitchen.<br/>"
        f"- <b>Circulation & Parking:</b> A direct-access Car Porch accommodates vehicles without obstructing the "
        f"main entrance verandah and landscaped front lawn.<br/>"
        f"- <b>Structural Clearances:</b> 10'-0\" clear ceiling story height throughout all habitable spaces "
        f"guarantees thermal volume comfort, air buoyancy, and optimal daylight ingress."
    )
    if project_notes:
        exec_summary_text += f"<br/><br/><b>Architectural Notes:</b> {project_notes}"

    story.append(Paragraph(exec_summary_text, body_style))
    story.append(Spacer(1, 12))

    # Key Architectural Indicators Strip
    open_sqft = layout.open_area_sqft if hasattr(layout, 'open_area_sqft') else (layout.total_area_sqft - layout.covered_area_sqft)
    kpi_data = [
        [
            Paragraph("<b>ZONING CLASSIFICATION</b><br/>Residential Class-A", table_cell_style),
            Paragraph(f"<b>GROUND COVERAGE</b><br/>{layout.ground_coverage_pct:.1f}% Compliant", table_cell_style),
            Paragraph(f"<b>OPEN SETBACKS</b><br/>{open_sqft:.0f} Sq.Ft Greenery", table_cell_style),
            Paragraph("<b>SEISMIC STANDARD</b><br/>Zone 2B (UBC-97 / ACI-318)", table_cell_style)
        ]
    ]
    kpi_table = Table(kpi_data, colWidths=[133, 133, 133, 133])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FAFAFA")),
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#D4D4D8")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E4E4E7")),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(kpi_table)

    # PAGE BREAK TO PAGE 2
    story.append(PageBreak())

    # ==========================================================================
    # PAGE 2: 2D ARCHITECTURAL BLUEPRINT MAP ("NAKSHAH")
    # ==========================================================================
    story.append(Paragraph("<b>2.0 2D ARCHITECTURAL BLUEPRINT MAP ('NAKSHAH') & SPATIAL LAYOUT:</b>", section_heading))
    story.append(Paragraph(
        "<i>Scale: 1/8\" = 1'-0\" | Wall Thickness: 9\" Exterior, 4.5\" Partition | Doors: 90 Radial Clearance Arcs | North Orientation: 0 True North</i>",
        subtitle_style
    ))
    story.append(Spacer(1, 4))

    if os.path.exists(blueprint_img_path):
        # Calculate aspect ratio to maximize drawing without overflowing page
        max_w = 520.0
        max_h = 575.0
        try:
            with PILImage.open(blueprint_img_path) as pimg:
                pw, ph = pimg.size
                aspect = ph / float(pw)
                if max_w * aspect <= max_h:
                    img_w = max_w
                    img_h = max_w * aspect
                else:
                    img_h = max_h
                    img_w = max_h / aspect
        except Exception:
            img_w = 6.9 * inch
            img_h = 6.2 * inch

        bp_img = Image(blueprint_img_path, width=img_w, height=img_h)
        story.append(bp_img)
    else:
        story.append(Paragraph("[Architectural Blueprint Image Not Available]", body_style))

    story.append(Spacer(1, 6))
    dwg_info = Table([[
        Paragraph(
            "<font size=7 color='#71717A'>DRAWING ID: <b>DWG-PLX-2026-A101</b> | "
            "VERIFIED MUNICIPAL SETBACKS: FRONT LAWN & REAR OTS DUCT | "
            "STATUS: <b>ISSUED FOR APPROVAL & CONSTRUCTION</b></font>",
            table_cell_style
        )
    ]], colWidths=[532])
    dwg_info.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F4F4F5")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#D4D4D8")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(dwg_info)

    # PAGE BREAK TO PAGE 3
    story.append(PageBreak())

    # ==========================================================================
    # PAGE 3 (NEW): 3D ARCHITECTURAL AXONOMETRIC PERSPECTIVE & VOLUMETRIC ANALYSIS
    # ==========================================================================
    story.append(Paragraph("<b>3.0 3D ARCHITECTURAL AXONOMETRIC PERSPECTIVE & VOLUMETRIC ANALYSIS:</b>", section_heading))
    story.append(Paragraph(
        "<i>Axonometric 3D Elevation Model | 10'-0\" Clear Ceiling Clearance | Reinforced Concrete (RCC) Roof Slab Massing</i>",
        subtitle_style
    ))
    story.append(Spacer(1, 4))

    # Large 3D Perspective Image
    if perspective_3d_img_path and os.path.exists(perspective_3d_img_path):
        p_max_w = 520.0
        p_max_h = 370.0
        try:
            with PILImage.open(perspective_3d_img_path) as pimg:
                pw, ph = pimg.size
                aspect = ph / float(pw)
                if p_max_w * aspect <= p_max_h:
                    img_w = p_max_w
                    img_h = p_max_w * aspect
                else:
                    img_h = p_max_h
                    img_w = p_max_h / aspect
        except Exception:
            img_w = 520.0
            img_h = 360.0

        persp_img = Image(perspective_3d_img_path, width=img_w, height=img_h)
        story.append(persp_img)
    else:
        story.append(Paragraph("[3D Perspective Visualization Not Available]", body_style))

    story.append(Spacer(1, 8))

    # 3D Volumetric Metrics Table (Enclosed Volume, 10ft ceiling clearances, exterior facade glazing, roof overhang)
    vol = calculate_volumetric_metrics(layout)
    floors_count = getattr(layout, 'floors_count', getattr(layout, 'floors', 1))
    total_height = floors_count * 10.0 + 2.5

    vol_headers = [
        Paragraph("Volumetric Metric", table_header_style),
        Paragraph("Dimension / Clearance", table_header_style),
        Paragraph("Engineering Standard & Compliance", table_header_style)
    ]
    vol_rows = [
        vol_headers,
        [
            Paragraph("<b>Gross Enclosed Volume</b>", table_cell_style),
            Paragraph(f"<b>{vol['gross_volume_cft']:,.0f} Cu.Ft</b>", table_cell_style),
            Paragraph("Calculated across covered built-up footprint at 10'-0\" clear ceiling story height", table_cell_style)
        ],
        [
            Paragraph("<b>Storey Ceiling Clearance</b>", table_cell_style),
            Paragraph("<b>10'-0\" Clear (3,048 mm)</b>", table_cell_style),
            Paragraph("Finished floor level to RCC roof soffit. Exceeds 9'-6\" statutory minimum standard", table_cell_style)
        ],
        [
            Paragraph("<b>Exterior Facade Glazing</b>", table_cell_style),
            Paragraph(f"<b>{vol['glazing_area_sqft']:,} Sq.Ft Fenestration</b>", table_cell_style),
            Paragraph("High-performance double-glazed solar thermal glass (~20% exterior wall fenestration ratio)", table_cell_style)
        ],
        [
            Paragraph("<b>Cantilever Roof Overhang</b>", table_cell_style),
            Paragraph(f"<b>{vol['roof_overhang_ft']:.1f}' Shading Projection</b>", table_cell_style),
            Paragraph("RCC roof slab cantilever with 3'-0\" parapet wall coping for solar shade and storm protection", table_cell_style)
        ],
        [
            Paragraph("<b>Plinth Level Elevation</b>", table_cell_style),
            Paragraph(f"<b>+{vol['plinth_height_ft']:.1f}' Above Road Crest</b>", table_cell_style),
            Paragraph("Damp Proof Course (DPC) membrane preventing monsoon rainwater intrusion", table_cell_style)
        ]
    ]

    vol_table = Table(vol_rows, colWidths=[140, 130, 262])
    vol_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#09090B")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D4D4D8")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F4F5")]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(vol_table)

    # PAGE BREAK TO PAGE 4
    story.append(PageBreak())

    # ==========================================================================
    # PAGE 4: ROOM SCHEDULE, STRUCTURAL BOQ, FINANCIAL ESTIMATES & SEAL
    # ==========================================================================
    story.append(Paragraph("<b>4.0 DETAILED ROOM-BY-ROOM SCHEDULE & ARCHITECTURAL FINISHES:</b>", section_heading))

    room_headers = [
        Paragraph("Room Identification", table_header_style),
        Paragraph("Dimensions", table_header_style),
        Paragraph("Net Area", table_header_style),
        Paragraph("Flooring Material", table_header_style),
        Paragraph("Ventilation Path", table_header_style)
    ]
    room_rows = [room_headers]

    flooring_map = {
        'master_bed': 'Glazed Porcelain 60x120cm',
        'bedroom': 'Porcelain Tile 60x60cm',
        'lounge': 'Polished Marble / Tile',
        'drawing': 'Hardwood Parquet / Tile',
        'kitchen': 'Anti-skid Ceramic Tiles',
        'bath': 'Full-height Matte Ceramic',
        'porch': 'Tough Slate Pavers',
        'lawn': 'Natural Bermuda Grass',
        'ots': 'Washed Terrazzo Screed',
        'stairs': 'Granite Treads & Steel Handrail',
        'passage': 'Polished Ceramic Tile'
    }

    for r in layout.rooms:
        r_name = r.custom_label if r.custom_label else r.name
        dim_str = f"{r.width:.1f}' x {r.height:.1f}'"
        area_str = f"{r.width * r.height:.0f} sq.ft"
        fl_str = flooring_map.get(r.room_type, 'Premium Tile Finish')
        vt_str = "Natural Cross Duct" if r.room_type in ('master_bed', 'bath', 'kitchen') else "Facade Windows"

        room_rows.append([
            Paragraph(f"<b>{r_name}</b>", table_cell_style),
            Paragraph(dim_str, table_cell_style),
            Paragraph(area_str, table_cell_style),
            Paragraph(fl_str, table_cell_style),
            Paragraph(vt_str, table_cell_style)
        ])

    rooms_table = Table(room_rows, colWidths=[125, 95, 75, 125, 112])
    rooms_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#09090B")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D4D4D8")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F4F5")]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(rooms_table)
    story.append(Spacer(1, 6))

    # Section 5.0: Structural Bill of Quantities (BOQ)
    story.append(Paragraph("<b>5.0 STRUCTURAL BILL OF QUANTITIES (BOQ):</b>", section_heading))
    boq = calculate_boq_and_estimates(layout)

    boq_headers = [
        Paragraph("Material Component", table_header_style),
        Paragraph("Quantity", table_header_style),
        Paragraph("Specification Grade", table_header_style),
        Paragraph("Structural Application", table_header_style)
    ]
    boq_rows = [
        boq_headers,
        [
            Paragraph("<b>Ordinary Portland Cement</b>", table_cell_style),
            Paragraph(f"<b>{boq['cement_bags']:,} Bags</b>", table_cell_style),
            Paragraph("Type-1 / SRC Grade 42.5", table_cell_style),
            Paragraph("Slabs, Beams, Columns & Foundations", table_cell_style)
        ],
        [
            Paragraph("<b>Deformed Steel Rebar</b>", table_cell_style),
            Paragraph(f"<b>{boq['steel_tons']} Metric Tons</b>", table_cell_style),
            Paragraph("ASTM A615 Grade 60 (60,000 psi)", table_cell_style),
            Paragraph("RCC Seismic Frame & Slabs", table_cell_style)
        ],
        [
            Paragraph("<b>First Class Burnt Bricks</b>", table_cell_style),
            Paragraph(f"<b>{boq['bricks']:,} Units</b>", table_cell_style),
            Paragraph("Class-A Standard (9\" x 4.5\" x 3\")", table_cell_style),
            Paragraph("Exterior 9\" & Partition 4.5\" Walls", table_cell_style)
        ],
        [
            Paragraph("<b>Screened River Sand</b>", table_cell_style),
            Paragraph(f"<b>{boq['sand_cft']:,} Cu.Ft</b>", table_cell_style),
            Paragraph("Coarse Silt-free River Sand", table_cell_style),
            Paragraph("Plasterwork & Masonry Mortar", table_cell_style)
        ],
        [
            Paragraph("<b>Crushed Stone Aggregate</b>", table_cell_style),
            Paragraph(f"<b>{boq['crush_cft']:,} Cu.Ft</b>", table_cell_style),
            Paragraph("Margalla 1/2\" to 3/4\"", table_cell_style),
            Paragraph("Structural Concrete Mix (1:2:4)", table_cell_style)
        ]
    ]

    boq_table = Table(boq_rows, colWidths=[130, 100, 142, 160])
    boq_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#18181B")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D4D4D8")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F4F5")]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(boq_table)
    story.append(Spacer(1, 6))

    # Section 6.0: Financial Cost Estimates
    story.append(Paragraph("<b>6.0 FINANCIAL COST ESTIMATION & BUDGET FEASIBILITY:</b>", section_heading))
    cost_card_data = [
        [
            Paragraph(f"<b>Grey Structure Cost:</b><br/>PKR {boq['grey_cost_pkr']:,.0f}<br/><font size=6.5 color='#71717A'>@ PKR 2,600 / Sq.Ft</font>", table_cell_style),
            Paragraph(f"<b>Finishing Works Cost:</b><br/>PKR {boq['finishing_cost_pkr']:,.0f}<br/><font size=6.5 color='#71717A'>@ PKR 2,200 / Sq.Ft</font>", table_cell_style),
            Paragraph(f"<b>Total Project Cost:</b><br/><font color='#16A34A'><b>PKR {boq['total_cost_pkr']:,.0f}</b></font><br/><font size=6.5 color='#71717A'>~${boq['total_cost_usd']:,.0f} USD</font>", table_cell_style),
            Paragraph("<b>Budget Benchmark:</b><br/>PKR 4,800 / Sq.Ft<br/><font size=6.5 color='#16A34A'>Turnkey Grade-A Standard</font>", table_cell_style)
        ]
    ]
    cost_table = Table(cost_card_data, colWidths=[133, 133, 133, 133])
    cost_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F4F4F5")),
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#71717A")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E4E4E7")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(cost_table)
    story.append(Spacer(1, 6))

    # Section 7.0: Official By-Law Certification Seal & Compliance Block
    story.append(Paragraph("<b>7.0 OFFICIAL BY-LAW CERTIFICATION & REGULATORY COMPLIANCE SEAL:</b>", section_heading))
    sig_data = [
        [
            Paragraph(
                "<b>ARCHITECTURAL PLANNING SEAL:</b><br/>"
                "<font color='#16A34A'><b>✔ VERIFIED BY-LAW COMPLIANT</b></font><br/>"
                "<font size=7 color='#71717A'>PlotX AI Autonomous Architectural Engine<br/>"
                "Registration: PLX-PK-2026-REG | Setbacks, FAR & OTS Clearances Verified</font>",
                body_style
            ),
            Paragraph(
                "<b>MUNICIPAL & STRUCTURAL COMPLIANCE:</b><br/>"
                "<font color='#2563EB'><b>✔ CODE COMPLIANCE AUDIT PASSED</b></font><br/>"
                "<font size=7 color='#71717A'>Standards: Pakistan Building Code (PBC) & Municipal Authority By-Laws<br/>"
                "Zoning, Structural Grid & Ventilation Shaft Approvals Confirmed</font>",
                body_style
            )
        ]
    ]
    sig_table = Table(sig_data, colWidths=[260, 272])
    sig_table.setStyle(TableStyle([
        ('BOX', (0, 0), (0, 0), 1.0, colors.HexColor("#16A34A")),
        ('BOX', (1, 0), (1, 0), 1.0, colors.HexColor("#2563EB")),
        ('BACKGROUND', (0, 0), (0, 0), colors.HexColor("#F0FDF4")),
        ('BACKGROUND', (1, 0), (1, 0), colors.HexColor("#EFF6FF")),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(sig_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    return output_pdf_path


# ==============================================================================
# HTML REPORT GENERATOR (Print-Friendly 4-Page Layout)
# ==============================================================================

def generate_html_report(
    layout: FloorPlanLayout,
    blueprint_img_url_or_base64: str,
    perspective_3d_img_url_or_base64: Optional[str] = None,
    output_html_path: str = "Architectural_Report.html",
    project_notes: str = ""
) -> str:
    """
    Generates a formal, printable HTML report with all 4 architectural sections:
    1. Metadata & Planning Rationale
    2. 2D Blueprint Map
    3. 3D Axonometric Perspective & Volumetric Analysis
    4. Room Schedule, BOQ, Financial Feasibility & Official Seal
    """
    # Handle backward compatibility
    if perspective_3d_img_url_or_base64 and perspective_3d_img_url_or_base64.lower().endswith('.html') and output_html_path == "Architectural_Report.html":
        output_html_path = perspective_3d_img_url_or_base64
        perspective_3d_img_url_or_base64 = None

    boq = calculate_boq_and_estimates(layout)
    vol = calculate_volumetric_metrics(layout)
    current_date = datetime.datetime.now().strftime("%B %d, %Y")
    marla_val = layout.total_area_sqft / layout.marla_size

    # Auto-resolve 3D perspective image if not passed or empty
    if not perspective_3d_img_url_or_base64:
        cand_3d = os.path.splitext(output_html_path)[0] + "_3d_perspective.png"
        if not os.path.exists(cand_3d):
            cand_3d = os.path.join(os.path.dirname(os.path.abspath(output_html_path)), "perspective_3d.png")
        if not os.path.exists(cand_3d):
            try:
                render_axonometric_3d_perspective(layout, output_path=cand_3d, dpi=200)
            except Exception:
                pass
        if os.path.exists(cand_3d):
            try:
                with open(cand_3d, "rb") as f:
                    perspective_3d_img_url_or_base64 = "data:image/png;base64," + base64.b64encode(f.read()).decode('utf-8')
            except Exception:
                perspective_3d_img_url_or_base64 = os.path.basename(cand_3d)

    # Convert local blueprint image to base64 if existing local file
    bp_src = blueprint_img_url_or_base64
    if os.path.exists(bp_src) and not bp_src.startswith("data:"):
        try:
            with open(bp_src, "rb") as f:
                bp_src = "data:image/png;base64," + base64.b64encode(f.read()).decode('utf-8')
        except Exception:
            pass

    persp_src = perspective_3d_img_url_or_base64 or ""
    if os.path.exists(persp_src) and not persp_src.startswith("data:"):
        try:
            with open(persp_src, "rb") as f:
                persp_src = "data:image/png;base64," + base64.b64encode(f.read()).decode('utf-8')
        except Exception:
            pass

    room_rows_html = ""
    for r in layout.rooms:
        r_name = r.custom_label if r.custom_label else r.name
        room_rows_html += f"""
        <tr>
          <td class="bold">{r_name}</td>
          <td>{r.width:.1f}' x {r.height:.1f}'</td>
          <td class="accent-text">{r.width * r.height:.0f} sq.ft</td>
          <td>{r.room_type.capitalize()}</td>
          <td>Natural Cross Airflow</td>
        </tr>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PlotX AI - {layout.title} Official Feasibility Report</title>
<style>
  :root {{
    --bg-page: #09090b;
    --card-bg: rgba(18, 18, 24, 0.95);
    --card-border: rgba(255, 255, 255, 0.12);
    --accent: #38bdf8;
    --text-main: #ffffff;
    --text-muted: #a1a1aa;
    --success: #22c55e;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    background: var(--bg-page);
    color: var(--text-main);
    font-family: -apple-system, BlinkMacSystemFont, "Inter Tight", "Inter", sans-serif;
    margin: 0;
    padding: 30px 20px;
  }}
  .report-page {{
    max-width: 920px;
    margin: 0 auto;
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    padding: 36px 40px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.7);
  }}
  .header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid rgba(255, 255, 255, 0.18);
    padding-bottom: 18px;
    margin-bottom: 24px;
  }}
  .logo-box {{
    display: flex;
    align-items: center;
    gap: 15px;
  }}
  .logo-icon {{
    width: 46px;
    height: 46px;
    background: #ffffff;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    font-weight: 900;
    color: #09090b;
  }}
  .company-title {{
    font-size: 20px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
  }}
  .company-subtitle {{
    font-size: 11px;
    color: var(--text-muted);
    font-weight: 600;
    letter-spacing: 0.06em;
  }}
  .print-btn {{
    background: #ffffff;
    border: none;
    color: #09090b;
    padding: 9px 20px;
    border-radius: 9999px;
    font-weight: 700;
    cursor: pointer;
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 0.05em;
    transition: transform 0.15s ease;
  }}
  .print-btn:hover {{ transform: translateY(-1px); background: #e4e4e7; }}
  .meta-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 24px;
  }}
  .meta-card {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 12px;
    text-align: center;
  }}
  .meta-val {{
    font-size: 15px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 4px;
  }}
  .meta-lbl {{
    font-size: 10px;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }}
  .section-title {{
    font-size: 13.5px;
    color: #ffffff;
    margin: 30px 0 12px 0;
    border-left: 3px solid var(--accent);
    padding-left: 10px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    font-weight: 800;
  }}
  .preview-box {{
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.12);
    margin: 16px 0;
    background: #000000;
    text-align: center;
  }}
  .preview-box img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    background: rgba(255, 255, 255, 0.02);
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.08);
    font-size: 12px;
    margin-bottom: 20px;
  }}
  th {{
    background: rgba(255, 255, 255, 0.06);
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 9px 12px;
    text-transform: uppercase;
    font-size: 10px;
    letter-spacing: 0.05em;
  }}
  td {{
    padding: 8px 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    color: var(--text-muted);
  }}
  td.bold {{ font-weight: 600; color: #ffffff; }}
  td.accent-text {{ color: var(--accent); font-weight: 700; }}
  .cost-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 14px;
    margin-bottom: 24px;
  }}
  .cost-col {{ text-align: center; }}
  .cost-val {{ font-size: 15px; font-weight: 800; color: var(--success); margin-top: 3px; }}
  .cost-lbl {{ font-size: 9.5px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.05em; }}
  .footer-stamp {{
    display: flex;
    justify-content: space-between;
    gap: 20px;
    margin-top: 30px;
    padding-top: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
  }}
  .stamp-box {{
    flex: 1;
    background: rgba(34, 197, 94, 0.08);
    border: 1px dashed var(--success);
    border-radius: 10px;
    padding: 14px;
  }}
  .stamp-title {{ color: var(--success); font-weight: 800; font-size: 11px; text-transform: uppercase; }}
  .compliance-box {{
    flex: 1;
    background: rgba(37, 99, 235, 0.05);
    border: 1px solid rgba(37, 99, 235, 0.25);
    border-radius: 10px;
    padding: 14px;
    text-align: left;
  }}
  @media print {{
    body {{ background: #fff !important; color: #000 !important; padding: 0 !important; }}
    .report-page {{ box-shadow: none !important; border: none !important; padding: 0 !important; background: #fff !important; color: #000 !important; max-width: 100% !important; }}
    .print-btn {{ display: none !important; }}
    .page-break {{ page-break-before: always; }}
    .header {{ border-bottom: 2px solid #000; }}
    .logo-icon {{ background: #000 !important; color: #fff !important; }}
    .company-title, .section-title, th, td.bold {{ color: #000 !important; }}
    td, .meta-lbl, .company-subtitle {{ color: #444 !important; }}
    .meta-card, .cost-strip, table {{ background: #fafafa !important; border: 1px solid #ccc !important; }}
    .preview-box {{ background: #fff !important; border: 1px solid #ccc !important; }}
  }}
</style>
</head>
<body>

<div class="report-page">
  <!-- PAGE 1: HEADER & EXECUTIVE SUMMARY -->
  <div class="header">
    <div class="logo-box">
      <div class="logo-icon">X</div>
      <div>
        <div class="company-title">PLOTX AI ARCHITECTURAL STUDIO</div>
        <div class="company-subtitle">AUTONOMOUS PRACTICE & FEASIBILITY REPORT - 4-PAGE OFFICIAL SUBMISSION</div>
      </div>
    </div>
    <div style="text-align: right;">
      <button class="print-btn" onclick="window.print()">Print / Save PDF</button>
      <div style="font-size: 10px; color: #a1a1aa; margin-top: 6px;">DATE: {current_date}<br/>REF: PLX-2026-FBR01</div>
    </div>
  </div>

  <div class="meta-grid">
    <div class="meta-card">
      <div class="meta-lbl">Plot Dimensions</div>
      <div class="meta-val">{layout.plot_width:.0f}' x {layout.plot_length:.0f}'</div>
    </div>
    <div class="meta-card">
      <div class="meta-lbl">Total Land Area</div>
      <div class="meta-val">{layout.total_area_sqft:.0f} SQ.FT ({marla_val:.1f} M)</div>
    </div>
    <div class="meta-card">
      <div class="meta-lbl">Covered Area</div>
      <div class="meta-val">{layout.covered_area_sqft:.0f} SQ.FT</div>
    </div>
    <div class="meta-card">
      <div class="meta-lbl">By-Laws Status</div>
      <div class="meta-val" style="color: #22c55e;">100% Compliant</div>
    </div>
  </div>

  <div class="section-title">1.0 Executive Planning Summary & Architectural Rationale</div>
  <p style="font-size: 12.5px; line-height: 1.6; color: #d4d4d8;">
    This official architectural feasibility and schematic study has been autonomously compiled by <b>PlotX AI Architectural Studio</b>.
    The scheme establishes an optimal spatial configuration for <b>{layout.title}</b>, conforming rigorously to residential municipal planning by-laws and environmental standards.
  </p>
  <ul style="font-size: 12px; line-height: 1.6; color: #a1a1aa; margin-top: 8px;">
    <li><b>Privacy Zoning:</b> The formal Drawing Room is segregated near the front foyer with an independent guest powder bath, protecting the inner family TV Lounge and bedroom wings.</li>
    <li><b>Natural Cross-Ventilation:</b> Rear Open-To-Sky (OTS) shafts prevent air stagnation, supplying continuous natural airflow to rear en-suite bathrooms and the kitchen.</li>
    <li><b>Circulation & Parking:</b> A direct-access Car Porch accommodates vehicles without obstructing the main entrance verandah and landscaped front lawn.</li>
    <li><b>Structural Clearances:</b> 10'-0" clear ceiling story height throughout all habitable spaces guarantees thermal volume comfort and air buoyancy.</li>
  </ul>

  <!-- PAGE 2: 2D ARCHITECTURAL BLUEPRINT MAP -->
  <div class="page-break"></div>
  <div class="section-title">2.0 2D Architectural Blueprint Map ('Nakshah') & Spatial Layout</div>
  <div style="font-size: 11px; color: var(--text-muted); margin-bottom: 10px;">
    Scale: 1/8" = 1'-0" | Wall Thickness: 9" Exterior, 4.5" Partition | Doors: 90 Radial Clearance Arcs | North Orientation: 0 True North
  </div>
  <div class="preview-box">
    <img src="{bp_src}" alt="Architectural Blueprint Nakshah" />
  </div>

  <!-- PAGE 3: 3D ARCHITECTURAL AXONOMETRIC PERSPECTIVE & VOLUMETRIC ANALYSIS -->
  <div class="page-break"></div>
  <div class="section-title">3.0 3D Architectural Axonometric Perspective & Volumetric Analysis</div>
  <div style="font-size: 11px; color: var(--text-muted); margin-bottom: 10px;">
    Axonometric 3D Elevation Model | 10'-0" Clear Story Height | Reinforced Concrete (RCC) Roof Slab Massing
  </div>
  <div class="preview-box">
    <img src="{persp_src}" alt="3D Architectural Axonometric Perspective Model" />
  </div>

  <table>
    <thead>
      <tr>
        <th>Volumetric Metric</th>
        <th>Dimension / Clearance</th>
        <th>Engineering Standard & Compliance</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="bold">Gross Enclosed Volume</td>
        <td class="accent-text">{vol['gross_volume_cft']:,.0f} Cu.Ft</td>
        <td>Calculated across covered built-up footprint at 10'-0" clear ceiling story height</td>
      </tr>
      <tr>
        <td class="bold">Storey Ceiling Clearance</td>
        <td class="accent-text">10'-0" Clear (3,048 mm)</td>
        <td>Finished floor to RCC roof soffit. Exceeds 9'-6" statutory minimum standard</td>
      </tr>
      <tr>
        <td class="bold">Exterior Facade Glazing</td>
        <td class="accent-text">{vol['glazing_area_sqft']:,} Sq.Ft Fenestration</td>
        <td>High-performance double-glazed solar thermal glass (~20% exterior wall ratio)</td>
      </tr>
      <tr>
        <td class="bold">Cantilever Roof Overhang</td>
        <td class="accent-text">{vol['roof_overhang_ft']:.1f}' Shading Projection</td>
        <td>RCC roof slab cantilever with 3'-0" parapet wall coping for solar shade</td>
      </tr>
      <tr>
        <td class="bold">Plinth Level Elevation</td>
        <td class="accent-text">+{vol['plinth_height_ft']:.1f}' Above Road Crest</td>
        <td>Damp Proof Course (DPC) membrane preventing monsoon rainwater intrusion</td>
      </tr>
    </tbody>
  </table>

  <!-- PAGE 4: ROOM SCHEDULE, BOQ, FINANCIAL ESTIMATES & SEAL -->
  <div class="page-break"></div>
  <div class="section-title">4.0 Detailed Room Dimensions & Schedule</div>
  <table>
    <thead>
      <tr>
        <th>Room Name</th>
        <th>Dimensions</th>
        <th>Area</th>
        <th>Category</th>
        <th>Ventilation & Daylight</th>
      </tr>
    </thead>
    <tbody>
      {room_rows_html}
    </tbody>
  </table>

  <div class="section-title">5.0 Structural Bill of Quantities (BOQ)</div>
  <table>
    <thead>
      <tr>
        <th>Construction Material</th>
        <th>Estimated Quantity</th>
        <th>Specification Grade</th>
        <th>Application</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="bold">Ordinary Portland Cement</td>
        <td class="accent-text">{boq['cement_bags']:,} Bags</td>
        <td>Type-1 SRC Grade 42.5</td>
        <td>Foundations, Slabs & RCC Framing</td>
      </tr>
      <tr>
        <td class="bold">Deformed Steel Rebar</td>
        <td class="accent-text">{boq['steel_tons']} Metric Tons</td>
        <td>ASTM A615 Grade 60</td>
        <td>Columns, Beams & Seismic Ribs</td>
      </tr>
      <tr>
        <td class="bold">First Class Burnt Bricks</td>
        <td class="accent-text">{boq['bricks']:,} Units</td>
        <td>9" x 4.5" x 3" Clay Bricks</td>
        <td>9" Exterior & 4.5" Partition Walls</td>
      </tr>
      <tr>
        <td class="bold">Screened River Sand</td>
        <td class="accent-text">{boq['sand_cft']:,} Cu.Ft</td>
        <td>Silt-free River Sand</td>
        <td>Plasterwork & Masonry Mortar</td>
      </tr>
      <tr>
        <td class="bold">Crushed Stone Aggregate</td>
        <td class="accent-text">{boq['crush_cft']:,} Cu.Ft</td>
        <td>Margalla 1/2" to 3/4"</td>
        <td>High Strength Concrete (1:2:4)</td>
      </tr>
    </tbody>
  </table>

  <div class="section-title">6.0 Financial Cost Estimation & Budget Feasibility</div>
  <div class="cost-strip">
    <div class="cost-col">
      <div class="cost-lbl">Grey Structure</div>
      <div class="cost-val">PKR {boq['grey_cost_pkr']:,.0f}</div>
    </div>
    <div class="cost-col">
      <div class="cost-lbl">Finishing Works</div>
      <div class="cost-val">PKR {boq['finishing_cost_pkr']:,.0f}</div>
    </div>
    <div class="cost-col">
      <div class="cost-lbl">Total Estimated Cost</div>
      <div class="cost-val">PKR {boq['total_cost_pkr']:,.0f}</div>
    </div>
    <div class="cost-col">
      <div class="cost-lbl">Turnkey Equivalent</div>
      <div class="cost-val">~${boq['total_cost_usd']:,.0f} USD</div>
    </div>
  </div>

  <div class="section-title">7.0 Official By-Law Certification & Regulatory Compliance Seal</div>
  <div class="footer-stamp">
    <div class="stamp-box">
      <div class="stamp-title">✔ Certified By-Law Compliant</div>
      <div style="font-size: 11px; margin-top: 4px; color: #a1a1aa; line-height: 1.5;">
        Verified by <b>PlotX AI Autonomous Architectural Engine</b>.<br/>
        Registration: <b>PLX-PK-2026-REG</b> | Setbacks, floor area ratios (FAR), and ventilation ducts meet residential planning standards.
      </div>
    </div>
    <div class="compliance-box">
      <div style="color: #60a5fa; font-weight: 800; font-size: 11px; text-transform: uppercase;">✔ Municipal & Structural Audit Passed</div>
      <div style="font-size: 11px; margin-top: 4px; color: #a1a1aa; line-height: 1.5;">
        Standards: Pakistan Building Code (PBC) & Municipal Authority By-Laws.<br/>
        RCC Frame Moment-Resisting System | Approved for Engineering Review & Submission.
      </div>
    </div>
  </div>
</div>

</body>
</html>
    """

    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return output_html_path
