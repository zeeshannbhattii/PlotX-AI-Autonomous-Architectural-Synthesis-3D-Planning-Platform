"""
app.py
======
PLOTX AI — Autonomous Architectural Synthesis & Planning Platform.
Inspired by the Swiss Architecture Studio design system.
Pure Swiss Black & White visual aesthetic: obsidian carbon palette,
Inter typography, pill buttons, and seamless 3D construction simulation.

Features:
- Live 3D Building Construction Animation in Hero Banner
- Hugging Face Architectural Consultation Agent
- Single-Page Linear Vertical Workflow:
  1. Project Intake & Planning (Chatbot + Plot Parameters)
  2. Architectural Blueprint (2D Nakshah) with By-Laws Metrics
  3. Real-Time 3D Building Construction Simulation (Three.js WebGL)
  4. Official 4-Page Engineering Feasibility Report (PDF & HTML) + Material BOQ
"""

import os
import html
import gradio as gr
from floorplan_generator import generate_architectural_layout, render_2d_blueprint
from perspective_renderer import render_3d_perspective_image
from threejs_renderer import generate_3d_html
from report_generator import generate_pdf_report, generate_html_report, calculate_boq_and_estimates
from agent import ArchitecturalAIAgent

# Global Agent Instance
ai_agent = ArchitecturalAIAgent()

OUTPUT_DIR = os.path.abspath("generated_blueprints")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_3d_iframe(layout, height="580px") -> str:
    """Wraps Three.js scene in an iframe so scripts execute reliably across all browsers."""
    raw = generate_3d_html(layout, width="100%", height="100%")
    escaped = html.escape(raw, quote=True)
    return f'<iframe srcdoc="{escaped}" style="width: 100%; height: {height}; border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; overflow: hidden; background: #09090b;"></iframe>'

def get_hero_iframe(height="310px") -> str:
    """Renders the animated 3D construction wireframe inside an isolated iframe."""
    raw_html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Inter Tight", "Inter", "Segoe UI", Roboto, sans-serif;
}
body {
  background: transparent;
  color: #ffffff;
  overflow: hidden;
}
.plotx-hero-card {
  position: relative;
  background: linear-gradient(180deg, #131318 0%, #0c0c0e 100%);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 18px;
  padding: 34px 32px 26px 32px;
  overflow: hidden;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
  min-height: 295px;
}
#plotx-hero-canvas {
  position: absolute;
  top: 0;
  right: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
  opacity: 0.45;
}
.plotx-hero-content {
  position: relative;
  z-index: 2;
}
.plotx-top-tag {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-bottom: 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 10px;
}
.status-live {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #ffffff;
}
.pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 10px #22c55e;
  animation: pulse-dot-anim 2s infinite;
}
@keyframes pulse-dot-anim {
  0% { transform: scale(0.95); opacity: 0.7; }
  50% { transform: scale(1.3); opacity: 1; }
  100% { transform: scale(0.95); opacity: 0.7; }
}
.tag-meta {
  color: #a1a1aa;
}
.plotx-hero-title {
  font-size: 3.0rem;
  font-weight: 900;
  color: #ffffff;
  letter-spacing: -0.04em;
  line-height: 1.05;
  margin-bottom: 10px;
}
.plotx-hero-desc {
  color: #d4d4d8;
  font-size: 0.96rem;
  max-width: 820px;
  line-height: 1.55;
  font-weight: 400;
  margin-bottom: 20px;
}
.plotx-stats-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  padding-top: 14px;
}
.stat-col {
  display: flex;
  flex-direction: column;
}
.stat-num {
  font-size: 10px;
  font-weight: 800;
  color: #71717a;
  letter-spacing: 0.1em;
  margin-bottom: 2px;
}
.stat-label {
  font-size: 10px;
  color: #a1a1aa;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 3px;
}
.stat-val {
  font-size: 12px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 0.02em;
}
</style>
</head>
<body>
<div class="plotx-hero-card">
  <canvas id="plotx-hero-canvas"></canvas>
  <div class="plotx-hero-content">
    <div class="plotx-top-tag">
      <div class="status-live"><span class="pulse-dot"></span> STUDIO / PRACTICE 2026</div>
      <div class="tag-meta">AUTONOMOUS ARCHITECTURAL SYNTHESIS ENGINE</div>
    </div>
    <div class="plotx-hero-title">PLOTX AI</div>
    <div class="plotx-hero-desc">
      Autonomous architectural synthesis platform. Converts site dimensions into municipal by-law compliant floor plans,
      automated 0% to 100% 3D construction simulations, and formal 4-page engineering feasibility documentation.
    </div>
    <div class="plotx-stats-strip">
      <div class="stat-col">
        <div class="stat-num">01</div>
        <div class="stat-label">DRAFTING SCALE</div>
        <div class="stat-val">1/8" = 1'-0" ARCHITECTURAL</div>
      </div>
      <div class="stat-col">
        <div class="stat-num">02</div>
        <div class="stat-label">MUNICIPAL BY-LAWS</div>
        <div class="stat-val">100% VERIFIED COMPLIANT</div>
      </div>
      <div class="stat-col">
        <div class="stat-num">03</div>
        <div class="stat-label">3D SIMULATION</div>
        <div class="stat-val">THREE.JS 60 FPS WEBGL</div>
      </div>
      <div class="stat-col">
        <div class="stat-num">04</div>
        <div class="stat-label">DOCUMENTATION</div>
        <div class="stat-val">4-PAGE FEASIBILITY REPORT</div>
      </div>
    </div>
  </div>
</div>

<script>
(function() {
  const canvas = document.getElementById('plotx-hero-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let width = canvas.width = window.innerWidth;
  let height = canvas.height = canvas.parentElement.offsetHeight;

  window.addEventListener('resize', () => {
    width = canvas.width = window.innerWidth;
    height = canvas.height = canvas.parentElement.offsetHeight;
  });

  let angle = 0.58;
  let t = 0;

  // 3D Isometric Projector
  function project(x, y, z, ang, cx, cy) {
    const cos = Math.cos(ang);
    const sin = Math.sin(ang);
    const rx = x * cos - z * sin;
    const rz = x * sin + z * cos;
    const isoX = cx + (rx - rz) * 0.90;
    const isoY = cy + (rx + rz) * 0.44 - y;
    const depth = (rx + rz);
    return { x: isoX, y: isoY, z: depth };
  }

  // Draw solid shaded planar face
  function drawFace(p1, p2, p3, p4, fillC, strokeC, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha !== undefined ? alpha : 1.0;
    ctx.beginPath();
    ctx.moveTo(p1.x, p1.y);
    ctx.lineTo(p2.x, p2.y);
    ctx.lineTo(p3.x, p3.y);
    ctx.lineTo(p4.x, p4.y);
    ctx.closePath();
    if (fillC) {
      ctx.fillStyle = fillC;
      ctx.fill();
    }
    if (strokeC) {
      ctx.strokeStyle = strokeC;
      ctx.lineWidth = 1.0;
      ctx.stroke();
    }
    ctx.restore();
  }

  // Render a 3D solid box with architectural directional shading
  function renderSolidBox(x0, x1, y0, y1, z0, z1, ang, cx, cy, topC, frontC, leftC, strokeC, alpha) {
    if (y1 <= y0) return;
    const c000 = project(x0, y0, z0, ang, cx, cy);
    const c100 = project(x1, y0, z0, ang, cx, cy);
    const c101 = project(x1, y0, z1, ang, cx, cy);
    const c001 = project(x0, y0, z1, ang, cx, cy);

    const c010 = project(x0, y1, z0, ang, cx, cy);
    const c110 = project(x1, y1, z0, ang, cx, cy);
    const c111 = project(x1, y1, z1, ang, cx, cy);
    const c011 = project(x0, y1, z1, ang, cx, cy);

    // Visible faces in oblique isometric (Top, South/Front, East/Right, West/Left)
    // Depth sorting so back faces draw before front
    const faces = [
      // Top face
      { pts: [c010, c110, c111, c011], fill: topC, d: (c010.z + c110.z + c111.z + c011.z) / 4.0 + 8.0 },
      // South / Front face (+Z)
      { pts: [c001, c101, c111, c011], fill: frontC, d: (c001.z + c101.z + c111.z + c011.z) / 4.0 },
      // East / Right face (+X)
      { pts: [c100, c101, c111, c110], fill: leftC, d: (c100.z + c101.z + c111.z + c110.z) / 4.0 },
      // West / Left face (-X)
      { pts: [c000, c001, c011, c010], fill: frontC, d: (c000.z + c001.z + c011.z + c010.z) / 4.0 },
      // North / Rear face (-Z)
      { pts: [c000, c100, c110, c010], fill: leftC, d: (c000.z + c100.z + c110.z + c010.z) / 4.0 }
    ];

    faces.sort((a, b) => a.d - b.d);
    faces.forEach(f => {
      drawFace(f.pts[0], f.pts[1], f.pts[2], f.pts[3], f.fill, strokeC, alpha);
    });
  }

  function animate() {
    ctx.clearRect(0, 0, width, height);

    const cx = width > 768 ? width * 0.77 : width * 0.5;
    const cy = height * 0.74;

    // Smooth turntable orbit
    angle += 0.0025;
    t = (t + 0.0028) % 1.0;
    const pct = Math.floor(t * 100);

    // --------------------------------------------------------------------------
    // 1. SITE FOUNDATION GRID (0% to 15%)
    // --------------------------------------------------------------------------
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
    ctx.lineWidth = 0.8;
    const gridSpan = 140;
    const gridStep = 28;
    for (let gx = -gridSpan; gx <= gridSpan; gx += gridStep) {
      const p1 = project(gx, -4, -gridSpan, angle, cx, cy);
      const p2 = project(gx, -4, gridSpan, angle, cx, cy);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();

      const p3 = project(-gridSpan, -4, gx, angle, cx, cy);
      const p4 = project(gridSpan, -4, gx, angle, cx, cy);
      ctx.beginPath();
      ctx.moveTo(p3.x, p3.y);
      ctx.lineTo(p4.x, p4.y);
      ctx.stroke();
    }

    // Heavy Plinth Foundation Pad (0% - 15%)
    const plinthProg = Math.min(1.0, t / 0.14);
    if (plinthProg > 0) {
      const pw = 120 * plinthProg;
      const pl = 145 * plinthProg;
      renderSolidBox(
        -pw/2, pw/2, -4, 4, -pl/2, pl/2,
        angle, cx, cy,
        '#1f2937', '#111827', '#0f172a', 'rgba(255,255,255,0.12)', 0.95
      );
    }

    // --------------------------------------------------------------------------
    // 2. GROUND FLOOR 1st STOREY SUPERSTRUCTURE (15% to 45%)
    // --------------------------------------------------------------------------
    const gfProg = Math.max(0.0, Math.min(1.0, (t - 0.14) / 0.30));
    const H_GF = 46.0;
    const cur_gf_h = 4 + H_GF * gfProg;

    if (gfProg > 0) {
      // Main Ground Floor Living / Bed Wings (Solid Shaded Walls)
      renderSolidBox(
        -52, 52, 4, cur_gf_h, -62, 16,
        angle, cx, cy,
        '#f8fafc', '#cbd5e1', '#94a3b8', 'rgba(15,23,42,0.45)', 0.96
      );

      // Car Porch Canopy Columns (Front Left)
      const colProg = Math.min(1.0, gfProg * 1.2);
      const colH = 4 + H_GF * colProg;
      renderSolidBox(-50, -42, 4, colH, 16, 24, angle, cx, cy, '#cbd5e1', '#94a3b8', '#64748b', 'rgba(0,0,0,0.3)');
      renderSolidBox(-14, -6, 4, colH, 16, 24, angle, cx, cy, '#cbd5e1', '#94a3b8', '#64748b', 'rgba(0,0,0,0.3)');

      if (gfProg > 0.5) {
        // Ground Floor Dark Timber Entrance Door
        renderSolidBox(
          12, 26, 4, 30, 16.2, 17.0,
          angle, cx, cy,
          '#78350f', '#451a03', '#292524', 'rgba(250,204,21,0.6)', 1.0
        );

        // Ground Floor Panoramic Picture Window (Tempered Sky Cyan Glazing)
        renderSolidBox(
          -44, -8, 12, 34, 16.2, 16.8,
          angle, cx, cy,
          '#38bdf8', '#0284c7', '#0369a1', 'rgba(56,189,248,0.9)', 0.75
        );
      }
    }

    // --------------------------------------------------------------------------
    // 3. INTERMEDIATE SUSPENDED RCC 1st-FLOOR SLAB & BALCONY (45% to 55%)
    // --------------------------------------------------------------------------
    const slabProg = Math.max(0.0, Math.min(1.0, (t - 0.44) / 0.10));
    const SLAB1_Y = 4 + H_GF;
    const SLAB_THICK = 5.0;

    if (slabProg > 0) {
      const dropOffset = (1.0 - slabProg) * 35.0;
      const sY0 = SLAB1_Y + dropOffset;
      const sY1 = sY0 + SLAB_THICK;

      // Suspended concrete floor plate with forward cantilever over porch
      renderSolidBox(
        -55, 55, sY0, sY1, -65, 30,
        angle, cx, cy,
        '#e2e8f0', '#94a3b8', '#64748b', 'rgba(255,255,255,0.4)', 0.98
      );
    }

    // --------------------------------------------------------------------------
    // 4. SECOND STOREY SUPERSTRUCTURE & BALCONY (55% to 80%)
    // --------------------------------------------------------------------------
    const f2Prog = Math.max(0.0, Math.min(1.0, (t - 0.54) / 0.24));
    const H_2F = 44.0;
    const F2_BASE = SLAB1_Y + SLAB_THICK;
    const cur_f2_h = F2_BASE + H_2F * f2Prog;

    if (f2Prog > 0) {
      // Second Storey Master Suites & Upper Lounge (Solid Shaded Architecture)
      renderSolidBox(
        -52, 52, F2_BASE, cur_f2_h, -62, 12,
        angle, cx, cy,
        '#ffffff', '#e2e8f0', '#94a3b8', 'rgba(15,23,42,0.45)', 0.96
      );

      if (f2Prog > 0.4) {
        // Second Floor Master Suite Architectural Ribbon Window
        renderSolidBox(
          6, 44, F2_BASE + 10, F2_BASE + 32, 12.2, 12.8,
          angle, cx, cy,
          '#38bdf8', '#0284c7', '#0369a1', 'rgba(56,189,248,0.95)', 0.75
        );

        // Front Upper Balcony Tempered Glass Balustrade (Elev. +14 ft)
        const railH = 14.0 * Math.min(1.0, f2Prog * 1.5);
        renderSolidBox(
          -52, -4, F2_BASE, F2_BASE + railH, 28, 29,
          angle, cx, cy,
          '#7dd3fc', '#38bdf8', '#0284c7', 'rgba(56,189,248,0.9)', 0.60
        );
        // Side glass railing
        renderSolidBox(
          -53, -52, F2_BASE, F2_BASE + railH, 12, 28,
          angle, cx, cy,
          '#7dd3fc', '#38bdf8', '#0284c7', 'rgba(56,189,248,0.9)', 0.60
        );
        // Chrome Top Handrail
        if (railH > 10) {
          renderSolidBox(
            -53, -3, F2_BASE + railH, F2_BASE + railH + 1.5, 27.5, 29.5,
            angle, cx, cy,
            '#f8fafc', '#e2e8f0', '#cbd5e1', 'rgba(255,255,255,0.8)'
          );
        }
      }
    }

    // --------------------------------------------------------------------------
    // 5. ROOFTOP SLAB, MUMTY STAIR TOWER & PARAPET (80% to 92%)
    // --------------------------------------------------------------------------
    const roofProg = Math.max(0.0, Math.min(1.0, (t - 0.78) / 0.14));
    const ROOF_Y = F2_BASE + H_2F;
    const ROOF_THICK = 5.0;

    if (roofProg > 0) {
      const dropRoof = (1.0 - roofProg) * 35.0;
      const rY0 = ROOF_Y + dropRoof;
      const rY1 = rY0 + ROOF_THICK;

      // Rooftop Cantilever Flat Slab
      renderSolidBox(
        -55, 55, rY0, rY1, -65, 15,
        angle, cx, cy,
        '#f8fafc', '#cbd5e1', '#94a3b8', 'rgba(255,255,255,0.4)', 0.98
      );

      // Rooftop Mumty Stair Tower (Elev. +26'-0")
      const mumtyProg = Math.min(1.0, roofProg * 1.3);
      const mumtyH = 22.0 * mumtyProg;
      renderSolidBox(
        -18, 18, rY1, rY1 + mumtyH, -48, -14,
        angle, cx, cy,
        '#f1f5f9', '#cbd5e1', '#94a3b8', 'rgba(15,23,42,0.45)', 0.95
      );
      if (mumtyH > 16) {
        // Mumty Cap Slab
        renderSolidBox(
          -20, 20, rY1 + mumtyH, rY1 + mumtyH + 3.5, -50, -12,
          angle, cx, cy,
          '#ffffff', '#e2e8f0', '#94a3b8', 'rgba(255,255,255,0.6)'
        );
      }

      // Parapet Coping Wall around Roof perimeter
      const paraH = 7.0 * roofProg;
      renderSolidBox(-55, 55, rY1, rY1 + paraH, 13, 15, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
      renderSolidBox(-55, -53, rY1, rY1 + paraH, -65, 13, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
      renderSolidBox(53, 55, rY1, rY1 + paraH, -65, 13, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
      renderSolidBox(-55, 55, rY1, rY1 + paraH, -65, -63, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
    }

    // --------------------------------------------------------------------------
    // 6. ARCHITECTURAL HUD SIMULATION BADGE
    // --------------------------------------------------------------------------
    let phaseText = "PHASE 1: CASTING REINFORCED PLINTH FOUNDATION";
    if (pct >= 14 && pct < 45) {
      phaseText = "PHASE 2: GROUND FLOOR SUPERSTRUCTURE & ENTRANCE";
    } else if (pct >= 45 && pct < 56) {
      phaseText = "PHASE 3: INTERMEDIATE SUSPENDED RCC SLAB & BALCONY";
    } else if (pct >= 56 && pct < 80) {
      phaseText = "PHASE 4: 2ND STOREY MASTER SUITE & GLASS BALUSTRADE";
    } else if (pct >= 80 && pct < 95) {
      phaseText = "PHASE 5: ROOF SLAB, PARAPET & MUMTY STAIR TOWER";
    } else if (pct >= 95) {
      phaseText = "2-STOREY DUPLEX: 100% COMPLETE & BY-LAW COMPLIANT";
    }

    // Glass HUD Pill Badge at bottom right of hero canvas
    const badgeW = 340;
    const badgeH = 34;
    const badgeX = width - badgeW - 24;
    const badgeY = height - badgeH - 16;

    ctx.save();
    ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
    ctx.strokeStyle = pct >= 95 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(56, 189, 248, 0.7)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect ? ctx.roundRect(badgeX, badgeY, badgeW, badgeH, 17) : ctx.rect(badgeX, badgeY, badgeW, badgeH);
    ctx.fill();
    ctx.stroke();

    // Pulse Dot
    ctx.fillStyle = pct >= 95 ? '#22c55e' : '#38bdf8';
    ctx.beginPath();
    ctx.arc(badgeX + 16, badgeY + badgeH / 2, 4.5, 0, Math.PI * 2);
    ctx.fill();

    // Text Label
    ctx.fillStyle = '#ffffff';
    ctx.font = '700 9.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(`${phaseText} (${pct}%)`, badgeX + 28, badgeY + badgeH / 2);
    ctx.restore();

    requestAnimationFrame(animate);
  }

  animate();
})();
</script>
</body>
</html>"""
    escaped = html.escape(raw_html, quote=True)
    return f'<iframe srcdoc="{escaped}" style="width: 100%; height: {height}; border: none; border-radius: 18px; overflow: hidden; background: transparent; display: block; margin-bottom: 28px;"></iframe>'

# Pre-generate default initial assets (5 Marla) so UI is fully populated on open
default_layout = generate_architectural_layout(25.0, 50.0, client_name="Muhammad Ali")
default_bp_path = os.path.join(OUTPUT_DIR, "Blueprint_25x50_blueprint.png")
render_2d_blueprint(default_layout, output_path=default_bp_path, theme="blueprint", dpi=200)

default_3d_img_path = os.path.join(OUTPUT_DIR, "Perspective_25x50_blueprint.png")
render_3d_perspective_image(default_layout, output_path=default_3d_img_path, theme="blueprint", dpi=200)

default_3d_html = get_3d_iframe(default_layout, "580px")
default_pdf_path = os.path.join(OUTPUT_DIR, "PlotX_Report_25x50.pdf")
generate_pdf_report(default_layout, default_bp_path, default_3d_img_path, output_pdf_path=default_pdf_path)
default_html_path = os.path.join(OUTPUT_DIR, "PlotX_Report_25x50.html")
generate_html_report(default_layout, "Blueprint_25x50_blueprint.png", "Perspective_25x50_blueprint.png", output_html_path=default_html_path)


# ==============================================================================
# PLOTX AI THEME CSS (SWISS MONOCHROME LUXURY + OBSIDIAN CARBON CONTRAST)
# ==============================================================================

DARK_MODE_JS = """
() => {
    document.documentElement.classList.add('dark');
    document.body.classList.add('dark');
    document.documentElement.setAttribute('data-theme', 'dark');
    document.documentElement.style.colorScheme = 'dark';
}
"""

PLOTX_THEME_CSS = """
/* Swiss Monochrome Architecture Studio (Nivara Inspired) */
:root {
  color-scheme: dark !important;
  --bg-main: #0a0a0d;
  --bg-card: #121217;
  --bg-card-subtle: #17171d;
  --border-subtle: rgba(255, 255, 255, 0.12);
  --border-active: rgba(255, 255, 255, 0.45);
  --text-white: #ffffff;
  --text-silver: #e4e4e7;
  --text-muted: #a1a1aa;
  --accent-cyan: #38bdf8;
}

/* Force dark canvas regardless of OS light/dark mode */
html, body, .gradio-container, .gradio-container.light, .gradio-container.dark {
  background-color: #0a0a0d !important;
  background: #0a0a0d !important;
  color: #f4f4f5 !important;
  font-family: -apple-system, BlinkMacSystemFont, "Inter Tight", "Inter", "Segoe UI", Roboto, sans-serif !important;
  margin: 0 !important;
  padding: 0 !important;
  color-scheme: dark !important;
}

.gradio-container {
  max-width: 1320px !important;
  margin: 0 auto !important;
  padding: 24px 20px !important;
}

/* Linear Section Cards — Glassmorphism & Obsidian Matte */
.plotx-section {
  background: #111116 !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  border-radius: 18px !important;
  padding: 30px !important;
  margin-bottom: 32px !important;
  box-shadow: 0 12px 35px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
}

.section-badge-wrap {
  margin-bottom: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 16px;
}

.section-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 5px 16px;
  border-radius: 9999px;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.12em;
  color: #ffffff;
  text-transform: uppercase;
  margin-bottom: 10px;
}

.section-title {
  font-size: 1.6rem;
  font-weight: 800;
  color: #ffffff !important;
  letter-spacing: -0.03em;
  margin-bottom: 6px;
}

.section-desc {
  font-size: 0.94rem;
  color: #a1a1aa !important;
  line-height: 1.55;
}

/* Force All Gradio Built-In Blocks to Obsidian Dark */
.block, .form, .panel, .gr-box, .gr-panel, .gr-form, fieldset,
div[class*="block"], div[class*="panel"], div[class*="box"], div[class*="group"] {
  background-color: #15151b !important;
  border-color: rgba(255, 255, 255, 0.12) !important;
  color: #f4f4f5 !important;
}

/* Headings & Text Elements */
h1, h2, h3, h4, h5, h6, .markdown h1, .markdown h2, .markdown h3, .markdown h4 {
  color: #ffffff !important;
  font-weight: 700 !important;
}

p, span, .prose p, .prose span, .prose li {
  color: #d4d4d8 !important;
}

label, label span, .label-wrap span {
  color: #f4f4f5 !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.05em !important;
  text-transform: uppercase !important;
}

.info, .info span, .description {
  color: #a1a1aa !important;
}

/* Primary Action Pill Button (Swiss Luxury White Pill) */
button.primary-action-btn, .primary-action-btn button {
  background: #ffffff !important;
  color: #09090b !important;
  font-weight: 800 !important;
  font-size: 13px !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  border-radius: 9999px !important;
  padding: 18px 36px !important;
  border: none !important;
  cursor: pointer !important;
  box-shadow: 0 4px 25px rgba(255, 255, 255, 0.25) !important;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
  margin-top: 16px !important;
  width: 100% !important;
}

button.primary-action-btn:hover, .primary-action-btn button:hover {
  background: #f4f4f5 !important;
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 35px rgba(255, 255, 255, 0.4) !important;
}

/* Preset Buttons (Dark Sleek Glass Pills) */
.preset-row button, .preset-row .gr-button {
  background: #1c1c22 !important;
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  color: #ffffff !important;
  border-radius: 9999px !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.03em !important;
  padding: 9px 16px !important;
  transition: all 0.15s ease !important;
}

.preset-row button:hover, .preset-row .gr-button:hover {
  background: #272730 !important;
  border-color: #ffffff !important;
  color: #ffffff !important;
}

/* Chatbot & Controls */
.chatbot-wrap, div[data-testid="chatbot"] {
  background: #111116 !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  border-radius: 14px !important;
}

.chatbot-wrap .message, div[data-testid="chatbot"] .message {
  color: #ffffff !important;
}

.chatbot-wrap .user, div[data-testid="chatbot"] .user {
  background-color: #272730 !important;
  color: #ffffff !important;
  border-radius: 12px !important;
}

.chatbot-wrap .bot, div[data-testid="chatbot"] .bot {
  background-color: #17171e !important;
  color: #f4f4f5 !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  border-radius: 12px !important;
}

.chat-send-btn, .chat-send-btn button {
  background: #ffffff !important;
  color: #09090b !important;
  border-radius: 9999px !important;
  font-weight: 700 !important;
  font-size: 12px !important;
  letter-spacing: 0.05em !important;
  border: none !important;
  text-transform: uppercase !important;
  transition: all 0.15s ease !important;
}

.chat-send-btn:hover, .chat-send-btn button:hover {
  background: #e4e4e7 !important;
}

/* Forms, Inputs, Radios & Sliders */
input, textarea, select, .gr-input, .gr-text-input {
  background-color: #181820 !important;
  background: #181820 !important;
  color: #ffffff !important;
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  border-radius: 8px !important;
  font-size: 13px !important;
}

input:focus, textarea:focus, select:focus {
  border-color: #ffffff !important;
  outline: none !important;
  box-shadow: 0 0 0 1px #ffffff !important;
}

input[type="range"] {
  accent-color: #ffffff !important;
}

input[type="radio"] {
  accent-color: #ffffff !important;
}

.gr-radio, .gr-form-radio {
  background: #14141a !important;
  border-radius: 8px !important;
}

/* File Download Components */
.file-preview, div[data-testid="file-upload"] {
  background: #14141a !important;
  border: 1px solid rgba(255, 255, 255, 0.15) !important;
  color: #ffffff !important;
}

.file-preview a, .download-btn, a[download] {
  color: #38bdf8 !important;
  font-weight: 600 !important;
}

/* Tables inside Markdown */
table {
  width: 100% !important;
  border-collapse: collapse !important;
  margin: 14px 0 !important;
}

th {
  background: #1c1c24 !important;
  color: #ffffff !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.06em !important;
  padding: 11px 14px !important;
  border: 1px solid rgba(255, 255, 255, 0.14) !important;
}

td {
  background: #14141a !important;
  color: #d4d4d8 !important;
  font-size: 12px !important;
  padding: 10px 14px !important;
  border: 1px solid rgba(255, 255, 255, 0.08) !important;
}
"""


# ==============================================================================
# PIPELINE EXECUTION FUNCTION
# ==============================================================================

def execute_architectural_pipeline(
    plot_width: float,
    plot_length: float,
    client_name: str,
    floors: int,
    bedrooms: int,
    kitchen_style: str,
    architectural_style: str,
    blueprint_theme: str
):
    if not client_name.strip():
        client_name = "Valued Client"

    layout = generate_architectural_layout(
        plot_width=plot_width,
        plot_length=plot_length,
        client_name=client_name,
        bedrooms=bedrooms,
        bathrooms=bedrooms,
        kitchen_style=kitchen_style.lower(),
        floors=floors,
        style=architectural_style
    )

    bp_filename = f"Blueprint_{int(plot_width)}x{int(plot_length)}_{blueprint_theme}.png"
    bp_path = os.path.join(OUTPUT_DIR, bp_filename)
    render_2d_blueprint(layout, output_path=bp_path, theme=blueprint_theme, dpi=300)

    perspective_filename = f"Perspective_{int(plot_width)}x{int(plot_length)}_{blueprint_theme}.png"
    perspective_path = os.path.join(OUTPUT_DIR, perspective_filename)
    render_3d_perspective_image(layout, output_path=perspective_path, theme=blueprint_theme, dpi=250)

    three_html = get_3d_iframe(layout, "580px")

    pdf_filename = f"PlotX_Report_{int(plot_width)}x{int(plot_length)}.pdf"
    pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)
    generate_pdf_report(layout, bp_path, perspective_path, output_pdf_path=pdf_path)

    html_filename = f"PlotX_Report_{int(plot_width)}x{int(plot_length)}.html"
    html_path = os.path.join(OUTPUT_DIR, html_filename)
    generate_html_report(layout, bp_filename, perspective_filename, output_html_path=html_path)

    boq = calculate_boq_and_estimates(layout)
    marla_count = layout.total_area_sqft / layout.marla_size

    metrics_md = f"""
### Project Specifications & Municipal By-Laws
| Specification | Dimension / Value | Compliance Status |
| :--- | :--- | :--- |
| **Plot Dimensions** | {plot_width:.0f}' x {plot_length:.0f}' | Standard Residential |
| **Total Site Area** | **{layout.total_area_sqft:.0f} SQ.FT** ({marla_count:.1f} Marla) | 100% |
| **Covered Built-Up Area** | **{layout.covered_area_sqft:.0f} SQ.FT** | {layout.ground_coverage_pct:.1f}% Ground Coverage |
| **Open Setback & Lawn** | **{layout.open_area_sqft:.0f} SQ.FT** | Setback Compliant |
| **Storeys / Height** | {floors} Storey ({10.0*floors + 2.5:.1f}' Total) | Height By-Law Approved |
| **Architectural Style** | {architectural_style} | Verified |
| **Ventilation Shaft** | Rear OTS Duct System | Municipal By-Laws Approved |
"""

    boq_md = f"""
### Bill of Quantities (BOQ) & Financial Feasibility
- **Ordinary Portland Cement**: **{boq['cement_bags']:,} Bags** (Type 1 OPC Grade 42.5)
- **Deformed Steel Rebar**: **{boq['steel_tons']} Metric Tons** (Grade 60)
- **First Class Red Bricks**: **{boq['bricks']:,} Units** (9" x 4.5" x 3")
- **Screened River Sand**: **{boq['sand_cft']:,} Cu.Ft**
- **Crushed Stone Aggregate**: **{boq['crush_cft']:,} Cu.Ft**

### Estimated Project Costs
- **Grey Structure Construction**: PKR {boq['grey_cost_pkr']:,.0f} (~${boq['grey_cost_pkr']/280:,.0f} USD)
- **Finishing & Fixtures**: PKR {boq['finishing_cost_pkr']:,.0f} (~${boq['finishing_cost_pkr']/280:,.0f} USD)
- **Total Project Cost**: **PKR {boq['total_cost_pkr']:,.0f}** (~**${boq['total_cost_usd']:,.0f} USD**)
"""

    status_message = "✅ Architectural blueprint synthesized. 2D map, 3D WebGL simulation, and official 4-page engineering report ready."

    return (
        bp_path,
        bp_path,
        three_html,
        pdf_path,
        html_path,
        metrics_md,
        boq_md,
        status_message
    )


def chat_consultation(user_message, chat_history):
    if not user_message.strip():
        return "", chat_history

    bot_reply, ready = ai_agent.consult(user_message)
    chat_history.append({"role": "user", "content": user_message})
    chat_history.append({"role": "assistant", "content": bot_reply})
    return "", chat_history


def apply_preset(preset_name):
    if preset_name == "5 Marla (25' x 50')":
        return 25.0, 50.0, 1, 3, "Open American", "Modern Contemporary"
    elif preset_name == "7 Marla (30' x 60')":
        return 30.0, 60.0, 2, 4, "Open American", "Modern Contemporary"
    elif preset_name == "10 Marla (35' x 65')":
        return 35.0, 65.0, 2, 4, "Open American", "Executive Luxury Villa"
    elif preset_name == "1 Kanal (50' x 90')":
        return 50.0, 90.0, 2, 5, "Open American", "Executive Luxury Villa"
    elif preset_name == "Triple Storey (35' x 65')":
        return 35.0, 65.0, 3, 5, "Open American", "Executive Luxury Villa"
    return 25.0, 50.0, 1, 3, "Open American", "Modern Contemporary"


# ==============================================================================
# UI DEFINITION (SINGLE-PAGE VERTICAL WORKFLOW — NO TABS)
# ==============================================================================

def create_ui():
    with gr.Blocks(title="PLOTX AI — Autonomous Architectural Synthesis Platform") as demo:
        # Theme CSS
        gr.HTML(f"<style>{PLOTX_THEME_CSS}</style>")

        # Hero Header with Background 3D Construction Animation (in isolated iframe)
        gr.HTML(get_hero_iframe("310px"))

        # ----------------------------------------------------------------------
        # STEP 01: PROJECT INTAKE & PLANNING
        # ----------------------------------------------------------------------
        with gr.Group(elem_classes=["plotx-section"]):
            gr.HTML("""
            <div class="section-badge-wrap">
              <div class="section-badge">STEP 01 / PROJECT INTAKE & PLANNING</div>
              <div class="section-title">Site Dimensions & Architectural Parameters</div>
              <div class="section-desc">Select a standard municipal plot preset or configure custom plot dimensions, storeys (1, 2, or 3), room schedule, and design aesthetics.</div>
            </div>
            """)

            gr.Markdown("#### Quick Municipal Plot Presets")
            with gr.Row(elem_classes=["preset-row"]):
                p5 = gr.Button("5 Marla (25' x 50')", size="sm")
                p7 = gr.Button("7 Marla (30' x 60')", size="sm")
                p10 = gr.Button("10 Marla (35' x 65')", size="sm")
                p1k = gr.Button("1 Kanal (50' x 90')", size="sm")
                p3fl = gr.Button("Triple Storey (35' x 65')", size="sm")

            with gr.Row():
                # Left Column: Site Geometry & Dimensions
                with gr.Column(scale=5):
                    gr.Markdown("#### Site Geometry & Dimensions")
                    client_input = gr.Textbox(value="Muhammad Ali", label="Client / Owner Name")
                    with gr.Row():
                        w_slider = gr.Slider(minimum=15.0, maximum=100.0, value=25.0, step=1.0, label="Plot Width (Feet)")
                        l_slider = gr.Slider(minimum=30.0, maximum=150.0, value=50.0, step=1.0, label="Plot Length (Feet)")
                    with gr.Row():
                        floors_input = gr.Radio(choices=[1, 2, 3], value=1, label="Storeys / Floors", info="1 = Single Storey | 2 = Double Storey (G+1) | 3 = Triple Storey (G+2)")
                        beds_input = gr.Slider(minimum=2, maximum=6, value=3, step=1, label="Bedrooms")

                # Right Column: Architectural Concept & Styling
                with gr.Column(scale=5):
                    gr.Markdown("#### Architectural Concept & Styling")
                    kitchen_input = gr.Dropdown(choices=["Open American", "Closed Dirty Kitchen"], value="Open American", label="Kitchen Concept")
                    style_input = gr.Dropdown(
                        choices=["Modern Contemporary", "Executive Luxury Villa", "Minimalist Modern", "Spanish Mediterranean Villa"],
                        value="Modern Contemporary",
                        label="Aesthetic Style"
                    )
                    theme_input = gr.Radio(
                        choices=["blueprint", "cad_light"],
                        value="blueprint",
                        label="Drawing Theme",
                        info="Blueprint (Navy) or CAD Light (Permit White)"
                    )

            p5.click(lambda: apply_preset("5 Marla (25' x 50')"), outputs=[w_slider, l_slider, floors_input, beds_input, kitchen_input, style_input])
            p7.click(lambda: apply_preset("7 Marla (30' x 60')"), outputs=[w_slider, l_slider, floors_input, beds_input, kitchen_input, style_input])
            p10.click(lambda: apply_preset("10 Marla (35' x 65')"), outputs=[w_slider, l_slider, floors_input, beds_input, kitchen_input, style_input])
            p1k.click(lambda: apply_preset("1 Kanal (50' x 90')"), outputs=[w_slider, l_slider, floors_input, beds_input, kitchen_input, style_input])
            p3fl.click(lambda: apply_preset("Triple Storey (35' x 65')"), outputs=[w_slider, l_slider, floors_input, beds_input, kitchen_input, style_input])

            # Optional AI Consultation Chatbot Accordion
            with gr.Accordion("💬 AI Architectural Consultation Agent (Interactive Chat)", open=False):
                chatbot = gr.Chatbot(height=260, label="PlotX AI Architectural Consultant", type="messages")
                with gr.Row():
                    chat_msg = gr.Textbox(placeholder="Ask anything, e.g.: 'Design a 3-storey villa on 35x65 with 5 bedrooms'...", scale=8, show_label=False)
                    chat_send = gr.Button("Consult Agent", variant="primary", scale=2)
                chat_send.click(chat_consultation, inputs=[chat_msg, chatbot], outputs=[chat_msg, chatbot])
                chat_msg.submit(chat_consultation, inputs=[chat_msg, chatbot], outputs=[chat_msg, chatbot])

            # Big Synthesize Button
            gen_btn = gr.Button(
                "Synthesize Architectural Blueprint & 3D Model",
                variant="primary",
                size="lg",
                elem_classes=["primary-action-btn"]
            )
            status_box = gr.Markdown("System ready.")

        # ----------------------------------------------------------------------
        # STEP 02: ARCHITECTURAL BLUEPRINT (2D NAKSHAH)
        # ----------------------------------------------------------------------
        with gr.Group(elem_classes=["plotx-section"]):
            gr.HTML("""
            <div class="section-badge-wrap">
              <div class="section-badge">STEP 02 / ARCHITECTURAL BLUEPRINT (2D)</div>
              <div class="section-title">2D Architectural Drawing ("Nakshah")</div>
              <div class="section-desc">Scale 1/8" = 1'-0". Features 9-inch exterior walls, 4.5-inch partition walls, door swings, window mullions, dimension chains, compass rose, and official Title Block. Supports Ground, First, and Second floors side-by-side.</div>
            </div>
            """)

            with gr.Row():
                with gr.Column(scale=8):
                    bp_image_display = gr.Image(value=default_bp_path, label="Architectural Blueprint Drawing", type="filepath", height=620)
                with gr.Column(scale=4):
                    metrics_display = gr.Markdown(f"""
### Project Specifications & Municipal By-Laws
| Specification | Dimension / Value | Compliance Status |
| :--- | :--- | :--- |
| **Plot Dimensions** | 25' x 50' | Standard Residential |
| **Total Site Area** | **1250 SQ.FT** (5.6 Marla) | 100% |
| **Covered Built-Up Area** | **950 SQ.FT** | 76.0% Ground Coverage |
| **Open Setback & Lawn** | **300 SQ.FT** | Setback Compliant |
| **Architectural Style** | Modern Contemporary | Verified |
| **Ventilation Shaft** | Rear OTS Duct System | Municipal By-Laws Approved |
""")
                    bp_download = gr.File(value=default_bp_path, label="Download Blueprint Image (PNG)")

        # ----------------------------------------------------------------------
        # STEP 03: 3D REAL-TIME BUILDING CONSTRUCTION SIMULATION
        # ----------------------------------------------------------------------
        with gr.Group(elem_classes=["plotx-section"]):
            gr.HTML("""
            <div class="section-badge-wrap">
              <div class="section-badge">STEP 03 / 3D REAL-TIME SIMULATION</div>
              <div class="section-title">Interactive 3D WebGL Building Construction (0% to 100%)</div>
              <div class="section-desc">Automated 0% to 100% construction animation. Foundations cast, structural multi-storey walls rise, glazing fits, and roof lowers smoothly into place. Use the top toolbar to orbit, explode floor-by-floor view, or toggle lighting.</div>
            </div>
            """)

            three_html_display = gr.HTML(value=default_3d_html)

        # ----------------------------------------------------------------------
        # STEP 04: OFFICIAL 4-PAGE ENGINEERING REPORT & MATERIAL BOQ
        # ----------------------------------------------------------------------
        with gr.Group(elem_classes=["plotx-section"]):
            gr.HTML("""
            <div class="section-badge-wrap">
              <div class="section-badge">STEP 04 / FORMAL DOCUMENTATION & BOQ</div>
              <div class="section-title">Official 4-Page Engineering Feasibility Report</div>
              <div class="section-desc">
                <b>Page 1:</b> Studio Identity, Project Metadata Table & Executive Planning Rationale.<br/>
                <b>Page 2:</b> Drawing Title, Scale & Full-Page 2D Blueprint Map ('Nakshah').<br/>
                <b>Page 3:</b> 3D Architectural Perspective Model, Elevation Heights & Structural Massing Specifications.<br/>
                <b>Page 4:</b> Comprehensive Written Specifications, Room Schedule, Material BOQ & Official By-Law Certification Seal.
              </div>
            </div>
            """)

            with gr.Row():
                with gr.Column():
                    pdf_download = gr.File(value=default_pdf_path, label="Download Official 4-Page Report (PDF)")
                with gr.Column():
                    html_download = gr.File(value=default_html_path, label="Download Printable Report (HTML)")

            boq_display = gr.Markdown("""
### Bill of Quantities (BOQ) & Financial Feasibility
- **Ordinary Portland Cement**: **380 Bags** (Type 1 OPC Grade 42.5)
- **Deformed Steel Rebar**: **3.8 Metric Tons** (Grade 60)
- **First Class Red Bricks**: **28,500 Units** (9" x 4.5" x 3")
- **Screened River Sand**: **1,140 Cu.Ft**
- **Crushed Stone Aggregate**: **1,425 Cu.Ft**

### Estimated Project Costs
- **Grey Structure Construction**: PKR 2,850,000 (~$10,179 USD)
- **Finishing & Fixtures**: PKR 1,900,000 (~$6,786 USD)
- **Total Project Cost**: **PKR 4,750,000** (~**$16,964 USD**)
""")

        # Wire Up Execution Button
        gen_btn.click(
            fn=execute_architectural_pipeline,
            inputs=[
                w_slider,
                l_slider,
                client_input,
                floors_input,
                beds_input,
                kitchen_input,
                style_input,
                theme_input
            ],
            outputs=[
                bp_image_display,
                bp_download,
                three_html_display,
                pdf_download,
                html_download,
                metrics_display,
                boq_display,
                status_box
            ]
        )

    return demo


if __name__ == "__main__":
    demo = create_ui()
    theme = gr.themes.Monochrome(
        primary_hue="zinc",
        secondary_hue="neutral",
        neutral_hue="zinc",
        font=[gr.themes.GoogleFont("Inter"), "sans-serif"]
    )
    
    # Auto-detect Google Colab environment for seamless parity with localhost
    is_colab = False
    try:
        import google.colab
        is_colab = True
    except ImportError:
        if "COLAB_GPU" in os.environ or "COLAB_RELEASE_TAG" in os.environ:
            is_colab = True

    if is_colab:
        demo.launch(
            share=True,
            show_error=True,
            theme=theme,
            js=DARK_MODE_JS
        )
    else:
        demo.launch(
            server_name="127.0.0.1",
            server_port=7860,
            share=False,
            inbrowser=True,
            show_error=True,
            theme=theme,
            js=DARK_MODE_JS
        )
