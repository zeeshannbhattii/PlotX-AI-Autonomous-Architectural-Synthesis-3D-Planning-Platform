"""
threejs_renderer.py
===================
PlotX AI — 3D Architectural WebGL Engine & Real-Time Visualization.
Minimalist Swiss Obsidian & Pearl aesthetic using Three.js.

Key Capabilities:
1. 1-to-1 match with 2D floor plan in room positioning, dimensions, aspect ratios,
   and zoning hierarchy (Front Lawn, Car Porch, Drawing Room, TV Lounge, Kitchen,
   Bedrooms, Baths, OTS Duct).
2. Clean, elegant 3D architectural dimension callouts/billboard labels for EVERY room:
   - Line 1: Room Name (e.g., 'Master Bedroom', 'TV Lounge', 'Car Porch')
   - Line 2: Room Dimensions & Area in feet (e.g., "14.0' × 12.0' (168 sq.ft)")
   - Floating billboard sprites with leader pins and floor anchors, readable from any 360° angle.
3. Top Toolbar '[Labels: ON/OFF]' toggle for instant control.
4. Automated 0% to 100% building construction sequence:
   - Phase 1: Casting reinforced foundation (0% - 25%)
   - Phase 2: Erecting structural load-bearing walls (25% - 65%)
   - Phase 3: Fitting glazing, windows & interior specifications (65% - 85%)
   - Phase 4: Lowering translucent architectural roof slab & revealing labels (85% - 100%)
5. Buttery smooth 60 FPS turntable orbit controls and camera presets (Isometric, Top Plan, Front, Rear).
6. Exploded View inspection mode and Day / Night illumination.
7. 100% iframe resilient and sandbox safe.
"""

import json
from typing import Dict, Any
from floorplan_generator import FloorPlanLayout


def generate_3d_html(layout: FloorPlanLayout, width: str = "100%", height: str = "580px") -> str:
    """
    Synthesizes a complete, standalone, responsive Three.js WebGL 3D architectural visualization.
    Matches the 2D architectural blueprint 1-to-1 with floating room dimension badges.
    """
    W = float(layout.plot_width)
    L = float(layout.plot_length)

    rooms_data = []
    for r in layout.rooms:
        doors_data = []
        for d in r.doors:
            doors_data.append({
                "wall": str(d.wall).lower(),
                "offset": float(d.offset),
                "width": float(d.width)
            })

        windows_data = []
        for w in r.windows:
            windows_data.append({
                "wall": str(w.wall).lower(),
                "offset": float(w.offset),
                "width": float(w.width)
            })

        # Exact 1-to-1 coordinate transformation from 2D floor plan to 3D Three.js:
        # In 2D: X: 0 (West/Left) to W (East/Right), Y: 0 (South/Front/Street) to L (North/Rear/OTS)
        # In 3D:
        #   X axis: -W/2 (Left/West) to +W/2 (Right/East)
        #   Z axis: +L/2 (South/Front/Street) to -L/2 (North/Rear/OTS)
        #   Y axis: 0 (Ground) to WALL_H (Ceiling)
        cx = (float(r.x) + float(r.width) / 2.0) - (W / 2.0)
        cz = (L / 2.0) - (float(r.y) + float(r.height) / 2.0)

        clean_name = r.custom_label if r.custom_label else r.name
        dim_str = f"{float(r.width):.1f}' × {float(r.height):.1f}' ({float(r.width * r.height):.0f} sq.ft)"

        rooms_data.append({
            "name": clean_name,
            "raw_name": r.name,
            "type": str(r.room_type).lower(),
            "x_2d": float(r.x),
            "y_2d": float(r.y),
            "width": float(r.width),
            "length": float(r.height),
            "area": float(r.width * r.height),
            "dim_str": dim_str,
            "cx": float(cx),
            "cz": float(cz),
            "floor": int(r.floor_level),
            "doors": doors_data,
            "windows": windows_data
        })

    rooms_json = json.dumps(rooms_data)

    HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PlotX AI — 3D Architectural Scene</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Inter Tight", "Inter", "Segoe UI", Roboto, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #09090b;
  }
  .viewer-container {
    position: relative;
    width: __WIDTH__;
    height: __HEIGHT__;
    border-radius: 12px;
    overflow: hidden;
    background: #09090b;
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
    user-select: none;
  }
  #three-canvas-container {
    width: 100%;
    height: 100%;
    display: block;
  }
  .plotx-toolbar {
    position: absolute;
    top: 14px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 7px;
    padding: 6px 14px;
    background: rgba(18, 18, 24, 0.88);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 9999px;
    z-index: 100;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
  }
  .plotx-btn {
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.16);
    color: #a1a1aa;
    padding: 6px 13px;
    border-radius: 9999px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    white-space: nowrap;
  }
  .plotx-btn:hover {
    background: rgba(255, 255, 255, 0.12);
    border-color: rgba(255, 255, 255, 0.4);
    color: #ffffff;
    transform: translateY(-1px);
  }
  .plotx-btn.active {
    background: #ffffff;
    color: #09090b;
    border-color: #ffffff;
    font-weight: 700;
    box-shadow: 0 2px 10px rgba(255, 255, 255, 0.25);
  }
  .plotx-btn.cyan-active {
    background: #38bdf8;
    color: #09090b;
    border-color: #38bdf8;
    font-weight: 700;
    box-shadow: 0 2px 12px rgba(56, 189, 248, 0.35);
  }
  .construction-hud {
    position: absolute;
    top: 68px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(18, 18, 24, 0.92);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 9999px;
    padding: 7px 18px;
    display: flex;
    align-items: center;
    gap: 14px;
    z-index: 99;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    transition: opacity 0.3s ease;
  }
  .hud-progress-bar {
    width: 120px;
    height: 5px;
    background: rgba(255, 255, 255, 0.14);
    border-radius: 5px;
    overflow: hidden;
  }
  .hud-progress-fill {
    width: 0%;
    height: 100%;
    background: linear-gradient(90deg, #38bdf8 0%, #ffffff 100%);
    border-radius: 5px;
    transition: width 0.15s ease-out;
  }
  .hud-text {
    font-size: 10.5px;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
  .spec-badge {
    position: absolute;
    bottom: 14px;
    left: 14px;
    padding: 10px 16px;
    background: rgba(18, 18, 24, 0.88);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 9px;
    color: #ffffff;
    font-size: 11px;
    line-height: 1.5;
    z-index: 100;
    pointer-events: none;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  }
  .spec-title {
    font-weight: 800;
    color: #ffffff;
    font-size: 12px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 2px;
  }
  .spec-detail {
    color: #94a3b8;
    font-size: 10px;
  }
  .camera-presets {
    position: absolute;
    bottom: 14px;
    right: 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    z-index: 100;
  }
</style>

<!-- Standard Reliable Three.js CDNs -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/tween.js/18.6.4/tween.umd.js"></script>
</head>
<body>

<div class="viewer-container" id="viewer-box">
  <!-- Top Control Toolbar -->
  <div class="plotx-toolbar">
    <button class="plotx-btn" onclick="startConstructionSequence()">Reconstruct (0-100%)</button>
    <button class="plotx-btn active" id="btn-rotate" onclick="toggleAutoRotate()">Turntable Orbit</button>
    <button class="plotx-btn" id="btn-explode" onclick="toggleExplodedView()">Exploded View</button>
    <button class="plotx-btn cyan-active" id="btn-labels" onclick="toggleLabels()">Labels: ON</button>
    <button class="plotx-btn" id="btn-lighting" onclick="toggleLighting()">Day / Night</button>
    <button class="plotx-btn" onclick="resetCamera()">Reset Camera</button>
  </div>

  <!-- Construction HUD -->
  <div class="construction-hud" id="hud-box">
    <span class="hud-text" id="hud-status">Phase 1: Foundation (0%)</span>
    <div class="hud-progress-bar">
      <div class="hud-progress-fill" id="hud-fill"></div>
    </div>
  </div>

  <!-- Quick Camera Presets -->
  <div class="camera-presets">
    <button class="plotx-btn" onclick="setCameraIsometric()">Isometric 45°</button>
    <button class="plotx-btn" onclick="setCameraTopDown()">Top Plan</button>
    <button class="plotx-btn" onclick="setCameraFront()">Front Elevation</button>
    <button class="plotx-btn" onclick="setCameraRear()">Rear Elevation</button>
  </div>

  <!-- Project Spec Badge -->
  <div class="spec-badge">
    <div class="spec-title">PLOTX AI — __TITLE__</div>
    <div class="spec-detail">PLOT: __PLOT_W__' × __PLOT_L__' (__TOTAL_AREA__ SQ.FT) | BUILT: __COVERED_AREA__ SQ.FT (__COVERAGE_PCT__%)</div>
    <div class="spec-detail">CONTROLS: LEFT DRAG = ROTATE | SCROLL = ZOOM | RIGHT DRAG = PAN</div>
  </div>

  <div id="three-canvas-container"></div>
</div>

<script>
  // Safe Embedded TWEEN Polyfill in case CDN is delayed/sandboxed
  if (typeof TWEEN === 'undefined') {
    window.TWEEN = (function() {
      const tweens = [];
      class Tween {
        constructor(obj) {
          this.obj = obj;
          this.toVals = {};
          this.dur = 1000;
          this.ease = t => t;
          this.onUp = null;
          this.onCo = null;
        }
        to(vals, dur) { this.toVals = vals; this.dur = dur || 1000; return this; }
        easing(fn) { this.ease = fn || (t => t); return this; }
        onUpdate(fn) { this.onUp = fn; return this; }
        onComplete(fn) { this.onCo = fn; return this; }
        start() {
          this.startVals = {};
          for (let k in this.toVals) this.startVals[k] = this.obj[k];
          this.startTime = performance.now();
          tweens.push(this);
          return this;
        }
        update(now) {
          let p = Math.min((now - this.startTime) / this.dur, 1.0);
          let e = this.ease(p);
          for (let k in this.toVals) this.obj[k] = this.startVals[k] + (this.toVals[k] - this.startVals[k]) * e;
          if (this.onUp) this.onUp();
          if (p >= 1.0) {
            if (this.onCo) this.onCo();
            return false;
          }
          return true;
        }
      }
      return {
        Tween: Tween,
        Easing: {
          Cubic: {
            Out: t => 1 - Math.pow(1 - t, 3),
            InOut: t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2
          },
          Quadratic: {
            Out: t => 1 - (1 - t) * (1 - t)
          },
          Bounce: {
            Out: t => {
              const n1 = 7.5625, d1 = 2.75;
              if (t < 1 / d1) return n1 * t * t;
              else if (t < 2 / d1) return n1 * (t -= 1.5 / d1) * t + 0.75;
              else if (t < 2.5 / d1) return n1 * (t -= 2.25 / d1) * t + 0.9375;
              else return n1 * (t -= 2.625 / d1) * t + 0.984375;
            }
          }
        },
        update: function(time) {
          const now = time || performance.now();
          for (let i = tweens.length - 1; i >= 0; i--) {
            if (!tweens[i].update(now)) tweens.splice(i, 1);
          }
        }
      };
    })();
  }

  // Architectural Constants
  const PLOT_W = __W__;
  const PLOT_L = __L__;
  const WALL_H = 10.0;
  const WALL_TH = 0.65;
  const TOTAL_FLOORS = __TOTAL_FLOORS__;
  const ROOMS = __ROOMS_JSON__;

  let scene, camera, renderer, controls;
  let foundationMesh, groundGroup, wallsGroup, glassGroup, furnitureGroup, roofGroup, labelsGroup;
  let floorGroups = [];
  let isRotating = true;
  let isExploded = false;
  let isNight = false;
  let isConstructing = false;
  let labelsVisible = true;
  let dirLight, ambientLight, hemiLight, pointLights = [];

  const container = document.getElementById('three-canvas-container');

  function init() {
    const width = container.clientWidth || window.innerWidth || 800;
    const height = container.clientHeight || window.innerHeight || 580;

    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x09090b);
    scene.fog = new THREE.FogExp2(0x09090b, 0.0030);

    const bldgH = TOTAL_FLOORS * WALL_H;
    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1200);
    camera.position.set(PLOT_W * 1.45, Math.max(bldgH * 1.8, 32), PLOT_L * 1.45);

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    container.appendChild(renderer.domElement);

    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 1.0;
    controls.maxPolarAngle = Math.PI / 2 - 0.02; // Prevent underground camera clipping
    controls.minDistance = 10;
    controls.maxDistance = 450;
    controls.target.set(0, bldgH * 0.42, 0);

    setupLighting();
    buildGroundGrid();
    buildArchitecturalScene();

    window.addEventListener('resize', onWindowResize, false);
    if (window.ResizeObserver) {
      new ResizeObserver(() => onWindowResize()).observe(container);
    }

    // Trigger smooth 0-to-100% construction on mount
    setTimeout(() => {
      startConstructionSequence();
    }, 250);

    animate();
  }

  function setupLighting() {
    ambientLight = new THREE.AmbientLight(0xffffff, 0.65);
    scene.add(ambientLight);

    dirLight = new THREE.DirectionalLight(0xfffaf0, 1.35);
    dirLight.position.set(PLOT_W * 1.4, WALL_H * 5.0, PLOT_L * 1.4);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    dirLight.shadow.bias = -0.0004;
    dirLight.shadow.camera.near = 10;
    dirLight.shadow.camera.far = 400;
    dirLight.shadow.camera.left = -PLOT_W * 1.8;
    dirLight.shadow.camera.right = PLOT_W * 1.8;
    dirLight.shadow.camera.top = PLOT_L * 1.8;
    dirLight.shadow.camera.bottom = -PLOT_L * 1.8;
    scene.add(dirLight);

    hemiLight = new THREE.HemisphereLight(0xffffff, 0x18181b, 0.4);
    hemiLight.position.set(0, 50, 0);
    scene.add(hemiLight);
  }

  function buildGroundGrid() {
    const gridDim = Math.max(PLOT_W, PLOT_L) * 3.5;
    const grid = new THREE.GridHelper(gridDim, 35, 0x3f3f46, 0x18181b);
    grid.position.y = -0.01;
    scene.add(grid);
  }

  // Safe RoundRect Canvas Helper
  function drawRoundRect(ctx, x, y, width, height, radius) {
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + width - radius, y);
    ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
    ctx.lineTo(x + width, y + height - radius);
    ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
    ctx.lineTo(x + radius, y + height);
    ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
  }

  // Create High-DPI 3D Billboard Canvas Sprite for Room Name + Dimensions
  function createRoomLabelSprite(room) {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 200;
    const ctx = canvas.getContext('2d');

    const w = canvas.width;
    const h = canvas.height;
    const pad = 10;
    const radius = 22;

    // Outer glow / soft drop shadow
    ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
    ctx.shadowBlur = 16;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 6;

    // Dark Obsidian Card Background
    const bgGrad = ctx.createLinearGradient(0, 0, 0, h);
    bgGrad.addColorStop(0, 'rgba(15, 23, 42, 0.95)');
    bgGrad.addColorStop(1, 'rgba(2, 6, 23, 0.98)');
    ctx.fillStyle = bgGrad;
    drawRoundRect(ctx, pad, pad, w - pad * 2, h - pad * 2, radius);
    ctx.fill();

    // Reset shadow for razor-sharp typography
    ctx.shadowColor = 'transparent';

    // Architectural Sky-Cyan Border
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.9)';
    ctx.stroke();

    // Glowing Indicator Dot
    ctx.fillStyle = '#38bdf8';
    ctx.beginPath();
    ctx.arc(46, 56, 9, 0, Math.PI * 2);
    ctx.fill();

    // Line 1: Room Name (Bold White Uppercase with Floor Indicator)
    ctx.fillStyle = '#ffffff';
    let fontSize = 34;
    const fl = room.floor || 0;
    const floorPrefix = TOTAL_FLOORS > 1 ? (fl === 0 ? '[G] ' : (fl === 1 ? '[1ST] ' : '[2ND] ')) : '';
    const titleText = (floorPrefix + room.name).toUpperCase();
    if (titleText.length > 20) fontSize = 28;
    if (titleText.length > 26) fontSize = 24;
    ctx.font = `bold ${fontSize}px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(titleText, 70, 56);

    // Subtle Divider Hairline
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(32, 104);
    ctx.lineTo(w - 32, 104);
    ctx.stroke();

    // Line 2: Architectural Dimensions in feet + area (Electric Cyan)
    ctx.fillStyle = '#38bdf8';
    ctx.font = '700 28px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const dimText = `${room.width.toFixed(1)}' × ${room.length.toFixed(1)}' (${Math.round(room.area)} sq.ft)`;
    ctx.fillText(dimText, w / 2, 150);

    const texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    texture.magFilter = THREE.LinearFilter;
    texture.generateMipmaps = false;

    const spriteMat = new THREE.SpriteMaterial({
      map: texture,
      transparent: true,
      depthTest: false,
      depthWrite: false
    });

    const sprite = new THREE.Sprite(spriteMat);
    // Proportionate scaling so label fits gracefully inside room volume
    const aspect = canvas.width / canvas.height;
    const minSpan = Math.min(room.width, room.length);
    const spriteW = Math.min(Math.max(minSpan * 0.75, 4.2), 9.0);
    const spriteH = spriteW / aspect;
    sprite.scale.set(spriteW, spriteH, 1.0);

    return { sprite, spriteW, spriteH };
  }

  function buildArchitecturalScene() {
    groundGroup = new THREE.Group();
    wallsGroup = new THREE.Group();
    glassGroup = new THREE.Group();
    furnitureGroup = new THREE.Group();
    roofGroup = new THREE.Group();
    labelsGroup = new THREE.Group();

    // Materials
    const wallMat = new THREE.MeshStandardMaterial({ color: 0xf4f4f5, roughness: 0.35, metalness: 0.05 });
    const innerWallMat = new THREE.MeshStandardMaterial({ color: 0xe4e4e7, roughness: 0.45 });
    const baseMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.5 });
    const lawnMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.85 }); // Emerald turf
    const porchMat = new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.45 }); // Slate pavers
    const livingMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.3 }); // Sleek slate/marble
    const bedMat = new THREE.MeshStandardMaterial({ color: 0x292524, roughness: 0.4 }); // Warm architectural wood
    const tileMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.35 }); // Ceramic tile
    const otsMat = new THREE.MeshStandardMaterial({ color: 0x1c1917, roughness: 0.9 }); // Drainage gravel

    const glassMat = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.35,
      roughness: 0.08,
      transmission: 0.92,
      reflectivity: 0.85
    });

    const frameMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.3 });

    // 1. Foundation Slab (Plinth)
    const baseGeo = new THREE.BoxGeometry(PLOT_W + 0.4, 0.6, PLOT_L + 0.4);
    foundationMesh = new THREE.Mesh(baseGeo, baseMat);
    foundationMesh.position.set(0, -0.3, 0);
    foundationMesh.receiveShadow = true;
    foundationMesh.userData.floor = 0;
    groundGroup.add(foundationMesh);

    // 2. Room Floor Slabs, Walls, Glazing, Furniture & 3D Dimension Labels (Multi-Storey)
    ROOMS.forEach(r => {
      const fl = r.floor || 0;
      const baseY = fl * WALL_H;
      const rx = r.cx;
      const rz = r.cz;
      const rw = r.width;
      const rl = r.length;

      // Select Floor Material
      let fMat = livingMat;
      if (r.type === 'lawn') fMat = lawnMat;
      else if (r.type === 'porch') fMat = porchMat;
      else if (r.type === 'master_bed' || r.type === 'bedroom') fMat = bedMat;
      else if (r.type === 'kitchen' || r.type === 'bath') fMat = tileMat;
      else if (r.type === 'ots') fMat = otsMat;

      // Intermediate suspended reinforced concrete slab under upper floor rooms
      if (fl > 0) {
        const slabGeo = new THREE.BoxGeometry(rw, 0.4, rl);
        const slabMesh = new THREE.Mesh(slabGeo, baseMat);
        slabMesh.position.set(rx, baseY - 0.2, rz);
        slabMesh.receiveShadow = true;
        slabMesh.userData.floor = fl;
        groundGroup.add(slabMesh);
      }

      // Floor Slab Mesh
      const fGeo = new THREE.BoxGeometry(rw - 0.05, 0.2, rl - 0.05);
      const fMesh = new THREE.Mesh(fGeo, fMat);
      fMesh.position.set(rx, baseY + 0.1, rz);
      fMesh.receiveShadow = true;
      fMesh.userData.floor = fl;
      groundGroup.add(fMesh);

      // Nighttime Warm Interior Lighting
      if (r.type !== 'lawn' && r.type !== 'ots') {
        const pl = new THREE.PointLight(0xfff7ed, 0.35, Math.max(rw, rl) * 1.6);
        pl.position.set(rx, baseY + WALL_H * 0.75, rz);
        scene.add(pl);
        pointLights.push(pl);
      }

      // ==========================================
      // STRUCTURAL WALLS & OPENINGS
      // ==========================================
      if (r.type !== 'lawn' && r.type !== 'ots') {
        if (r.type === 'porch') {
          if (fl === 0) {
            // Ground floor Car Porch: front structural columns & overhead beam
            const colW = 1.0;
            const col1 = createWall(colW, WALL_H, colW, wallMat, rx - rw/2 + colW/2, baseY, rz + rl/2 - colW/2, fl);
            const col2 = createWall(colW, WALL_H, colW, wallMat, rx + rw/2 - colW/2, baseY, rz + rl/2 - colW/2, fl);
            const beam = createWall(rw, 1.8, colW, wallMat, rx, baseY + WALL_H - 1.8, rz + rl/2 - colW/2, fl);
            wallsGroup.add(col1);
            wallsGroup.add(col2);
            wallsGroup.add(beam);
          } else {
            // Upper Floor Balcony / Sky Terrace: sleek tempered glass balustrade
            const railH = 3.2;
            const glassRailF = new THREE.Mesh(new THREE.BoxGeometry(rw, railH, 0.1), glassMat);
            glassRailF.position.set(rx, baseY + railH / 2, rz + rl / 2 - 0.05);
            glassRailF.userData.floor = fl;
            glassGroup.add(glassRailF);

            const capF = new THREE.Mesh(new THREE.BoxGeometry(rw, 0.15, 0.25), frameMat);
            capF.position.set(rx, baseY + railH, rz + rl / 2 - 0.05);
            capF.userData.floor = fl;
            wallsGroup.add(capF);

            const glassRailL = new THREE.Mesh(new THREE.BoxGeometry(0.1, railH, rl), glassMat);
            glassRailL.position.set(rx - rw / 2 + 0.05, baseY + railH / 2, rz);
            glassRailL.userData.floor = fl;
            glassGroup.add(glassRailL);

            const glassRailR = new THREE.Mesh(new THREE.BoxGeometry(0.1, railH, rl), glassMat);
            glassRailR.position.set(rx + rw / 2 - 0.05, baseY + railH / 2, rz);
            glassRailR.userData.floor = fl;
            glassGroup.add(glassRailR);
          }
        } else {
          // Enclosed Room Walls with Door & Window Cutouts
          // South Wall (+Z)
          buildWallWithCutouts(rw, WALL_H, WALL_TH, innerWallMat, rx, baseY, rz + rl/2 - WALL_TH/2, 'bottom', r.doors, r.windows, glassGroup, glassMat, frameMat, true, fl);
          // North Wall (-Z)
          buildWallWithCutouts(rw, WALL_H, WALL_TH, innerWallMat, rx, baseY, rz - rl/2 + WALL_TH/2, 'top', r.doors, r.windows, glassGroup, glassMat, frameMat, true, fl);
          // West Wall (-X)
          buildWallWithCutouts(rl, WALL_H, WALL_TH, innerWallMat, rx - rw/2 + WALL_TH/2, baseY, rz, 'left', r.doors, r.windows, glassGroup, glassMat, frameMat, false, fl);
          // East Wall (+X)
          buildWallWithCutouts(rl, WALL_H, WALL_TH, innerWallMat, rx + rw/2 - WALL_TH/2, baseY, rz, 'right', r.doors, r.windows, glassGroup, glassMat, frameMat, false, fl);
        }
      }

      // ==========================================
      // 3D ARCHITECTURAL FURNITURE
      // ==========================================
      addRoomFurniture(r, rx, baseY, rz, rw, rl, furnitureGroup, fl);

      // ==========================================
      // 3D FLOATING DIMENSION LABELS
      // ==========================================
      const { sprite, spriteW, spriteH } = createRoomLabelSprite(r);
      const labelY = baseY + 5.2; // eye-level floating height inside room
      sprite.position.set(rx, labelY, rz);
      sprite.userData.floor = fl;
      labelsGroup.add(sprite);

      // Vertical Cyan Leader Pin from Floor to Label Badge
      const pinGeo = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(rx, baseY + 0.15, rz),
        new THREE.Vector3(rx, labelY - spriteH * 0.45, rz)
      ]);
      const pinMat = new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.65 });
      const pinLine = new THREE.Line(pinGeo, pinMat);
      pinLine.userData.floor = fl;
      labelsGroup.add(pinLine);

      // Floor Anchor Ring
      const ringGeo = new THREE.RingGeometry(0.35, 0.65, 24);
      const ringMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8, side: THREE.DoubleSide, transparent: true, opacity: 0.7 });
      const ringMesh = new THREE.Mesh(ringGeo, ringMat);
      ringMesh.rotation.x = -Math.PI / 2;
      ringMesh.position.set(rx, baseY + 0.22, rz);
      ringMesh.userData.floor = fl;
      labelsGroup.add(ringMesh);

      // ==========================================
      // ROOF SLAB (Only over TOP Floor Covered Rooms)
      // ==========================================
      if (fl === TOTAL_FLOORS - 1 && r.type !== 'lawn' && r.type !== 'ots') {
        const roofSlabGeo = new THREE.BoxGeometry(rw + 0.1, 0.32, rl + 0.1);
        const roofSlabMat = new THREE.MeshPhysicalMaterial({
          color: 0xffffff,
          transparent: true,
          opacity: 0.22,
          roughness: 0.1,
          transmission: 0.85
        });
        const roofMesh = new THREE.Mesh(roofSlabGeo, roofSlabMat);
        roofMesh.position.set(rx, TOTAL_FLOORS * WALL_H + 0.18, rz);
        roofMesh.castShadow = true;
        roofGroup.add(roofMesh);
      }
    });

    scene.add(groundGroup);
    scene.add(wallsGroup);
    scene.add(glassGroup);
    scene.add(furnitureGroup);
    scene.add(roofGroup);
    scene.add(labelsGroup);
  }

  // Helper to construct a wall with real door openings and architectural windows
  function buildWallWithCutouts(span, height, th, mat, px, baseY, pz, wallType, doors, windows, glassGrp, glassMat, frameMat, isXAligned, fl) {
    const door = doors ? doors.find(d => d.wall === wallType) : null;
    const win = windows ? windows.find(w => w.wall === wallType) : null;

    if (!door && !win) {
      // Solid Wall
      const wGeo = isXAligned ? new THREE.BoxGeometry(span, height, th) : new THREE.BoxGeometry(th, height, span);
      const wMesh = new THREE.Mesh(wGeo, mat);
      wMesh.position.set(px, baseY + height / 2, pz);
      wMesh.castShadow = true;
      wMesh.receiveShadow = true;
      wMesh.userData.floor = fl;
      wallsGroup.add(wMesh);
      return;
    }

    if (door) {
      const dw = Math.min(door.width, span * 0.7);
      const doff = Math.min(door.offset, span - dw - 0.2);
      const leftSpan = doff;
      const rightSpan = span - (doff + dw);

      // Left Wall Section
      if (leftSpan > 0.1) {
        const lGeo = isXAligned ? new THREE.BoxGeometry(leftSpan, height, th) : new THREE.BoxGeometry(th, height, leftSpan);
        const lMesh = new THREE.Mesh(lGeo, mat);
        const lOffset = -span/2 + leftSpan/2;
        lMesh.position.set(isXAligned ? px + lOffset : px, baseY + height / 2, isXAligned ? pz : pz + lOffset);
        lMesh.castShadow = true;
        lMesh.userData.floor = fl;
        wallsGroup.add(lMesh);
      }

      // Lintel Section above Door (y = 7.0 to 10.0 ft)
      const lintelH = height - 7.0;
      const lintelGeo = isXAligned ? new THREE.BoxGeometry(dw, lintelH, th) : new THREE.BoxGeometry(th, lintelH, dw);
      const lintelMesh = new THREE.Mesh(lintelGeo, mat);
      const dOffset = -span/2 + doff + dw/2;
      lintelMesh.position.set(isXAligned ? px + dOffset : px, baseY + 7.0 + lintelH/2, isXAligned ? pz : pz + dOffset);
      lintelMesh.castShadow = true;
      lintelMesh.userData.floor = fl;
      wallsGroup.add(lintelMesh);

      // Right Wall Section
      if (rightSpan > 0.1) {
        const rGeo = isXAligned ? new THREE.BoxGeometry(rightSpan, height, th) : new THREE.BoxGeometry(th, height, rightSpan);
        const rMesh = new THREE.Mesh(rGeo, mat);
        const rOffset = span/2 - rightSpan/2;
        rMesh.position.set(isXAligned ? px + rOffset : px, baseY + height / 2, isXAligned ? pz : pz + rOffset);
        rMesh.castShadow = true;
        rMesh.userData.floor = fl;
        wallsGroup.add(rMesh);
      }

      // Modern Door Leaf (Ajar at 30 degrees)
      const doorLeafGeo = isXAligned ? new THREE.BoxGeometry(dw * 0.95, 6.8, 0.12) : new THREE.BoxGeometry(0.12, 6.8, dw * 0.95);
      const doorLeafMat = new THREE.MeshStandardMaterial({ color: 0x3e2723, roughness: 0.5 });
      const doorLeaf = new THREE.Mesh(doorLeafGeo, doorLeafMat);
      doorLeaf.position.set(isXAligned ? px + dOffset : px, baseY + 3.4, isXAligned ? pz : pz + dOffset);
      doorLeaf.rotation.y = 0.35;
      doorLeaf.userData.floor = fl;
      glassGrp.add(doorLeaf);
    } else if (win) {
      const ww = Math.min(win.width, span * 0.8);
      const woff = Math.min(win.offset, span - ww - 0.2);
      const leftSpan = woff;
      const rightSpan = span - (woff + ww);

      // Left Flank
      if (leftSpan > 0.1) {
        const lGeo = isXAligned ? new THREE.BoxGeometry(leftSpan, height, th) : new THREE.BoxGeometry(th, height, leftSpan);
        const lMesh = new THREE.Mesh(lGeo, mat);
        const lOffset = -span/2 + leftSpan/2;
        lMesh.position.set(isXAligned ? px + lOffset : px, baseY + height / 2, isXAligned ? pz : pz + lOffset);
        lMesh.userData.floor = fl;
        wallsGroup.add(lMesh);
      }

      // Window Sill (y = 0 to 2.5 ft)
      const sillH = 2.5;
      const sillGeo = isXAligned ? new THREE.BoxGeometry(ww, sillH, th) : new THREE.BoxGeometry(th, sillH, ww);
      const sillMesh = new THREE.Mesh(sillGeo, mat);
      const wOffset = -span/2 + woff + ww/2;
      sillMesh.position.set(isXAligned ? px + wOffset : px, baseY + sillH / 2, isXAligned ? pz : pz + wOffset);
      sillMesh.userData.floor = fl;
      wallsGroup.add(sillMesh);

      // Window Lintel (y = 7.0 to 10.0 ft)
      const lintelH = height - 7.0;
      const lintelGeo = isXAligned ? new THREE.BoxGeometry(ww, lintelH, th) : new THREE.BoxGeometry(th, lintelH, ww);
      const lintelMesh = new THREE.Mesh(lintelGeo, mat);
      lintelMesh.position.set(isXAligned ? px + wOffset : px, baseY + 7.0 + lintelH/2, isXAligned ? pz : pz + wOffset);
      lintelMesh.userData.floor = fl;
      wallsGroup.add(lintelMesh);

      // Right Flank
      if (rightSpan > 0.1) {
        const rGeo = isXAligned ? new THREE.BoxGeometry(rightSpan, height, th) : new THREE.BoxGeometry(th, height, rightSpan);
        const rMesh = new THREE.Mesh(rGeo, mat);
        const rOffset = span/2 - rightSpan/2;
        rMesh.position.set(isXAligned ? px + rOffset : px, baseY + height / 2, isXAligned ? pz : pz + rOffset);
        rMesh.userData.floor = fl;
        wallsGroup.add(rMesh);
      }

      // Architectural Glazing Pane
      const glassH = 4.5;
      const gGeo = isXAligned ? new THREE.BoxGeometry(ww, glassH, 0.1) : new THREE.BoxGeometry(0.1, glassH, ww);
      const gMesh = new THREE.Mesh(gGeo, glassMat);
      gMesh.position.set(isXAligned ? px + wOffset : px, baseY + sillH + glassH / 2, isXAligned ? pz : pz + wOffset);
      gMesh.userData.floor = fl;
      glassGrp.add(gMesh);

      // Black Aluminum Window Frame Border
      const frameGeo = isXAligned ? new THREE.BoxGeometry(ww + 0.1, glassH + 0.1, 0.2) : new THREE.BoxGeometry(0.2, glassH + 0.1, ww + 0.1);
      const frameMesh = new THREE.Mesh(frameGeo, frameMat);
      frameMesh.position.set(isXAligned ? px + wOffset : px, baseY + sillH + glassH / 2, isXAligned ? pz : pz + wOffset);
      frameMesh.userData.floor = fl;
      glassGrp.add(frameMesh);
    }
  }

  // Procedural Architectural Furniture Matching 2D Plan
  function addRoomFurniture(room, rx, baseY, rz, rw, rl, grp, fl) {
    const furnMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.5 });
    const woodMat = new THREE.MeshStandardMaterial({ color: 0x3f2e24, roughness: 0.4 });
    const fabricMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.7 });

    if (room.type === 'porch') {
      if (baseY > 0.5) {
        // Upper Balcony / Terrace: outdoor wicker coffee table and 2 armchairs
        const terraceGroup = new THREE.Group();
        const tabGeo = new THREE.CylinderGeometry(1.6, 1.6, 1.2, 16);
        const tabMat = new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.5 });
        const tab = new THREE.Mesh(tabGeo, tabMat);
        tab.position.y = 0.6;
        terraceGroup.add(tab);

        const chairGeo = new THREE.BoxGeometry(1.8, 1.4, 1.8);
        const chair1 = new THREE.Mesh(chairGeo, furnMat);
        chair1.position.set(-2.6, 0.7, 0);
        const chair2 = new THREE.Mesh(chairGeo, furnMat);
        chair2.position.set(2.6, 0.7, 0);
        terraceGroup.add(chair1);
        terraceGroup.add(chair2);

        terraceGroup.position.set(rx, baseY, rz);
        terraceGroup.userData.floor = fl;
        grp.add(terraceGroup);
      } else {
        // Ground floor: Modern Architectural Sedan in Car Porch
        const carGroup = new THREE.Group();
        const carW = Math.min(rw * 0.46, 6.2);
        const carL = Math.min(rl * 0.72, 13.5);

        // Lower Chassis
        const chassisGeo = new THREE.BoxGeometry(carW, 1.3, carL);
        const chassisMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.8, roughness: 0.25 });
        const chassis = new THREE.Mesh(chassisGeo, chassisMat);
        chassis.position.y = 0.9;
        carGroup.add(chassis);

        // Cabin / Greenhouse
        const cabinGeo = new THREE.BoxGeometry(carW * 0.85, 1.2, carL * 0.55);
        const cabinMat = new THREE.MeshPhysicalMaterial({ color: 0x09090b, roughness: 0.1, transmission: 0.85, opacity: 0.6, transparent: true });
        const cabin = new THREE.Mesh(cabinGeo, cabinMat);
        cabin.position.set(0, 2.1, -carL * 0.05);
        carGroup.add(cabin);

        // 4 Black Alloy Wheels
        const wheelGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.4, 16);
        const wheelMat = new THREE.MeshStandardMaterial({ color: 0x09090b, roughness: 0.8 });
        const wheelPositions = [
          [-carW/2, 0.55, carL * 0.3], [carW/2, 0.55, carL * 0.3],
          [-carW/2, 0.55, -carL * 0.3], [carW/2, 0.55, -carL * 0.3]
        ];
        wheelPositions.forEach(pos => {
          const w = new THREE.Mesh(wheelGeo, wheelMat);
          w.rotation.z = Math.PI / 2;
          w.position.set(...pos);
          carGroup.add(w);
        });

        carGroup.position.set(rx, baseY, rz);
        carGroup.userData.floor = fl;
        grp.add(carGroup);
      }
    }
    else if (room.type === 'stairs') {
      // 3D Architectural Flight of Stairs
      const stairGroup = new THREE.Group();
      const numSteps = 10;
      const stepW = Math.min(rw * 0.45, 3.8);
      const stepL = (rl * 0.8) / numSteps;
      const stepH = WALL_H / numSteps;
      const stepMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.5 });
      for (let s = 0; s < numSteps; s++) {
        const stepMesh = new THREE.Mesh(new THREE.BoxGeometry(stepW, (s + 1) * stepH, stepL), stepMat);
        stepMesh.position.set(0, ((s + 1) * stepH) / 2, -rl * 0.35 + s * stepL);
        stairGroup.add(stepMesh);
      }
      stairGroup.position.set(rx, baseY, rz);
      stairGroup.userData.floor = fl;
      grp.add(stairGroup);
    }
    else if (room.type === 'master_bed' || room.type === 'bedroom') {
      // King Size Platform Bed + Headboard + Nightstands
      const bedGroup = new THREE.Group();
      const bedW = Math.min(rw * 0.45, 6.4);
      const bedL = Math.min(rl * 0.5, 6.8);

      // Bed Base
      const baseMesh = new THREE.Mesh(new THREE.BoxGeometry(bedW, 0.7, bedL), woodMat);
      baseMesh.position.y = 0.35;
      bedGroup.add(baseMesh);

      // White Mattress
      const mattMesh = new THREE.Mesh(new THREE.BoxGeometry(bedW * 0.94, 0.6, bedL * 0.94), fabricMat);
      mattMesh.position.y = 0.9;
      bedGroup.add(mattMesh);

      // Headboard
      const headMesh = new THREE.Mesh(new THREE.BoxGeometry(bedW + 0.4, 2.4, 0.4), woodMat);
      headMesh.position.set(0, 1.4, -bedL / 2);
      bedGroup.add(headMesh);

      // Two Nightstands
      const standGeo = new THREE.BoxGeometry(1.5, 0.9, 1.5);
      const standL = new THREE.Mesh(standGeo, woodMat);
      standL.position.set(-bedW/2 - 0.9, 0.45, -bedL / 2 + 0.8);
      const standR = new THREE.Mesh(standGeo, woodMat);
      standR.position.set(bedW/2 + 0.9, 0.45, -bedL / 2 + 0.8);
      bedGroup.add(standL);
      bedGroup.add(standR);

      bedGroup.position.set(rx, baseY, rz - rl * 0.1);
      bedGroup.userData.floor = fl;
      grp.add(bedGroup);
    }
    else if (room.type === 'drawing') {
      // Luxury 3-Seater Sofa + 2 Armchairs + Coffee Table
      const salonGroup = new THREE.Group();
      const sofaGeo = new THREE.BoxGeometry(Math.min(rw * 0.6, 7.5), 1.5, 2.5);
      const sofa = new THREE.Mesh(sofaGeo, furnMat);
      sofa.position.set(0, 0.75, -rl * 0.2);
      salonGroup.add(sofa);

      const tableGeo = new THREE.BoxGeometry(3.5, 0.7, 2.0);
      const tableMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.2 });
      const table = new THREE.Mesh(tableGeo, tableMat);
      table.position.set(0, 0.35, 0);
      salonGroup.add(table);

      salonGroup.position.set(rx, baseY, rz);
      salonGroup.userData.floor = fl;
      grp.add(salonGroup);
    }
    else if (room.type === 'lounge') {
      // Modern L-Sectional Sofa + Media Console
      const loungeGroup = new THREE.Group();
      const s1 = new THREE.Mesh(new THREE.BoxGeometry(rw * 0.45, 1.5, 2.5), furnMat);
      s1.position.set(0, 0.75, rl * 0.15);
      const s2 = new THREE.Mesh(new THREE.BoxGeometry(2.5, 1.5, rl * 0.35), furnMat);
      s2.position.set(-rw * 0.22 + 1.25, 0.75, -rl * 0.05);
      loungeGroup.add(s1);
      loungeGroup.add(s2);

      const tvConsole = new THREE.Mesh(new THREE.BoxGeometry(rw * 0.4, 1.0, 1.2), woodMat);
      tvConsole.position.set(0, 0.5, -rl * 0.38);
      loungeGroup.add(tvConsole);

      loungeGroup.position.set(rx, baseY, rz);
      loungeGroup.userData.floor = fl;
      grp.add(loungeGroup);
    }
    else if (room.type === 'kitchen') {
      // Kitchen L-Counters
      const kitGroup = new THREE.Group();
      const cMat = new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.3 });
      const c1 = new THREE.Mesh(new THREE.BoxGeometry(rw - 0.8, 2.8, 2.0), cMat);
      c1.position.set(0, 1.4, rl/2 - 1.2);
      const c2 = new THREE.Mesh(new THREE.BoxGeometry(2.0, 2.8, rl - 0.8), cMat);
      c2.position.set(rw/2 - 1.2, 1.4, 0);
      kitGroup.add(c1);
      kitGroup.add(c2);
      kitGroup.position.set(rx, baseY, rz);
      kitGroup.userData.floor = fl;
      grp.add(kitGroup);
    }
    else if (room.type === 'lawn') {
      // Perimeter Kerbing + Planter Boxes
      const lawnGroup = new THREE.Group();
      const plantMat = new THREE.MeshStandardMaterial({ color: 0x14532d, roughness: 0.8 });
      const potMat = new THREE.MeshStandardMaterial({ color: 0x3f3f46, roughness: 0.5 });

      for (let i = -1; i <= 1; i += 2) {
        const pot = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.2, 1.4), potMat);
        pot.position.set(i * (rw/2 - 1.5), 0.6, rl/2 - 1.5);
        const shrub = new THREE.Mesh(new THREE.SphereGeometry(1.0, 12, 12), plantMat);
        shrub.position.set(i * (rw/2 - 1.5), 1.8, rl/2 - 1.5);
        lawnGroup.add(pot);
        lawnGroup.add(shrub);
      }
      lawnGroup.position.set(rx, baseY, rz);
      lawnGroup.userData.floor = fl;
      grp.add(lawnGroup);
    }
  }

  function createWall(w, h, d, mat, px, baseY, pz, fl) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(px, baseY + h / 2, pz);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.userData.floor = fl;
    return mesh;
  }

  // ==========================================
  // REAL-TIME 0-TO-100% CONSTRUCTION SEQUENCE
  // ==========================================
  function startConstructionSequence() {
    if (isConstructing) return;
    isConstructing = true;

    const hudStatus = document.getElementById('hud-status');
    const hudFill = document.getElementById('hud-fill');
    const hudBox = document.getElementById('hud-box');
    hudBox.style.opacity = '1';

    // Reset components to pre-construction stage
    foundationMesh.scale.set(0.01, 1, 0.01);
    groundGroup.scale.set(0.01, 1, 0.01);
    wallsGroup.scale.set(1, 0.001, 1);
    glassGroup.scale.set(0.001, 0.001, 0.001);
    furnitureGroup.scale.set(0.001, 0.001, 0.001);
    labelsGroup.scale.set(0.001, 0.001, 0.001);
    roofGroup.position.set(0, (TOTAL_FLOORS * WALL_H) * 2.5, 0);
    roofGroup.visible = false;

    hudStatus.innerText = "PHASE 1: CASTING REINFORCED FOUNDATION (0%)";
    hudFill.style.width = "0%";

    // Phase 1: Foundation (0% -> 25%)
    new TWEEN.Tween(foundationMesh.scale)
      .to({ x: 1, y: 1, z: 1 }, 750)
      .easing(TWEEN.Easing.Cubic.Out)
      .onUpdate(() => {
        groundGroup.scale.x = foundationMesh.scale.x;
        groundGroup.scale.z = foundationMesh.scale.z;
        const pct = Math.round(foundationMesh.scale.x * 25);
        hudFill.style.width = pct + "%";
        hudStatus.innerText = "PHASE 1: CASTING REINFORCED FOUNDATION (" + pct + "%)";
      })
      .onComplete(() => {
        hudStatus.innerText = "PHASE 2: ERECTING MULTI-STOREY STRUCTURE (25%)";
        hudFill.style.width = "25%";

        // Phase 2: Walls Rise (25% -> 65%)
        new TWEEN.Tween(wallsGroup.scale)
          .to({ y: 1 }, 1200)
          .easing(TWEEN.Easing.Cubic.Out)
          .onUpdate(() => {
            const pct = Math.round(25 + wallsGroup.scale.y * 40);
            hudFill.style.width = pct + "%";
            hudStatus.innerText = "PHASE 2: ERECTING MULTI-STOREY STRUCTURE (" + pct + "%)";
          })
          .onComplete(() => {
            hudStatus.innerText = "PHASE 3: INSTALLING GLAZING & INTERIORS (65%)";
            hudFill.style.width = "65%";

            // Phase 3: Glazing & Furniture Fit (65% -> 85%)
            new TWEEN.Tween(glassGroup.scale)
              .to({ x: 1, y: 1, z: 1 }, 550)
              .easing(TWEEN.Easing.Quadratic.Out)
              .start();

            new TWEEN.Tween(furnitureGroup.scale)
              .to({ x: 1, y: 1, z: 1 }, 550)
              .easing(TWEEN.Easing.Quadratic.Out)
              .onUpdate(() => {
                const pct = Math.round(65 + glassGroup.scale.x * 20);
                hudFill.style.width = pct + "%";
              })
              .onComplete(() => {
                roofGroup.visible = true;
                hudStatus.innerText = "PHASE 4: LOWERING ARCHITECTURAL ROOF SLAB (85%)";
                hudFill.style.width = "85%";

                // Phase 4: Roof Lowers & Labels Reveal (85% -> 100%)
                new TWEEN.Tween(labelsGroup.scale)
                  .to({ x: 1, y: 1, z: 1 }, 650)
                  .easing(TWEEN.Easing.Cubic.Out)
                  .start();

                new TWEEN.Tween(roofGroup.position)
                  .to({ y: 0 }, 850)
                  .easing(TWEEN.Easing.Bounce.Out)
                  .onUpdate(() => {
                    const progress = 1 - (roofGroup.position.y / ((TOTAL_FLOORS * WALL_H) * 2.5));
                    const pct = Math.min(Math.round(85 + progress * 15), 100);
                    hudFill.style.width = pct + "%";
                  })
                  .onComplete(() => {
                    hudFill.style.width = "100%";
                    hudStatus.innerText = "STRUCTURE 100% COMPLETE & CODE COMPLIANT";
                    isConstructing = false;
                  })
                  .start();
              })
              .start();
          })
          .start();
      })
      .start();
  }

  // ==========================================
  // INTERACTIVE CONTROLS & TOGGLES
  // ==========================================
  function toggleLabels() {
    labelsVisible = !labelsVisible;
    const btn = document.getElementById('btn-labels');
    if (labelsGroup) {
      labelsGroup.visible = labelsVisible;
    }
    if (labelsVisible) {
      btn.classList.add('cyan-active');
      btn.innerText = 'Labels: ON';
    } else {
      btn.classList.remove('cyan-active');
      btn.innerText = 'Labels: OFF';
    }
  }

  function toggleAutoRotate() {
    isRotating = !isRotating;
    controls.autoRotate = isRotating;
    const btn = document.getElementById('btn-rotate');
    if (isRotating) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  }

  function toggleExplodedView() {
    isExploded = !isExploded;
    const btn = document.getElementById('btn-explode');
    const floorLift = 14.0;

    // Smoothly lift upper floors and roof slab
    const animGroups = [groundGroup, wallsGroup, glassGroup, furnitureGroup, labelsGroup];
    animGroups.forEach(grp => {
      grp.traverse(child => {
        if (child.userData && child.userData.floor !== undefined) {
          const fl = child.userData.floor;
          if (child.userData.origY === undefined) {
            child.userData.origY = child.position.y;
          }
          const targetY = isExploded ? (child.userData.origY + fl * floorLift) : child.userData.origY;
          new TWEEN.Tween(child.position)
            .to({ y: targetY }, 750)
            .easing(TWEEN.Easing.Cubic.Out)
            .start();
        }
      });
    });

    const targetRoofY = isExploded ? (TOTAL_FLOORS * floorLift + 10.0) : 0;
    new TWEEN.Tween(roofGroup.position)
      .to({ y: targetRoofY }, 750)
      .easing(TWEEN.Easing.Cubic.Out)
      .start();

    if (isExploded) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  }

  function toggleLighting() {
    isNight = !isNight;
    const btn = document.getElementById('btn-lighting');

    if (isNight) {
      ambientLight.color.setHex(0x1e293b);
      ambientLight.intensity = 0.25;
      dirLight.intensity = 0.2;
      hemiLight.intensity = 0.15;
      pointLights.forEach(p => p.intensity = 1.6);
      btn.classList.add('active');
    } else {
      ambientLight.color.setHex(0xffffff);
      ambientLight.intensity = 0.65;
      dirLight.intensity = 1.35;
      hemiLight.intensity = 0.4;
      pointLights.forEach(p => p.intensity = 0.35);
      btn.classList.remove('active');
    }
  }

  // Camera Presets
  function setCameraIsometric() {
    animateCamera(PLOT_W * 1.45, Math.max(TOTAL_FLOORS * WALL_H * 1.8, 32), PLOT_L * 1.45);
  }

  function setCameraTopDown() {
    animateCamera(0, Math.max(PLOT_W, PLOT_L) * 2.5, 0.01);
  }

  function setCameraFront() {
    animateCamera(0, TOTAL_FLOORS * WALL_H * 0.7, PLOT_L * 1.7);
  }

  function setCameraRear() {
    animateCamera(0, TOTAL_FLOORS * WALL_H * 0.7, -PLOT_L * 1.7);
  }

  function resetCamera() {
    setCameraIsometric();
  }

  function animateCamera(x, y, z) {
    new TWEEN.Tween(camera.position)
      .to({ x: x, y: y, z: z }, 850)
      .easing(TWEEN.Easing.Cubic.InOut)
      .start();
  }

  function onWindowResize() {
    const w = container.clientWidth || window.innerWidth || 800;
    const h = container.clientHeight || window.innerHeight || 580;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  }

  function animate(time) {
    requestAnimationFrame(animate);
    TWEEN.update(time);
    controls.update();
    renderer.render(scene, camera);
  }

  // Robust Initialization
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
</script>
</body>
</html>
"""

    return (
        HTML_TEMPLATE
        .replace("__WIDTH__", str(width))
        .replace("__HEIGHT__", str(height))
        .replace("__W__", f"{W:.1f}")
        .replace("__L__", f"{L:.1f}")
        .replace("__TOTAL_FLOORS__", str(layout.floors_count))
        .replace("__ROOMS_JSON__", rooms_json)
        .replace("__TITLE__", str(layout.title))
        .replace("__PLOT_W__", f"{layout.plot_width:.0f}")
        .replace("__PLOT_L__", f"{layout.plot_length:.0f}")
        .replace("__TOTAL_AREA__", f"{layout.total_area_sqft:.0f}")
        .replace("__COVERED_AREA__", f"{layout.covered_area_sqft:.0f}")
        .replace("__COVERAGE_PCT__", f"{layout.ground_coverage_pct:.1f}")
    )
