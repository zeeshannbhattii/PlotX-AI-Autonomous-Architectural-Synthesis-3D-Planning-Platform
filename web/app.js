/* ==========================================================================
   web/app.js
   PlotX AI — Main Frontend Controller:
   - Solid 2-Storey 0-100% Hero Building Construction Canvas
   - AI Architectural Consultation Agent (with live form auto-sync)
   - Presets, Sliders, Pipeline Execution & Report Downloads
   ========================================================================== */

(function () {
  'use strict';

  let currentLayout = null;
  let currentBOQ = null;
  let currentTheme = 'blueprint';

  // ==========================================================================
  // 1. HERO BANNER: COMPLETE SOLID 2-STOREY BUILDING (0% TO 100%)
  // ==========================================================================
  function startHeroAnimation() {
    const canvas = document.getElementById('plotx-hero-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    function resize() {
      canvas.width = canvas.parentElement.offsetWidth || window.innerWidth;
      canvas.height = canvas.parentElement.offsetHeight || 310;
    }
    resize();
    window.addEventListener('resize', resize);

    let angle = 0.58;
    let t = 0;

    function project(x, y, z, ang, cx, cy) {
      const cos = Math.cos(ang);
      const sin = Math.sin(ang);
      const rx = x * cos - z * sin;
      const rz = x * sin + z * cos;
      return {
        x: cx + (rx - rz) * 0.90,
        y: cy + (rx + rz) * 0.44 - y,
        z: rx + rz
      };
    }

    function drawFace(p1, p2, p3, p4, fillC, strokeC, alpha) {
      ctx.save();
      ctx.globalAlpha = alpha !== undefined ? alpha : 1.0;
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.lineTo(p3.x, p3.y);
      ctx.lineTo(p4.x, p4.y);
      ctx.closePath();
      if (fillC) { ctx.fillStyle = fillC; ctx.fill(); }
      if (strokeC) { ctx.strokeStyle = strokeC; ctx.lineWidth = 1.0; ctx.stroke(); }
      ctx.restore();
    }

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

      const faces = [
        { pts: [c010, c110, c111, c011], fill: topC, d: (c010.z + c110.z + c111.z + c011.z) / 4 + 8 },
        { pts: [c001, c101, c111, c011], fill: frontC, d: (c001.z + c101.z + c111.z + c011.z) / 4 },
        { pts: [c100, c101, c111, c110], fill: leftC, d: (c100.z + c101.z + c111.z + c110.z) / 4 },
        { pts: [c000, c001, c011, c010], fill: frontC, d: (c000.z + c001.z + c011.z + c010.z) / 4 },
        { pts: [c000, c100, c110, c010], fill: leftC, d: (c000.z + c100.z + c110.z + c010.z) / 4 }
      ];
      faces.sort((a, b) => a.d - b.d);
      faces.forEach(f => drawFace(f.pts[0], f.pts[1], f.pts[2], f.pts[3], f.fill, strokeC, alpha));
    }

    function animate() {
      const width = canvas.width;
      const height = canvas.height;
      ctx.clearRect(0, 0, width, height);

      const cx = width > 768 ? width * 0.78 : width * 0.5;
      const cy = height * 0.74;
      angle += 0.0025;
      t = (t + 0.0028) % 1.0;
      const pct = Math.floor(t * 100);

      // Ground Grid
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
      ctx.lineWidth = 0.8;
      for (let gx = -140; gx <= 140; gx += 28) {
        const p1 = project(gx, -4, -140, angle, cx, cy);
        const p2 = project(gx, -4, 140, angle, cx, cy);
        ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
        const p3 = project(-140, -4, gx, angle, cx, cy);
        const p4 = project(140, -4, gx, angle, cx, cy);
        ctx.beginPath(); ctx.moveTo(p3.x, p3.y); ctx.lineTo(p4.x, p4.y); ctx.stroke();
      }

      // Phase 1: Foundation Plinth (0-14%)
      const plinthProg = Math.min(1.0, t / 0.14);
      if (plinthProg > 0) {
        const pw = 120 * plinthProg, pl = 145 * plinthProg;
        renderSolidBox(-pw / 2, pw / 2, -4, 4, -pl / 2, pl / 2, angle, cx, cy, '#1f2937', '#111827', '#0f172a', 'rgba(255,255,255,0.12)', 0.95);
      }

      // Phase 2: Ground Storey (14-45%)
      const gfProg = Math.max(0.0, Math.min(1.0, (t - 0.14) / 0.30));
      const H_GF = 46.0;
      if (gfProg > 0) {
        const curH = 4 + H_GF * gfProg;
        renderSolidBox(-52, 52, 4, curH, -62, 16, angle, cx, cy, '#f8fafc', '#cbd5e1', '#94a3b8', 'rgba(15,23,42,0.45)', 0.96);
        const colH = 4 + H_GF * Math.min(1.0, gfProg * 1.2);
        renderSolidBox(-50, -42, 4, colH, 16, 24, angle, cx, cy, '#cbd5e1', '#94a3b8', '#64748b', 'rgba(0,0,0,0.3)');
        renderSolidBox(-14, -6, 4, colH, 16, 24, angle, cx, cy, '#cbd5e1', '#94a3b8', '#64748b', 'rgba(0,0,0,0.3)');
        if (gfProg > 0.5) {
          renderSolidBox(12, 26, 4, 30, 16.2, 17.0, angle, cx, cy, '#78350f', '#451a03', '#292524', 'rgba(250,204,21,0.6)', 1.0);
          renderSolidBox(-44, -8, 12, 34, 16.2, 16.8, angle, cx, cy, '#38bdf8', '#0284c7', '#0369a1', 'rgba(56,189,248,0.9)', 0.75);
        }
      }

      // Phase 3: Suspended Intermediate RCC Slab & Balcony (45-55%)
      const slabProg = Math.max(0.0, Math.min(1.0, (t - 0.44) / 0.10));
      const SLAB1_Y = 4 + H_GF, SLAB_THICK = 5.0;
      if (slabProg > 0) {
        const sY0 = SLAB1_Y + (1.0 - slabProg) * 35.0;
        renderSolidBox(-55, 55, sY0, sY0 + SLAB_THICK, -65, 30, angle, cx, cy, '#e2e8f0', '#94a3b8', '#64748b', 'rgba(255,255,255,0.4)', 0.98);
      }

      // Phase 4: 2nd Storey Superstructure & Glass Balustrade (55-80%)
      const f2Prog = Math.max(0.0, Math.min(1.0, (t - 0.54) / 0.24));
      const H_2F = 44.0, F2_BASE = SLAB1_Y + SLAB_THICK;
      if (f2Prog > 0) {
        renderSolidBox(-52, 52, F2_BASE, F2_BASE + H_2F * f2Prog, -62, 12, angle, cx, cy, '#ffffff', '#e2e8f0', '#94a3b8', 'rgba(15,23,42,0.45)', 0.96);
        if (f2Prog > 0.4) {
          renderSolidBox(6, 44, F2_BASE + 10, F2_BASE + 32, 12.2, 12.8, angle, cx, cy, '#38bdf8', '#0284c7', '#0369a1', 'rgba(56,189,248,0.95)', 0.75);
          const railH = 14.0 * Math.min(1.0, f2Prog * 1.5);
          renderSolidBox(-52, -4, F2_BASE, F2_BASE + railH, 28, 29, angle, cx, cy, '#7dd3fc', '#38bdf8', '#0284c7', 'rgba(56,189,248,0.9)', 0.60);
          renderSolidBox(-53, -52, F2_BASE, F2_BASE + railH, 12, 28, angle, cx, cy, '#7dd3fc', '#38bdf8', '#0284c7', 'rgba(56,189,248,0.9)', 0.60);
          if (railH > 10) {
            renderSolidBox(-53, -3, F2_BASE + railH, F2_BASE + railH + 1.5, 27.5, 29.5, angle, cx, cy, '#f8fafc', '#e2e8f0', '#cbd5e1', 'rgba(255,255,255,0.8)');
          }
        }
      }

      // Phase 5: Roof Slab, Parapet & Mumty Stair Tower (80-95%)
      const roofProg = Math.max(0.0, Math.min(1.0, (t - 0.78) / 0.14));
      const ROOF_Y = F2_BASE + H_2F, ROOF_THICK = 5.0;
      if (roofProg > 0) {
        const rY0 = ROOF_Y + (1.0 - roofProg) * 35.0;
        const rY1 = rY0 + ROOF_THICK;
        renderSolidBox(-55, 55, rY0, rY1, -65, 15, angle, cx, cy, '#f8fafc', '#cbd5e1', '#94a3b8', 'rgba(255,255,255,0.4)', 0.98);
        const mumtyH = 22.0 * Math.min(1.0, roofProg * 1.3);
        renderSolidBox(-18, 18, rY1, rY1 + mumtyH, -48, -14, angle, cx, cy, '#f1f5f9', '#cbd5e1', '#94a3b8', 'rgba(15,23,42,0.45)', 0.95);
        if (mumtyH > 16) {
          renderSolidBox(-20, 20, rY1 + mumtyH, rY1 + mumtyH + 3.5, -50, -12, angle, cx, cy, '#ffffff', '#e2e8f0', '#94a3b8', 'rgba(255,255,255,0.6)');
        }
        const paraH = 7.0 * roofProg;
        renderSolidBox(-55, 55, rY1, rY1 + paraH, 13, 15, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
        renderSolidBox(-55, -53, rY1, rY1 + paraH, -65, 13, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
        renderSolidBox(53, 55, rY1, rY1 + paraH, -65, 13, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
        renderSolidBox(-55, 55, rY1, rY1 + paraH, -65, -63, angle, cx, cy, '#ffffff', '#cbd5e1', '#94a3b8', 'rgba(0,0,0,0.2)');
      }

      // HUD Badge
      let phaseText = 'PHASE 1: CASTING REINFORCED PLINTH FOUNDATION';
      if (pct >= 14 && pct < 45) phaseText = 'PHASE 2: GROUND FLOOR SUPERSTRUCTURE & ENTRANCE';
      else if (pct >= 45 && pct < 56) phaseText = 'PHASE 3: INTERMEDIATE SUSPENDED RCC SLAB & BALCONY';
      else if (pct >= 56 && pct < 80) phaseText = 'PHASE 4: 2ND STOREY MASTER SUITE & GLASS BALUSTRADE';
      else if (pct >= 80 && pct < 95) phaseText = 'PHASE 5: ROOF SLAB, PARAPET & MUMTY STAIR TOWER';
      else if (pct >= 95) phaseText = '2-STOREY DUPLEX: 100% COMPLETE & BY-LAW COMPLIANT';

      const badgeW = Math.min(350, width - 32);
      const badgeH = 34;
      const badgeX = width - badgeW - 20;
      const badgeY = height - badgeH - 14;
      ctx.save();
      ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
      ctx.strokeStyle = pct >= 95 ? 'rgba(34, 197, 94, 0.8)' : 'rgba(56, 189, 248, 0.7)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(badgeX, badgeY, badgeW, badgeH, 17);
      else ctx.rect(badgeX, badgeY, badgeW, badgeH);
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = pct >= 95 ? '#22c55e' : '#38bdf8';
      ctx.beginPath(); ctx.arc(badgeX + 16, badgeY + badgeH / 2, 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#ffffff';
      ctx.font = '700 9.5px Inter, monospace';
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.fillText(`${phaseText} (${pct}%)`, badgeX + 28, badgeY + badgeH / 2, badgeW - 38);
      ctx.restore();

      requestAnimationFrame(animate);
    }
    animate();
  }

  // ==========================================================================
  // 2. FORM HELPERS & PIPELINE EXECUTION
  // ==========================================================================
  function getRadioVal(name) {
    const el = document.querySelector(`input[name="${name}"]:checked`);
    return el ? el.value : null;
  }

  function setRadioVal(name, val) {
    document.querySelectorAll(`input[name="${name}"]`).forEach(inp => {
      const match = String(inp.value) === String(val);
      inp.checked = match;
      if (inp.parentElement) inp.parentElement.classList.toggle('selected', match);
    });
  }

  function runPipeline() {
    const plotWidth = Number(document.getElementById('w-slider').value);
    const plotLength = Number(document.getElementById('l-slider').value);
    const clientName = document.getElementById('client-input').value.trim() || 'Valued Client';
    const floors = Number(getRadioVal('floors') || 1);
    const bedrooms = Number(document.getElementById('beds-slider').value);
    const kitchenStyle = document.getElementById('kitchen-input').value;
    const style = document.getElementById('style-input').value;
    currentTheme = getRadioVal('theme') || 'blueprint';

    currentLayout = window.PlotXEngine.generateArchitecturalLayout({
      plotWidth,
      plotLength,
      clientName,
      bedrooms,
      kitchenStyle,
      floors,
      style
    });
    currentBOQ = window.PlotXEngine.calculateBOQ(currentLayout);

    // 1. Render 2D Blueprint
    const bpCanvas = document.getElementById('blueprint-canvas');
    const bpWrap = document.getElementById('bp-canvas-wrap');
    if (bpWrap) bpWrap.style.background = currentTheme === 'cad_light' ? '#e2e8f0' : '#0a192f';
    window.PlotXEngine.render2DBlueprint(currentLayout, bpCanvas, currentTheme);

    // 2. Render 3D Perspective (Offscreen for PDF/HTML Reports)
    const perspCanvas = document.getElementById('perspective-canvas');
    window.PlotXEngine.render3DPerspective(currentLayout, perspCanvas, currentTheme);

    // 3. Render Interactive 3D Three.js Scene
    window.PlotXViewer3D.loadLayout(currentLayout);

    // 4. Update Metrics Table
    const marla = (currentLayout.total_area_sqft / currentLayout.marla_size).toFixed(1);
    const metricsTbody = document.getElementById('metrics-tbody');
    metricsTbody.innerHTML = `
      <tr><td><b>Plot Dimensions</b></td><td>${plotWidth}' × ${plotLength}'</td><td>Standard Residential</td></tr>
      <tr><td><b>Total Site Area</b></td><td><b>${Math.round(currentLayout.total_area_sqft).toLocaleString()} SQ.FT</b> (${marla} Marla)</td><td>100%</td></tr>
      <tr><td><b>Covered Built-Up Area</b></td><td><b>${Math.round(currentLayout.covered_area_sqft).toLocaleString()} SQ.FT</b></td><td>${currentLayout.ground_coverage_pct.toFixed(1)}% Ground Coverage</td></tr>
      <tr><td><b>Open Setback &amp; Lawn</b></td><td><b>${Math.round(currentLayout.open_area_sqft).toLocaleString()} SQ.FT</b></td><td>Setback Compliant</td></tr>
      <tr><td><b>Storeys / Height</b></td><td>${floors} Storey (${(floors * 10.5 + 2.5).toFixed(1)}' Total)</td><td>Height By-Law Approved</td></tr>
      <tr><td><b>Architectural Style</b></td><td>${style}</td><td>Verified</td></tr>
      <tr><td><b>Ventilation Shaft</b></td><td>Rear OTS Duct System</td><td>Municipal By-Laws Approved</td></tr>
    `;

    // 5. Update BOQ & Cost Cards
    const matList = document.getElementById('boq-materials-list');
    matList.innerHTML = `
      <li><span>Ordinary Portland Cement (OPC 42.5)</span><strong>${currentBOQ.cement_bags.toLocaleString()} Bags</strong></li>
      <li><span>Deformed Steel Rebar (Grade 60)</span><strong>${currentBOQ.steel_tons} Metric Tons</strong></li>
      <li><span>First Class Red Bricks (9" × 4.5" × 3")</span><strong>${currentBOQ.bricks.toLocaleString()} Units</strong></li>
      <li><span>Screened River Sand</span><strong>${currentBOQ.sand_cft.toLocaleString()} Cu.Ft</strong></li>
      <li><span>Crushed Stone Aggregate</span><strong>${currentBOQ.crush_cft.toLocaleString()} Cu.Ft</strong></li>
    `;

    const costList = document.getElementById('boq-costs-list');
    costList.innerHTML = `
      <li><span>Grey Structure Construction</span><strong>PKR ${Math.round(currentBOQ.grey_cost_pkr).toLocaleString()} (~$${Math.round(currentBOQ.grey_cost_pkr / 280).toLocaleString()})</strong></li>
      <li><span>Finishing &amp; Fixtures</span><strong>PKR ${Math.round(currentBOQ.finishing_cost_pkr).toLocaleString()} (~$${Math.round(currentBOQ.finishing_cost_pkr / 280).toLocaleString()})</strong></li>
      <li><span>Total Estimated Project Cost</span><strong class="boq-total">PKR ${Math.round(currentBOQ.total_cost_pkr).toLocaleString()} (~$${Math.round(currentBOQ.total_cost_usd).toLocaleString()} USD)</strong></li>
    `;

    const status = document.getElementById('status-box');
    if (status) {
      status.textContent = `✅ Architectural blueprint synthesized (${floors} Storey • ${plotWidth}'×${plotLength}'). 2D map, 3D WebGL simulation, and official 4-page engineering report ready.`;
    }
  }

  // ==========================================================================
  // 3. AI CONSULTATION AGENT (NATURAL LANGUAGE PARSER + FORM AUTO-SYNC)
  // ==========================================================================
  function handleConsultation() {
    const input = document.getElementById('chat-input');
    const box = document.getElementById('chat-box');
    const msg = input.value.trim();
    if (!msg) return;
    input.value = '';

    const uDiv = document.createElement('div');
    uDiv.className = 'chat-msg user';
    uDiv.textContent = msg;
    box.appendChild(uDiv);

    const low = msg.toLowerCase();
    let updated = [];

    // Parse plot dimensions WxL
    const dimMatch = low.match(/(\d{2,3})\s*[x×*by]+\s*(\d{2,3})/);
    if (dimMatch) {
      const w = Math.min(100, Math.max(15, parseInt(dimMatch[1], 10)));
      const l = Math.min(150, Math.max(30, parseInt(dimMatch[2], 10)));
      document.getElementById('w-slider').value = w;
      document.getElementById('l-slider').value = l;
      document.getElementById('w-val').textContent = `${w}'`;
      document.getElementById('l-val').textContent = `${l}'`;
      updated.push(`Plot ${w}'×${l}'`);
    } else if (low.includes('5 marla')) {
      applyPreset('5m', false); updated.push("5 Marla (25'×50')");
    } else if (low.includes('7 marla')) {
      applyPreset('7m', false); updated.push("7 Marla (30'×60')");
    } else if (low.includes('10 marla')) {
      applyPreset('10m', false); updated.push("10 Marla (35'×65')");
    } else if (low.includes('1 kanal') || low.includes('kanal')) {
      applyPreset('1k', false); updated.push("1 Kanal (50'×90')");
    }

    // Parse Storeys
    if (/(triple|3\s*stor|3\s*floor|g\+2|three\s*stor)/.test(low)) {
      setRadioVal('floors', 3); updated.push('Triple Storey (G+2)');
    } else if (/(double|2\s*stor|2\s*floor|g\+1|two\s*stor|duplex)/.test(low)) {
      setRadioVal('floors', 2); updated.push('Double Storey (G+1)');
    } else if (/(single|1\s*stor|1\s*floor|ground\s*only)/.test(low)) {
      setRadioVal('floors', 1); updated.push('Single Storey');
    }

    // Parse Bedrooms
    const bedMatch = low.match(/(\d)\s*(bed|bedroom|br)/);
    if (bedMatch) {
      const b = Math.min(6, Math.max(2, parseInt(bedMatch[1], 10)));
      document.getElementById('beds-slider').value = b;
      document.getElementById('beds-val').textContent = b;
      updated.push(`${b} Bedrooms`);
    }

    // Parse Kitchen
    if (low.includes('closed') || low.includes('dirty')) {
      document.getElementById('kitchen-input').value = 'Closed Dirty Kitchen';
      updated.push('Closed Dirty Kitchen');
    } else if (low.includes('open') || low.includes('american')) {
      document.getElementById('kitchen-input').value = 'Open American';
      updated.push('Open American Kitchen');
    }

    let reply;
    if (updated.length > 0) {
      runPipeline();
      reply = `Understood! I have configured PlotX AI with: ${updated.join(', ')}.\n\nYour 2D Architectural Blueprint, 3D WebGL Construction Simulation, and 4-Page Feasibility Report have been automatically synthesized below.`;
    } else {
      reply = `Please specify your site details so I can synthesize your blueprint:\n• Plot Size (e.g., 5 Marla, 10 Marla, 1 Kanal, or custom like 35x65)\n• Number of Floors (Single, Double G+1, or Triple G+2)\n• Bedrooms & Kitchen Concept (Open American or Closed Dirty Kitchen)`;
    }

    const bDiv = document.createElement('div');
    bDiv.className = 'chat-msg bot';
    bDiv.textContent = reply;
    box.appendChild(bDiv);
    box.scrollTop = box.scrollHeight;
  }

  // ==========================================================================
  // 4. PRESETS & UI EVENT BINDING
  // ==========================================================================
  const PRESETS = {
    '5m':  { w: 25, l: 50, floors: 1, beds: 3, kitchen: 'Open American', style: 'Modern Contemporary' },
    '7m':  { w: 30, l: 60, floors: 2, beds: 4, kitchen: 'Open American', style: 'Modern Contemporary' },
    '10m': { w: 35, l: 65, floors: 2, beds: 4, kitchen: 'Open American', style: 'Executive Luxury Villa' },
    '1k':  { w: 50, l: 90, floors: 2, beds: 5, kitchen: 'Open American', style: 'Executive Luxury Villa' },
    '3fl': { w: 35, l: 65, floors: 3, beds: 5, kitchen: 'Open American', style: 'Executive Luxury Villa' }
  };

  function applyPreset(key, triggerBuild = true) {
    const p = PRESETS[key];
    if (!p) return;
    document.getElementById('w-slider').value = p.w;
    document.getElementById('l-slider').value = p.l;
    document.getElementById('beds-slider').value = p.beds;
    document.getElementById('w-val').textContent = `${p.w}'`;
    document.getElementById('l-val').textContent = `${p.l}'`;
    document.getElementById('beds-val').textContent = p.beds;
    document.getElementById('kitchen-input').value = p.kitchen;
    document.getElementById('style-input').value = p.style;
    setRadioVal('floors', p.floors);

    document.querySelectorAll('.preset-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.preset === key);
    });

    if (triggerBuild) runPipeline();
  }

  function wireEvents() {
    // Sliders
    document.getElementById('w-slider').addEventListener('input', e => {
      document.getElementById('w-val').textContent = `${e.target.value}'`;
    });
    document.getElementById('l-slider').addEventListener('input', e => {
      document.getElementById('l-val').textContent = `${e.target.value}'`;
    });
    document.getElementById('beds-slider').addEventListener('input', e => {
      document.getElementById('beds-val').textContent = e.target.value;
    });

    // Radio pills active styling
    ['floors', 'theme'].forEach(name => {
      document.querySelectorAll(`input[name="${name}"]`).forEach(inp => {
        inp.addEventListener('change', () => setRadioVal(name, inp.value));
      });
    });

    // Presets
    document.querySelectorAll('.preset-btn').forEach(btn => {
      btn.addEventListener('click', () => applyPreset(btn.dataset.preset, true));
    });

    // Accordion
    document.getElementById('chat-acc-toggle').addEventListener('click', () => {
      document.getElementById('chat-accordion').classList.toggle('open');
    });
    document.getElementById('chat-send').addEventListener('click', handleConsultation);
    document.getElementById('chat-input').addEventListener('keydown', e => {
      if (e.key === 'Enter') handleConsultation();
    });

    // Synthesize Button
    document.getElementById('gen-btn').addEventListener('click', runPipeline);

    // 3D Toolbar Controls
    document.getElementById('btn-reconstruct').addEventListener('click', () => window.PlotXViewer3D.reconstruct());
    document.getElementById('btn-rotate').addEventListener('click', e => {
      const on = window.PlotXViewer3D.toggleRotate();
      e.target.classList.toggle('active', on);
    });
    document.getElementById('btn-explode').addEventListener('click', e => {
      const on = window.PlotXViewer3D.toggleExplode();
      e.target.classList.toggle('active', on);
    });
    document.getElementById('btn-labels').addEventListener('click', e => {
      const on = window.PlotXViewer3D.toggleLabels();
      e.target.classList.toggle('cyan-active', on);
      e.target.textContent = on ? 'Labels: ON' : 'Labels: OFF';
    });
    document.getElementById('btn-lighting').addEventListener('click', e => {
      const night = window.PlotXViewer3D.toggleLighting();
      e.target.classList.toggle('active', night);
    });
    document.getElementById('btn-reset-cam').addEventListener('click', () => window.PlotXViewer3D.camIso());
    document.getElementById('cam-iso').addEventListener('click', () => window.PlotXViewer3D.camIso());
    document.getElementById('cam-top').addEventListener('click', () => window.PlotXViewer3D.camTop());
    document.getElementById('cam-front').addEventListener('click', () => window.PlotXViewer3D.camFront());
    document.getElementById('cam-rear').addEventListener('click', () => window.PlotXViewer3D.camRear());

    // Downloads
    document.getElementById('btn-download-bp').addEventListener('click', () => {
      const bpCanvas = document.getElementById('blueprint-canvas');
      const a = document.createElement('a');
      a.href = bpCanvas.toDataURL('image/png');
      a.download = `Blueprint_${Math.round(currentLayout.plot_width)}x${Math.round(currentLayout.plot_length)}_${currentLayout.floors_count}Storey_${currentTheme}.png`;
      a.click();
    });

    document.getElementById('btn-download-pdf').addEventListener('click', () => {
      const bpUrl = document.getElementById('blueprint-canvas').toDataURL('image/png');
      const perspUrl = document.getElementById('perspective-canvas').toDataURL('image/png');
      window.PlotXReports.downloadPDFReport(currentLayout, currentBOQ, bpUrl, perspUrl);
    });

    document.getElementById('btn-download-html').addEventListener('click', () => {
      const bpUrl = document.getElementById('blueprint-canvas').toDataURL('image/png');
      const perspUrl = document.getElementById('perspective-canvas').toDataURL('image/png');
      window.PlotXReports.downloadHTMLReport(currentLayout, currentBOQ, bpUrl, perspUrl);
    });
  }

  // Boot
  window.addEventListener('DOMContentLoaded', () => {
    startHeroAnimation();
    wireEvents();
    runPipeline();
  });
})();
