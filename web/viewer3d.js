/* ==========================================================================
   web/viewer3d.js
   PlotX AI — Real-Time Multi-Storey 3D Three.js WebGL Construction Engine
   ========================================================================== */

(function (global) {
  'use strict';

  // Safe Embedded TWEEN Fallback if CDN is slow/unavailable
  if (typeof global.TWEEN === 'undefined') {
    global.TWEEN = (function () {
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
          for (const k in this.toVals) this.startVals[k] = this.obj[k];
          this.startTime = performance.now();
          tweens.push(this);
          return this;
        }
        update(now) {
          const p = Math.min((now - this.startTime) / this.dur, 1.0);
          const e = this.ease(p);
          for (const k in this.toVals) this.obj[k] = this.startVals[k] + (this.toVals[k] - this.startVals[k]) * e;
          if (this.onUp) this.onUp();
          if (p >= 1.0) {
            if (this.onCo) this.onCo();
            return false;
          }
          return true;
        }
      }
      return {
        Tween,
        Easing: {
          Cubic: {
            Out: t => 1 - Math.pow(1 - t, 3),
            InOut: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2)
          },
          Quadratic: { Out: t => 1 - (1 - t) * (1 - t) },
          Bounce: {
            Out: t => {
              const n1 = 7.5625, d1 = 2.75;
              if (t < 1 / d1) return n1 * t * t;
              if (t < 2 / d1) return n1 * (t -= 1.5 / d1) * t + 0.75;
              if (t < 2.5 / d1) return n1 * (t -= 2.25 / d1) * t + 0.9375;
              return n1 * (t -= 2.625 / d1) * t + 0.984375;
            }
          }
        },
        update(time) {
          const now = time || performance.now();
          for (let i = tweens.length - 1; i >= 0; i--) {
            if (!tweens[i].update(now)) tweens.splice(i, 1);
          }
        },
        removeAll() {
          tweens.length = 0;
        }
      };
    })();
  }

  let scene, camera, renderer, controls, animFrameId;
  let foundationMesh, groundGroup, wallsGroup, glassGroup, furnitureGroup, roofGroup, labelsGroup;
  let dirLight, ambientLight, hemiLight, pointLights = [];

  let PLOT_W = 25, PLOT_L = 50, TOTAL_FLOORS = 1;
  const WALL_H = 10.0;
  const WALL_TH = 0.65;

  let isRotating = true;
  let isExploded = false;
  let isNight = false;
  let isConstructing = false;
  let labelsVisible = true;
  let initialized = false;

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

  function createRoomLabelSprite(room) {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 200;
    const ctx = canvas.getContext('2d');
    const w = canvas.width, h = canvas.height, pad = 10, radius = 22;

    ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 6;

    const bgGrad = ctx.createLinearGradient(0, 0, 0, h);
    bgGrad.addColorStop(0, 'rgba(15, 23, 42, 0.95)');
    bgGrad.addColorStop(1, 'rgba(2, 6, 23, 0.98)');
    ctx.fillStyle = bgGrad;
    drawRoundRect(ctx, pad, pad, w - pad * 2, h - pad * 2, radius);
    ctx.fill();

    ctx.shadowColor = 'transparent';
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.9)';
    ctx.stroke();

    ctx.fillStyle = '#38bdf8';
    ctx.beginPath();
    ctx.arc(46, 56, 9, 0, Math.PI * 2);
    ctx.fill();

    const fl = room.floor || 0;
    const floorPrefix = TOTAL_FLOORS > 1 ? (fl === 0 ? '[G] ' : fl === 1 ? '[1ST] ' : '[2ND] ') : '';
    const titleText = (floorPrefix + room.name).toUpperCase();
    let fontSize = 34;
    if (titleText.length > 20) fontSize = 28;
    if (titleText.length > 26) fontSize = 24;
    ctx.fillStyle = '#ffffff';
    ctx.font = `bold ${fontSize}px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(titleText, 70, 56);

    ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(32, 104);
    ctx.lineTo(w - 32, 104);
    ctx.stroke();

    ctx.fillStyle = '#38bdf8';
    ctx.font = '700 28px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`${room.width.toFixed(1)}' × ${room.length.toFixed(1)}' (${Math.round(room.area)} sq.ft)`, w / 2, 150);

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
    const aspect = canvas.width / canvas.height;
    const minSpan = Math.min(room.width, room.length);
    const spriteW = Math.min(Math.max(minSpan * 0.75, 4.2), 9.0);
    const spriteH = spriteW / aspect;
    sprite.scale.set(spriteW, spriteH, 1.0);
    return { sprite, spriteW, spriteH };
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

  function buildWallWithCutouts(span, height, th, mat, px, baseY, pz, wallType, doors, windows, glassGrp, glassMat, frameMat, isXAligned, fl) {
    const door = doors ? doors.find(d => d.wall === wallType) : null;
    const win = windows ? windows.find(w => w.wall === wallType) : null;

    if (!door && !win) {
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
      const doff = Math.max(0.1, Math.min(door.offset, span - dw - 0.2));
      const leftSpan = doff;
      const rightSpan = span - (doff + dw);

      if (leftSpan > 0.1) {
        const lGeo = isXAligned ? new THREE.BoxGeometry(leftSpan, height, th) : new THREE.BoxGeometry(th, height, leftSpan);
        const lMesh = new THREE.Mesh(lGeo, mat);
        const lOffset = -span / 2 + leftSpan / 2;
        lMesh.position.set(isXAligned ? px + lOffset : px, baseY + height / 2, isXAligned ? pz : pz + lOffset);
        lMesh.castShadow = true;
        lMesh.userData.floor = fl;
        wallsGroup.add(lMesh);
      }

      const lintelH = height - 7.0;
      const lintelGeo = isXAligned ? new THREE.BoxGeometry(dw, lintelH, th) : new THREE.BoxGeometry(th, lintelH, dw);
      const lintelMesh = new THREE.Mesh(lintelGeo, mat);
      const dOffset = -span / 2 + doff + dw / 2;
      lintelMesh.position.set(isXAligned ? px + dOffset : px, baseY + 7.0 + lintelH / 2, isXAligned ? pz : pz + dOffset);
      lintelMesh.castShadow = true;
      lintelMesh.userData.floor = fl;
      wallsGroup.add(lintelMesh);

      if (rightSpan > 0.1) {
        const rGeo = isXAligned ? new THREE.BoxGeometry(rightSpan, height, th) : new THREE.BoxGeometry(th, height, rightSpan);
        const rMesh = new THREE.Mesh(rGeo, mat);
        const rOffset = span / 2 - rightSpan / 2;
        rMesh.position.set(isXAligned ? px + rOffset : px, baseY + height / 2, isXAligned ? pz : pz + rOffset);
        rMesh.castShadow = true;
        rMesh.userData.floor = fl;
        wallsGroup.add(rMesh);
      }

      const doorLeafGeo = isXAligned ? new THREE.BoxGeometry(dw * 0.95, 6.8, 0.12) : new THREE.BoxGeometry(0.12, 6.8, dw * 0.95);
      const doorLeafMat = new THREE.MeshStandardMaterial({ color: 0x3e2723, roughness: 0.5 });
      const doorLeaf = new THREE.Mesh(doorLeafGeo, doorLeafMat);
      doorLeaf.position.set(isXAligned ? px + dOffset : px, baseY + 3.4, isXAligned ? pz : pz + dOffset);
      doorLeaf.rotation.y = 0.35;
      doorLeaf.userData.floor = fl;
      glassGrp.add(doorLeaf);
    } else if (win) {
      const ww = Math.min(win.width, span * 0.8);
      const woff = Math.max(0.1, Math.min(win.offset, span - ww - 0.2));
      const leftSpan = woff;
      const rightSpan = span - (woff + ww);

      if (leftSpan > 0.1) {
        const lGeo = isXAligned ? new THREE.BoxGeometry(leftSpan, height, th) : new THREE.BoxGeometry(th, height, leftSpan);
        const lMesh = new THREE.Mesh(lGeo, mat);
        const lOffset = -span / 2 + leftSpan / 2;
        lMesh.position.set(isXAligned ? px + lOffset : px, baseY + height / 2, isXAligned ? pz : pz + lOffset);
        lMesh.userData.floor = fl;
        wallsGroup.add(lMesh);
      }

      const sillH = 2.5;
      const sillGeo = isXAligned ? new THREE.BoxGeometry(ww, sillH, th) : new THREE.BoxGeometry(th, sillH, ww);
      const sillMesh = new THREE.Mesh(sillGeo, mat);
      const wOffset = -span / 2 + woff + ww / 2;
      sillMesh.position.set(isXAligned ? px + wOffset : px, baseY + sillH / 2, isXAligned ? pz : pz + wOffset);
      sillMesh.userData.floor = fl;
      wallsGroup.add(sillMesh);

      const lintelH = height - 7.0;
      const lintelGeo = isXAligned ? new THREE.BoxGeometry(ww, lintelH, th) : new THREE.BoxGeometry(th, lintelH, ww);
      const lintelMesh = new THREE.Mesh(lintelGeo, mat);
      lintelMesh.position.set(isXAligned ? px + wOffset : px, baseY + 7.0 + lintelH / 2, isXAligned ? pz : pz + wOffset);
      lintelMesh.userData.floor = fl;
      wallsGroup.add(lintelMesh);

      if (rightSpan > 0.1) {
        const rGeo = isXAligned ? new THREE.BoxGeometry(rightSpan, height, th) : new THREE.BoxGeometry(th, height, rightSpan);
        const rMesh = new THREE.Mesh(rGeo, mat);
        const rOffset = span / 2 - rightSpan / 2;
        rMesh.position.set(isXAligned ? px + rOffset : px, baseY + height / 2, isXAligned ? pz : pz + rOffset);
        rMesh.userData.floor = fl;
        wallsGroup.add(rMesh);
      }

      const glassH = 4.5;
      const gGeo = isXAligned ? new THREE.BoxGeometry(ww, glassH, 0.1) : new THREE.BoxGeometry(0.1, glassH, ww);
      const gMesh = new THREE.Mesh(gGeo, glassMat);
      gMesh.position.set(isXAligned ? px + wOffset : px, baseY + sillH + glassH / 2, isXAligned ? pz : pz + wOffset);
      gMesh.userData.floor = fl;
      glassGrp.add(gMesh);

      const frameGeo = isXAligned ? new THREE.BoxGeometry(ww + 0.1, glassH + 0.1, 0.2) : new THREE.BoxGeometry(0.2, glassH + 0.1, ww + 0.1);
      const frameMesh = new THREE.Mesh(frameGeo, frameMat);
      frameMesh.position.set(isXAligned ? px + wOffset : px, baseY + sillH + glassH / 2, isXAligned ? pz : pz + wOffset);
      frameMesh.userData.floor = fl;
      glassGrp.add(frameMesh);
    }
  }

  function addRoomFurniture(room, rx, baseY, rz, rw, rl, grp, fl) {
    const furnMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.5 });
    const woodMat = new THREE.MeshStandardMaterial({ color: 0x3f2e24, roughness: 0.4 });
    const fabricMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.7 });

    if (room.type === 'porch') {
      if (baseY > 0.5) {
        const terraceGroup = new THREE.Group();
        const tab = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 1.2, 16), new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.5 }));
        tab.position.y = 0.6;
        terraceGroup.add(tab);
        const chairGeo = new THREE.BoxGeometry(1.8, 1.4, 1.8);
        const c1 = new THREE.Mesh(chairGeo, furnMat); c1.position.set(-2.6, 0.7, 0);
        const c2 = new THREE.Mesh(chairGeo, furnMat); c2.position.set(2.6, 0.7, 0);
        terraceGroup.add(c1, c2);
        terraceGroup.position.set(rx, baseY, rz);
        terraceGroup.userData.floor = fl;
        grp.add(terraceGroup);
      } else {
        const carGroup = new THREE.Group();
        const carW = Math.min(rw * 0.46, 6.2);
        const carL = Math.min(rl * 0.72, 13.5);
        const chassis = new THREE.Mesh(new THREE.BoxGeometry(carW, 1.3, carL), new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.8, roughness: 0.25 }));
        chassis.position.y = 0.9;
        carGroup.add(chassis);
        const cabin = new THREE.Mesh(new THREE.BoxGeometry(carW * 0.85, 1.2, carL * 0.55), new THREE.MeshPhysicalMaterial({ color: 0x09090b, roughness: 0.1, opacity: 0.6, transparent: true }));
        cabin.position.set(0, 2.1, -carL * 0.05);
        carGroup.add(cabin);
        const wheelGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.4, 16);
        const wheelMat = new THREE.MeshStandardMaterial({ color: 0x09090b, roughness: 0.8 });
        [[-carW / 2, 0.55, carL * 0.3], [carW / 2, 0.55, carL * 0.3], [-carW / 2, 0.55, -carL * 0.3], [carW / 2, 0.55, -carL * 0.3]].forEach(pos => {
          const w = new THREE.Mesh(wheelGeo, wheelMat);
          w.rotation.z = Math.PI / 2;
          w.position.set(...pos);
          carGroup.add(w);
        });
        carGroup.position.set(rx, baseY, rz);
        carGroup.userData.floor = fl;
        grp.add(carGroup);
      }
    } else if (room.type === 'stairs') {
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
    } else if (room.type === 'master_bed' || room.type === 'bedroom') {
      const bedGroup = new THREE.Group();
      const bedW = Math.min(rw * 0.45, 6.4);
      const bedL = Math.min(rl * 0.5, 6.8);
      const baseMesh = new THREE.Mesh(new THREE.BoxGeometry(bedW, 0.7, bedL), woodMat); baseMesh.position.y = 0.35;
      const mattMesh = new THREE.Mesh(new THREE.BoxGeometry(bedW * 0.94, 0.6, bedL * 0.94), fabricMat); mattMesh.position.y = 0.9;
      const headMesh = new THREE.Mesh(new THREE.BoxGeometry(bedW + 0.4, 2.4, 0.4), woodMat); headMesh.position.set(0, 1.4, -bedL / 2);
      const standGeo = new THREE.BoxGeometry(1.5, 0.9, 1.5);
      const sL = new THREE.Mesh(standGeo, woodMat); sL.position.set(-bedW / 2 - 0.9, 0.45, -bedL / 2 + 0.8);
      const sR = new THREE.Mesh(standGeo, woodMat); sR.position.set(bedW / 2 + 0.9, 0.45, -bedL / 2 + 0.8);
      bedGroup.add(baseMesh, mattMesh, headMesh, sL, sR);
      bedGroup.position.set(rx, baseY, rz - rl * 0.1);
      bedGroup.userData.floor = fl;
      grp.add(bedGroup);
    } else if (room.type === 'drawing') {
      const salonGroup = new THREE.Group();
      const sofa = new THREE.Mesh(new THREE.BoxGeometry(Math.min(rw * 0.6, 7.5), 1.5, 2.5), furnMat);
      sofa.position.set(0, 0.75, -rl * 0.2);
      const table = new THREE.Mesh(new THREE.BoxGeometry(3.5, 0.7, 2.0), new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.2 }));
      table.position.set(0, 0.35, 0);
      salonGroup.add(sofa, table);
      salonGroup.position.set(rx, baseY, rz);
      salonGroup.userData.floor = fl;
      grp.add(salonGroup);
    } else if (room.type === 'lounge') {
      const loungeGroup = new THREE.Group();
      const s1 = new THREE.Mesh(new THREE.BoxGeometry(rw * 0.45, 1.5, 2.5), furnMat); s1.position.set(0, 0.75, rl * 0.15);
      const s2 = new THREE.Mesh(new THREE.BoxGeometry(2.5, 1.5, rl * 0.35), furnMat); s2.position.set(-rw * 0.22 + 1.25, 0.75, -rl * 0.05);
      const tv = new THREE.Mesh(new THREE.BoxGeometry(rw * 0.4, 1.0, 1.2), woodMat); tv.position.set(0, 0.5, -rl * 0.38);
      loungeGroup.add(s1, s2, tv);
      loungeGroup.position.set(rx, baseY, rz);
      loungeGroup.userData.floor = fl;
      grp.add(loungeGroup);
    } else if (room.type === 'kitchen') {
      const kitGroup = new THREE.Group();
      const cMat = new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.3 });
      const c1 = new THREE.Mesh(new THREE.BoxGeometry(rw - 0.8, 2.8, 2.0), cMat); c1.position.set(0, 1.4, rl / 2 - 1.2);
      const c2 = new THREE.Mesh(new THREE.BoxGeometry(2.0, 2.8, rl - 0.8), cMat); c2.position.set(rw / 2 - 1.2, 1.4, 0);
      kitGroup.add(c1, c2);
      kitGroup.position.set(rx, baseY, rz);
      kitGroup.userData.floor = fl;
      grp.add(kitGroup);
    } else if (room.type === 'lawn') {
      const lawnGroup = new THREE.Group();
      const plantMat = new THREE.MeshStandardMaterial({ color: 0x14532d, roughness: 0.8 });
      const potMat = new THREE.MeshStandardMaterial({ color: 0x3f3f46, roughness: 0.5 });
      for (let i = -1; i <= 1; i += 2) {
        const pot = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.2, 1.4), potMat);
        pot.position.set(i * (rw / 2 - 1.5), 0.6, rl / 2 - 1.5);
        const shrub = new THREE.Mesh(new THREE.SphereGeometry(1.0, 12, 12), plantMat);
        shrub.position.set(i * (rw / 2 - 1.5), 1.8, rl / 2 - 1.5);
        lawnGroup.add(pot, shrub);
      }
      lawnGroup.position.set(rx, baseY, rz);
      lawnGroup.userData.floor = fl;
      grp.add(lawnGroup);
    }
  }

  function clearScene() {
    if (!scene) return;
    if (global.TWEEN && global.TWEEN.removeAll) global.TWEEN.removeAll();
    while (scene.children.length > 0) {
      scene.remove(scene.children[0]);
    }
    pointLights = [];
    isExploded = false;
    isConstructing = false;
    const explodeBtn = document.getElementById('btn-explode');
    if (explodeBtn) explodeBtn.classList.remove('active');
  }

  function initRendererOnce() {
    if (initialized) return;
    const container = document.getElementById('three-canvas-container');
    const width = container.clientWidth || 800;
    const height = container.clientHeight || 580;

    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x09090b);
    scene.fog = new THREE.FogExp2(0x09090b, 0.0028);

    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1400);

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 1.0;
    controls.maxPolarAngle = Math.PI / 2 - 0.02;
    controls.minDistance = 10;
    controls.maxDistance = 450;

    function onResize() {
      const w = container.clientWidth || 800;
      const h = container.clientHeight || 580;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    }
    window.addEventListener('resize', onResize);
    if (window.ResizeObserver) new ResizeObserver(onResize).observe(container);

    function animate(time) {
      animFrameId = requestAnimationFrame(animate);
      global.TWEEN.update(time);
      controls.update();
      renderer.render(scene, camera);
    }
    animate();
    initialized = true;
  }

  function loadLayout(layout) {
    if (typeof THREE === 'undefined') return;
    initRendererOnce();
    clearScene();

    PLOT_W = layout.plot_width;
    PLOT_L = layout.plot_length;
    TOTAL_FLOORS = layout.floors_count || 1;
    const bldgH = TOTAL_FLOORS * WALL_H;

    // Update Spec Badge
    const specTitle = document.getElementById('spec-title');
    const specDetail = document.getElementById('spec-detail');
    if (specTitle) specTitle.innerText = `PLOTX AI — ${layout.title}`;
    if (specDetail) {
      specDetail.innerText = `PLOT: ${PLOT_W.toFixed(0)}' × ${PLOT_L.toFixed(0)}' (${Math.round(layout.total_area_sqft)} SQ.FT) | BUILT: ${Math.round(layout.covered_area_sqft)} SQ.FT (${layout.ground_coverage_pct.toFixed(1)}%)`;
    }

    camera.position.set(PLOT_W * 1.45, Math.max(bldgH * 1.8, 32), PLOT_L * 1.45);
    controls.target.set(0, bldgH * 0.42, 0);

    // Lighting
    ambientLight = new THREE.AmbientLight(0xffffff, isNight ? 0.25 : 0.65);
    if (isNight) ambientLight.color.setHex(0x1e293b);
    scene.add(ambientLight);

    dirLight = new THREE.DirectionalLight(0xfffaf0, isNight ? 0.2 : 1.35);
    dirLight.position.set(PLOT_W * 1.4, WALL_H * 5.0, PLOT_L * 1.4);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    dirLight.shadow.bias = -0.0004;
    scene.add(dirLight);

    hemiLight = new THREE.HemisphereLight(0xffffff, 0x18181b, isNight ? 0.15 : 0.4);
    hemiLight.position.set(0, 50, 0);
    scene.add(hemiLight);

    // Ground Grid
    const grid = new THREE.GridHelper(Math.max(PLOT_W, PLOT_L) * 3.5, 35, 0x3f3f46, 0x18181b);
    grid.position.y = -0.01;
    scene.add(grid);

    groundGroup = new THREE.Group();
    wallsGroup = new THREE.Group();
    glassGroup = new THREE.Group();
    furnitureGroup = new THREE.Group();
    roofGroup = new THREE.Group();
    labelsGroup = new THREE.Group();
    labelsGroup.visible = labelsVisible;

    const wallMat = new THREE.MeshStandardMaterial({ color: 0xf4f4f5, roughness: 0.35, metalness: 0.05 });
    const innerWallMat = new THREE.MeshStandardMaterial({ color: 0xe4e4e7, roughness: 0.45 });
    const baseMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.5 });
    const lawnMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.85 });
    const porchMat = new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.45 });
    const livingMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.3 });
    const bedMat = new THREE.MeshStandardMaterial({ color: 0x292524, roughness: 0.4 });
    const tileMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.35 });
    const otsMat = new THREE.MeshStandardMaterial({ color: 0x1c1917, roughness: 0.9 });
    const glassMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, roughness: 0.08, reflectivity: 0.85 });
    const frameMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.3 });

    // Foundation Plinth
    foundationMesh = new THREE.Mesh(new THREE.BoxGeometry(PLOT_W + 0.4, 0.6, PLOT_L + 0.4), baseMat);
    foundationMesh.position.set(0, -0.3, 0);
    foundationMesh.receiveShadow = true;
    foundationMesh.userData.floor = 0;
    groundGroup.add(foundationMesh);

    // Rooms
    layout.rooms.forEach(raw => {
      const fl = raw.floor_level || 0;
      const baseY = fl * WALL_H;
      const rx = raw.x + raw.width / 2 - PLOT_W / 2;
      const rz = PLOT_L / 2 - (raw.y + raw.height / 2);
      const rw = raw.width;
      const rl = raw.height;
      const r = {
        name: raw.custom_label || raw.name,
        type: String(raw.room_type).toLowerCase(),
        width: rw,
        length: rl,
        area: rw * rl,
        floor: fl,
        doors: raw.doors || [],
        windows: raw.windows || []
      };

      let fMat = livingMat;
      if (r.type === 'lawn') fMat = lawnMat;
      else if (r.type === 'porch') fMat = porchMat;
      else if (r.type === 'master_bed' || r.type === 'bedroom') fMat = bedMat;
      else if (r.type === 'kitchen' || r.type === 'bath') fMat = tileMat;
      else if (r.type === 'ots') fMat = otsMat;

      if (fl > 0) {
        const slabMesh = new THREE.Mesh(new THREE.BoxGeometry(rw, 0.4, rl), baseMat);
        slabMesh.position.set(rx, baseY - 0.2, rz);
        slabMesh.receiveShadow = true;
        slabMesh.userData.floor = fl;
        groundGroup.add(slabMesh);
      }

      const fMesh = new THREE.Mesh(new THREE.BoxGeometry(rw - 0.05, 0.2, rl - 0.05), fMat);
      fMesh.position.set(rx, baseY + 0.1, rz);
      fMesh.receiveShadow = true;
      fMesh.userData.floor = fl;
      groundGroup.add(fMesh);

      if (r.type !== 'lawn' && r.type !== 'ots') {
        const pl = new THREE.PointLight(0xfff7ed, isNight ? 1.6 : 0.35, Math.max(rw, rl) * 1.6);
        pl.position.set(rx, baseY + WALL_H * 0.75, rz);
        scene.add(pl);
        pointLights.push(pl);

        if (r.type === 'porch') {
          if (fl === 0) {
            const colW = 1.0;
            wallsGroup.add(
              createWall(colW, WALL_H, colW, wallMat, rx - rw / 2 + colW / 2, baseY, rz + rl / 2 - colW / 2, fl),
              createWall(colW, WALL_H, colW, wallMat, rx + rw / 2 - colW / 2, baseY, rz + rl / 2 - colW / 2, fl),
              createWall(rw, 1.8, colW, wallMat, rx, baseY + WALL_H - 1.8, rz + rl / 2 - colW / 2, fl)
            );
          } else {
            const railH = 3.2;
            const gF = new THREE.Mesh(new THREE.BoxGeometry(rw, railH, 0.1), glassMat);
            gF.position.set(rx, baseY + railH / 2, rz + rl / 2 - 0.05); gF.userData.floor = fl;
            const capF = new THREE.Mesh(new THREE.BoxGeometry(rw, 0.15, 0.25), frameMat);
            capF.position.set(rx, baseY + railH, rz + rl / 2 - 0.05); capF.userData.floor = fl;
            const gL = new THREE.Mesh(new THREE.BoxGeometry(0.1, railH, rl), glassMat);
            gL.position.set(rx - rw / 2 + 0.05, baseY + railH / 2, rz); gL.userData.floor = fl;
            const gR = new THREE.Mesh(new THREE.BoxGeometry(0.1, railH, rl), glassMat);
            gR.position.set(rx + rw / 2 - 0.05, baseY + railH / 2, rz); gR.userData.floor = fl;
            glassGroup.add(gF, gL, gR);
            wallsGroup.add(capF);
          }
        } else {
          buildWallWithCutouts(rw, WALL_H, WALL_TH, innerWallMat, rx, baseY, rz + rl / 2 - WALL_TH / 2, 'bottom', r.doors, r.windows, glassGroup, glassMat, frameMat, true, fl);
          buildWallWithCutouts(rw, WALL_H, WALL_TH, innerWallMat, rx, baseY, rz - rl / 2 + WALL_TH / 2, 'top', r.doors, r.windows, glassGroup, glassMat, frameMat, true, fl);
          buildWallWithCutouts(rl, WALL_H, WALL_TH, innerWallMat, rx - rw / 2 + WALL_TH / 2, baseY, rz, 'left', r.doors, r.windows, glassGroup, glassMat, frameMat, false, fl);
          buildWallWithCutouts(rl, WALL_H, WALL_TH, innerWallMat, rx + rw / 2 - WALL_TH / 2, baseY, rz, 'right', r.doors, r.windows, glassGroup, glassMat, frameMat, false, fl);
        }
      }

      addRoomFurniture(r, rx, baseY, rz, rw, rl, furnitureGroup, fl);

      // 3D Billboard Dimension Label
      const { sprite, spriteH } = createRoomLabelSprite(r);
      const labelY = baseY + 5.2;
      sprite.position.set(rx, labelY, rz);
      sprite.userData.floor = fl;
      labelsGroup.add(sprite);

      const pinGeo = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(rx, baseY + 0.15, rz),
        new THREE.Vector3(rx, labelY - spriteH * 0.45, rz)
      ]);
      const pinLine = new THREE.Line(pinGeo, new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.65 }));
      pinLine.userData.floor = fl;
      labelsGroup.add(pinLine);

      const ringMesh = new THREE.Mesh(
        new THREE.RingGeometry(0.35, 0.65, 24),
        new THREE.MeshBasicMaterial({ color: 0x38bdf8, side: THREE.DoubleSide, transparent: true, opacity: 0.7 })
      );
      ringMesh.rotation.x = -Math.PI / 2;
      ringMesh.position.set(rx, baseY + 0.22, rz);
      ringMesh.userData.floor = fl;
      labelsGroup.add(ringMesh);

      // Roof Slab over top floor covered rooms
      if (fl === TOTAL_FLOORS - 1 && r.type !== 'lawn' && r.type !== 'ots') {
        const roofMesh = new THREE.Mesh(
          new THREE.BoxGeometry(rw + 0.1, 0.32, rl + 0.1),
          new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.22, roughness: 0.1 })
        );
        roofMesh.position.set(rx, TOTAL_FLOORS * WALL_H + 0.18, rz);
        roofMesh.castShadow = true;
        roofGroup.add(roofMesh);
      }
    });

    scene.add(groundGroup, wallsGroup, glassGroup, furnitureGroup, roofGroup, labelsGroup);
    startConstructionSequence();
  }

  function startConstructionSequence() {
    if (!foundationMesh || isConstructing) return;
    isConstructing = true;
    const hudStatus = document.getElementById('hud-status');
    const hudFill = document.getElementById('hud-fill');

    foundationMesh.scale.set(0.01, 1, 0.01);
    groundGroup.scale.set(0.01, 1, 0.01);
    wallsGroup.scale.set(1, 0.001, 1);
    glassGroup.scale.set(0.001, 0.001, 0.001);
    furnitureGroup.scale.set(0.001, 0.001, 0.001);
    labelsGroup.scale.set(0.001, 0.001, 0.001);
    roofGroup.position.set(0, TOTAL_FLOORS * WALL_H * 2.5, 0);
    roofGroup.visible = false;

    if (hudStatus) hudStatus.innerText = 'PHASE 1: CASTING REINFORCED FOUNDATION (0%)';
    if (hudFill) hudFill.style.width = '0%';

    new global.TWEEN.Tween(foundationMesh.scale)
      .to({ x: 1, y: 1, z: 1 }, 700)
      .easing(global.TWEEN.Easing.Cubic.Out)
      .onUpdate(() => {
        groundGroup.scale.x = foundationMesh.scale.x;
        groundGroup.scale.z = foundationMesh.scale.z;
        const pct = Math.round(foundationMesh.scale.x * 25);
        if (hudFill) hudFill.style.width = pct + '%';
        if (hudStatus) hudStatus.innerText = `PHASE 1: CASTING REINFORCED FOUNDATION (${pct}%)`;
      })
      .onComplete(() => {
        new global.TWEEN.Tween(wallsGroup.scale)
          .to({ y: 1 }, 1100)
          .easing(global.TWEEN.Easing.Cubic.Out)
          .onUpdate(() => {
            const pct = Math.round(25 + wallsGroup.scale.y * 40);
            if (hudFill) hudFill.style.width = pct + '%';
            if (hudStatus) hudStatus.innerText = `PHASE 2: ERECTING MULTI-STOREY STRUCTURE (${pct}%)`;
          })
          .onComplete(() => {
            new global.TWEEN.Tween(glassGroup.scale).to({ x: 1, y: 1, z: 1 }, 500).easing(global.TWEEN.Easing.Quadratic.Out).start();
            new global.TWEEN.Tween(furnitureGroup.scale)
              .to({ x: 1, y: 1, z: 1 }, 500)
              .easing(global.TWEEN.Easing.Quadratic.Out)
              .onUpdate(() => {
                const pct = Math.round(65 + glassGroup.scale.x * 20);
                if (hudFill) hudFill.style.width = pct + '%';
                if (hudStatus) hudStatus.innerText = `PHASE 3: INSTALLING GLAZING & INTERIORS (${pct}%)`;
              })
              .onComplete(() => {
                roofGroup.visible = true;
                new global.TWEEN.Tween(labelsGroup.scale).to({ x: 1, y: 1, z: 1 }, 600).easing(global.TWEEN.Easing.Cubic.Out).start();
                new global.TWEEN.Tween(roofGroup.position)
                  .to({ y: 0 }, 800)
                  .easing(global.TWEEN.Easing.Bounce.Out)
                  .onUpdate(() => {
                    const progress = 1 - roofGroup.position.y / (TOTAL_FLOORS * WALL_H * 2.5);
                    const pct = Math.min(Math.round(85 + progress * 15), 100);
                    if (hudFill) hudFill.style.width = pct + '%';
                    if (hudStatus) hudStatus.innerText = `PHASE 4: LOWERING ARCHITECTURAL ROOF SLAB (${pct}%)`;
                  })
                  .onComplete(() => {
                    if (hudFill) hudFill.style.width = '100%';
                    if (hudStatus) hudStatus.innerText = 'STRUCTURE 100% COMPLETE & CODE COMPLIANT';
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

  function animateCamera(x, y, z) {
    if (!camera) return;
    new global.TWEEN.Tween(camera.position).to({ x, y, z }, 800).easing(global.TWEEN.Easing.Cubic.InOut).start();
  }

  global.PlotXViewer3D = {
    loadLayout,
    reconstruct: startConstructionSequence,
    toggleRotate() {
      isRotating = !isRotating;
      if (controls) controls.autoRotate = isRotating;
      return isRotating;
    },
    toggleExplode() {
      isExploded = !isExploded;
      const floorLift = 14.0;
      [groundGroup, wallsGroup, glassGroup, furnitureGroup, labelsGroup].forEach(grp => {
        if (!grp) return;
        grp.traverse(child => {
          if (child.userData && child.userData.floor !== undefined) {
            const fl = child.userData.floor;
            if (child.userData.origY === undefined) child.userData.origY = child.position.y;
            const targetY = isExploded ? child.userData.origY + fl * floorLift : child.userData.origY;
            new global.TWEEN.Tween(child.position).to({ y: targetY }, 700).easing(global.TWEEN.Easing.Cubic.Out).start();
          }
        });
      });
      if (roofGroup) {
        new global.TWEEN.Tween(roofGroup.position)
          .to({ y: isExploded ? TOTAL_FLOORS * floorLift + 10.0 : 0 }, 700)
          .easing(global.TWEEN.Easing.Cubic.Out)
          .start();
      }
      return isExploded;
    },
    toggleLabels() {
      labelsVisible = !labelsVisible;
      if (labelsGroup) labelsGroup.visible = labelsVisible;
      return labelsVisible;
    },
    toggleLighting() {
      isNight = !isNight;
      if (ambientLight && dirLight && hemiLight) {
        if (isNight) {
          ambientLight.color.setHex(0x1e293b);
          ambientLight.intensity = 0.25;
          dirLight.intensity = 0.2;
          hemiLight.intensity = 0.15;
          pointLights.forEach(p => (p.intensity = 1.6));
        } else {
          ambientLight.color.setHex(0xffffff);
          ambientLight.intensity = 0.65;
          dirLight.intensity = 1.35;
          hemiLight.intensity = 0.4;
          pointLights.forEach(p => (p.intensity = 0.35));
        }
      }
      return isNight;
    },
    camIso() { animateCamera(PLOT_W * 1.45, Math.max(TOTAL_FLOORS * WALL_H * 1.8, 32), PLOT_L * 1.45); },
    camTop() { animateCamera(0, Math.max(PLOT_W, PLOT_L) * 2.5, 0.01); },
    camFront() { animateCamera(0, TOTAL_FLOORS * WALL_H * 0.7, PLOT_L * 1.7); },
    camRear() { animateCamera(0, TOTAL_FLOORS * WALL_H * 0.7, -PLOT_L * 1.7); }
  };
})(window);
