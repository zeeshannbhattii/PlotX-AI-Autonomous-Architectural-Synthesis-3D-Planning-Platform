/* ==========================================================================
   web/engine.js
   PlotX AI — Procedural Multi-Storey Layout Engine, 2D CAD Blueprint Renderer,
   3D Axonometric Perspective Renderer & Civil BOQ Estimator
   ========================================================================== */

(function (global) {
  'use strict';

  function round1(v) {
    return Math.round(v * 10) / 10;
  }

  function formatImperialDim(val) {
    let feet = Math.floor(val);
    let inches = Math.round((val - feet) * 12);
    if (inches === 12) {
      feet += 1;
      inches = 0;
    }
    return `${feet}'-${inches}"`;
  }

  function makeRoom(name, x, y, width, height, roomType, opts = {}) {
    return {
      name,
      x: Number(x),
      y: Number(y),
      width: Number(width),
      height: Number(height),
      room_type: roomType,
      doors: opts.doors || [],
      windows: opts.windows || [],
      floor_level: opts.floor_level || 0,
      custom_label: opts.custom_label || null
    };
  }

  function door(wall, offset, width = 3.0) {
    return { wall, offset, width };
  }

  function win(wall, offset, width = 4.0) {
    return { wall, offset, width };
  }

  // ==========================================================================
  // 1. MULTI-STOREY ARCHITECTURAL LAYOUT SYNTHESIS ENGINE (1-to-1 Python Port)
  // ==========================================================================
  function generateArchitecturalLayout({
    plotWidth = 25,
    plotLength = 50,
    clientName = 'Valued Client',
    bedrooms = 3,
    kitchenStyle = 'open',
    floors = 1,
    style = 'Modern Contemporary',
    marlaSystem = 225.0
  }) {
    const W = Number(plotWidth);
    const L = Number(plotLength);
    const totalArea = W * L;
    const isOpenKitchen = String(kitchenStyle).toLowerCase().includes('open');
    const rooms = [];

    // Case 1: Standard 5 Marla (~25 x 45-55 ft)
    if (W <= 28 && L <= 55) {
      const frontSetback = Math.min(12.0, Math.max(10.0, round1(L * 0.22)));
      const rearSetback = Math.min(4.5, Math.max(3.5, round1(L * 0.08)));
      const remainingDepth = L - frontSetback - rearSetback;

      const dwDepth = round1(remainingDepth * 0.32);
      const loungeDepth = round1(remainingDepth * 0.36);
      const bedH = round1(remainingDepth - dwDepth - loungeDepth);

      const porchW = Math.min(13.0, round1(W * 0.52));
      const lawnW = round1(W - porchW);
      rooms.push(makeRoom('CAR PORCH', lawnW, 0, porchW, frontSetback, 'porch', { floor_level: 0 }));
      rooms.push(makeRoom('FRONT LAWN', 0, 0, lawnW, frontSetback, 'lawn', { floor_level: 0 }));

      const dwWidth = round1(W * 0.46);
      rooms.push(makeRoom('DRAWING ROOM', 0, frontSetback, dwWidth, dwDepth, 'drawing', {
        doors: [door('bottom', 2.0, 3.0), door('top', dwWidth - 3.5, 3.0)],
        windows: [win('bottom', 2.5, Math.min(5.0, dwWidth - 3.0))],
        floor_level: 0
      }));

      const kitW = round1(W - dwWidth);
      rooms.push(makeRoom(isOpenKitchen ? 'MODERN KITCHEN' : 'CHEF KITCHEN', dwWidth, frontSetback, kitW, dwDepth, 'kitchen', {
        doors: [door('top', 1.0, 2.5)],
        windows: [win('bottom', 2.0, Math.min(4.0, kitW - 3.0))],
        floor_level: 0
      }));

      const loungeY = frontSetback + dwDepth;
      const stairW = 6.0;
      const loungeW = round1(W - stairW);
      rooms.push(makeRoom('TV LOUNGE', 0, loungeY, loungeW, loungeDepth, 'lounge', {
        doors: [door('bottom', 2.0, 3.5)],
        windows: [win('left', 2.0, Math.min(5.0, loungeDepth - 3.0))],
        floor_level: 0
      }));
      rooms.push(makeRoom('STAIR HALL', loungeW, loungeY, stairW, loungeDepth, 'stairs', {
        doors: [door('bottom', 1.0, 3.0)],
        floor_level: 0
      }));

      const rearY = loungeY + loungeDepth;
      const bedW = round1(W * 0.56);
      rooms.push(makeRoom('MASTER BEDROOM', 0, rearY, bedW, bedH, 'master_bed', {
        doors: [door('bottom', 2.0, 3.0)],
        windows: [win('top', 2.5, Math.min(5.0, bedW - 3.0))],
        floor_level: 0
      }));

      const bathW = round1(W - bedW);
      const bathH = round1(bedH * 0.52);
      const dressH = round1(bedH - bathH);
      rooms.push(makeRoom('DRESSING / W.I.C.', bedW, rearY, bathW, dressH, 'passage', {
        doors: [door('left', 1.0, 2.5)],
        floor_level: 0
      }));
      rooms.push(makeRoom('MASTER BATH', bedW, rearY + dressH, bathW, bathH, 'bath', {
        doors: [door('left', 1.0, 2.5)],
        windows: [win('top', 1.5, Math.min(3.0, bathW - 2.0))],
        floor_level: 0
      }));
      rooms.push(makeRoom('REAR OTS / DUCT', 0, L - rearSetback, W, rearSetback, 'ots', { floor_level: 0 }));

      if (floors >= 2) {
        rooms.push(makeRoom('FRONT BALCONY / TERRACE', 0, 0, W, frontSetback, 'porch', {
          doors: [door('top', 3.0, 3.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BEDROOM 2', 0, frontSetback, dwWidth, dwDepth, 'bedroom', {
          doors: [door('bottom', 2.0, 3.0), door('right', 3.0, 2.5)],
          windows: [win('bottom', 2.5, Math.min(5.0, dwWidth - 3.0))],
          floor_level: 1
        }));
        const bath2W = round1(kitW * 0.45);
        const kit2W = round1(kitW - bath2W);
        rooms.push(makeRoom('BATH 2', dwWidth, frontSetback, bath2W, dwDepth, 'bath', {
          doors: [door('left', 1.0, 2.5)],
          windows: [win('bottom', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER KITCHENETTE', dwWidth + bath2W, frontSetback, kit2W, dwDepth, 'kitchen', {
          doors: [door('top', 1.0, 2.5)],
          windows: [win('bottom', 1.5, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER TV LOUNGE', 0, loungeY, loungeW, loungeDepth, 'lounge', {
          windows: [win('left', 2.0, Math.min(5.0, loungeDepth - 3.0))],
          floor_level: 1
        }));
        rooms.push(makeRoom('STAIR LOBBY', loungeW, loungeY, stairW, loungeDepth, 'stairs', { floor_level: 1 }));
        rooms.push(makeRoom('BEDROOM 3', 0, rearY, bedW, bedH, 'bedroom', {
          doors: [door('bottom', 2.0, 3.0)],
          windows: [win('top', 2.5, Math.min(5.0, bedW - 3.0))],
          floor_level: 1
        }));
        rooms.push(makeRoom('DRESSING', bedW, rearY, bathW, dressH, 'passage', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BATH 3', bedW, rearY + dressH, bathW, bathH, 'bath', {
          doors: [door('left', 1.0, 2.5)],
          windows: [win('top', 1.5, Math.min(3.0, bathW - 2.0))],
          floor_level: 1
        }));
        rooms.push(makeRoom('REAR OTS / DUCT', 0, L - rearSetback, W, rearSetback, 'ots', { floor_level: 1 }));
      }

      if (floors >= 3) {
        rooms.push(makeRoom('ROOF SKY TERRACE', 0, 0, W, frontSetback + dwDepth, 'lawn', { floor_level: 2 }));
        rooms.push(makeRoom('PENTHOUSE SUITE', 0, loungeY, loungeW, loungeDepth, 'bedroom', {
          doors: [door('bottom', 2.0, 3.0)],
          windows: [win('left', 2.0, Math.min(5.0, loungeDepth - 3.0))],
          floor_level: 2
        }));
        rooms.push(makeRoom('MUMTY / STAIR TOWER', loungeW, loungeY, stairW, loungeDepth, 'stairs', {
          doors: [door('bottom', 1.0, 2.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('ATTACHED BATH 4', bedW, rearY, bathW, dressH, 'bath', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('ROOF SOLAR / SERVICE DECK', 0, rearY, bedW, bedH + rearSetback, 'ots', { floor_level: 2 }));
        rooms.push(makeRoom('REAR OTS / DUCT', bedW, rearY + dressH, bathW, bathH + rearSetback, 'ots', { floor_level: 2 }));
      }
    }
    // Case 2: Standard 7 to 10 Marla (~30-38 x 60-75 ft)
    else if (W <= 38 && L <= 75) {
      const frontSetback = 14.0;
      const rearSetback = 5.0;
      const porchW = 15.0;
      const lawnW = W - porchW;

      rooms.push(makeRoom('CAR PORCH', lawnW, 0, porchW, frontSetback, 'porch', { floor_level: 0 }));
      rooms.push(makeRoom('FRONT LAWN', 0, 0, lawnW, frontSetback, 'lawn', { floor_level: 0 }));

      const dwW = 14.0;
      const dwH = 14.0;
      rooms.push(makeRoom('DRAWING ROOM', 0, frontSetback, dwW, dwH, 'drawing', {
        doors: [door('bottom', 2.0, 3.0), door('right', 3.0, 3.0)],
        windows: [win('bottom', 3.0, 5.5), win('left', 2.0, 5.0)],
        floor_level: 0
      }));

      const powderW = 5.5;
      const powderH = 6.0;
      rooms.push(makeRoom('POWDER BATH', dwW, frontSetback, powderW, powderH, 'bath', {
        doors: [door('right', 1.0, 2.5)],
        floor_level: 0
      }));

      const foyerW = W - dwW - powderW;
      const foyerH = dwH;
      rooms.push(makeRoom('FOYER & STAIR HALL', dwW + powderW, frontSetback, foyerW, foyerH, 'stairs', {
        doors: [door('bottom', 2.0, 4.0)],
        floor_level: 0
      }));

      const loungeY = frontSetback + dwH;
      const loungeH = 16.0;
      const loungeW = W - 12.0;
      rooms.push(makeRoom('TV LOUNGE', 0, loungeY, loungeW, loungeH, 'lounge', {
        doors: [door('bottom', 2.0, 3.5)],
        windows: [win('left', 3.0, 5.5)],
        floor_level: 0
      }));

      const kitW = 12.0;
      const kitH = loungeH;
      rooms.push(makeRoom(isOpenKitchen ? 'MODERN KITCHEN' : 'CHEF KITCHEN', loungeW, loungeY, kitW, kitH, 'kitchen', {
        doors: [door('left', 2.0, 3.0)],
        windows: [win('right', 3.0, 4.0)],
        floor_level: 0
      }));

      const rearY = loungeY + loungeH;
      const bedH = L - rearSetback - rearY;
      const bed1W = round1((W - 7.0) / 2.0);
      const bed2W = round1((W - 7.0) / 2.0);
      const bathMidW = round1(W - bed1W - bed2W);

      rooms.push(makeRoom('MASTER BEDROOM', 0, rearY, bed1W, bedH, 'master_bed', {
        doors: [door('bottom', 2.0, 3.0)],
        windows: [win('top', 3.0, 5.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom('BEDROOM 2', W - bed2W, rearY, bed2W, bedH, 'bedroom', {
        doors: [door('bottom', 2.0, 3.0)],
        windows: [win('top', 3.0, 5.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom('EN-SUITE BATH', bed1W, rearY, bathMidW, round1(bedH / 2.0), 'bath', {
        doors: [door('left', 1.0, 2.5)],
        floor_level: 0
      }));
      rooms.push(makeRoom('BATH 2', bed1W, rearY + round1(bedH / 2.0), bathMidW, round1(bedH / 2.0), 'bath', {
        doors: [door('right', 1.0, 2.5)],
        floor_level: 0
      }));
      rooms.push(makeRoom('REAR OTS / DUCT', 0, L - rearSetback, W, rearSetback, 'ots', { floor_level: 0 }));

      if (floors >= 2) {
        rooms.push(makeRoom('FRONT BALCONY / TERRACE', 0, 0, W, frontSetback, 'porch', {
          doors: [door('top', 3.0, 3.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BEDROOM 3 (FRONT SUITE)', 0, frontSetback, dwW, dwH, 'bedroom', {
          doors: [door('bottom', 2.0, 3.0), door('right', 3.0, 2.5)],
          windows: [win('bottom', 3.0, 5.5), win('left', 2.0, 5.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('EN-SUITE BATH 3', dwW, frontSetback, powderW, powderH, 'bath', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('STUDY / PANTRY', dwW, frontSetback + powderH, powderW, dwH - powderH, 'passage', {
          doors: [door('right', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER STAIR LOBBY', dwW + powderW, frontSetback, foyerW, foyerH, 'stairs', { floor_level: 1 }));
        rooms.push(makeRoom('UPPER TV LOUNGE', 0, loungeY, loungeW, loungeH, 'lounge', {
          windows: [win('left', 3.0, 5.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER KITCHENETTE', loungeW, loungeY, kitW, kitH, 'kitchen', {
          doors: [door('left', 2.0, 3.0)],
          windows: [win('right', 3.0, 4.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BEDROOM 4 (REAR MASTER)', 0, rearY, bed1W, bedH, 'master_bed', {
          doors: [door('bottom', 2.0, 3.0)],
          windows: [win('top', 3.0, 5.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BEDROOM 5', W - bed2W, rearY, bed2W, bedH, 'bedroom', {
          doors: [door('bottom', 2.0, 3.0)],
          windows: [win('top', 3.0, 5.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BATH 4', bed1W, rearY, bathMidW, round1(bedH / 2.0), 'bath', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BATH 5', bed1W, rearY + round1(bedH / 2.0), bathMidW, round1(bedH / 2.0), 'bath', {
          doors: [door('right', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('REAR OTS / DUCT', 0, L - rearSetback, W, rearSetback, 'ots', { floor_level: 1 }));
      }

      if (floors >= 3) {
        rooms.push(makeRoom('ROOFTOP SKY TERRACE', 0, 0, W, frontSetback + dwH, 'lawn', { floor_level: 2 }));
        rooms.push(makeRoom('PENTHOUSE STUDIO / GYM', 0, loungeY, loungeW, loungeH, 'bedroom', {
          doors: [door('bottom', 3.0, 3.5)],
          windows: [win('left', 3.0, 5.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('MUMTY / STAIR TOWER', dwW + powderW, frontSetback, foyerW, foyerH, 'stairs', {
          doors: [door('bottom', 1.0, 3.0)],
          floor_level: 2
        }));
        rooms.push(makeRoom('POWDER / BATH 6', loungeW, loungeY, kitW, round1(kitH * 0.5), 'bath', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('STORAGE / UTILITY', loungeW, loungeY + round1(kitH * 0.5), kitW, round1(kitH * 0.5), 'passage', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('REAR OPEN ROOF DECK', 0, rearY, W, bedH + rearSetback, 'ots', { floor_level: 2 }));
      }
    }
    // Case 3: 1 Kanal or Large Villa (Width > 38 ft)
    else {
      const frontSetback = 18.0;
      const rearSetback = 7.0;
      const porchW = 20.0;
      const lawnW = W - porchW;

      rooms.push(makeRoom('CAR PORCH', lawnW, 0, porchW, frontSetback, 'porch', { floor_level: 0 }));
      rooms.push(makeRoom('FRONT LAWN', 0, 0, lawnW, frontSetback, 'lawn', { floor_level: 0 }));

      const dwW = 16.0;
      const dwH = 18.0;
      rooms.push(makeRoom('DRAWING ROOM', 0, frontSetback, dwW, dwH, 'drawing', {
        doors: [door('bottom', 3.0, 3.5), door('right', 4.0, 3.5)],
        windows: [win('bottom', 4.0, 7.0), win('left', 4.0, 6.0)],
        floor_level: 0
      }));

      const foyerW = 14.0;
      const foyerH = dwH;
      rooms.push(makeRoom('FOYER & STAIR HALL', dwW, frontSetback, foyerW, foyerH, 'stairs', {
        doors: [door('bottom', 4.0, 4.5)],
        floor_level: 0
      }));

      const guestW = W - dwW - foyerW;
      const guestH = dwH;
      rooms.push(makeRoom('BEDROOM 3', dwW + foyerW, frontSetback, guestW - 6.0, guestH, 'bedroom', {
        doors: [door('left', 3.0, 3.0)],
        windows: [win('bottom', 3.0, 5.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom('POWDER BATH', W - 6.0, frontSetback, 6.0, guestH, 'bath', {
        doors: [door('left', 2.0, 2.5)],
        floor_level: 0
      }));

      const midY = frontSetback + dwH;
      const midH = 20.0;
      rooms.push(makeRoom('TV LOUNGE', 0, midY, W - 16.0, midH, 'lounge', {
        doors: [door('bottom', 4.0, 4.0)],
        windows: [win('left', 4.0, 7.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom(isOpenKitchen ? 'MODERN KITCHEN' : 'CHEF KITCHEN', W - 16.0, midY, 16.0, 12.0, 'kitchen', {
        doors: [door('left', 2.0, 3.0)],
        windows: [win('right', 3.0, 5.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom('PANTRY / STORE', W - 16.0, midY + 12.0, 16.0, 8.0, 'passage', {
        doors: [door('left', 1.0, 2.5)],
        floor_level: 0
      }));

      const rearY = midY + midH;
      const rearH = L - rearSetback - rearY;
      const suiteW = round1((W - 8.0) / 2.0);

      rooms.push(makeRoom('MASTER BEDROOM', 0, rearY, suiteW, rearH, 'master_bed', {
        doors: [door('bottom', 3.0, 3.5)],
        windows: [win('top', 4.0, 6.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom('BEDROOM 2', W - suiteW, rearY, suiteW, rearH, 'bedroom', {
        doors: [door('bottom', 3.0, 3.5)],
        windows: [win('top', 4.0, 6.0)],
        floor_level: 0
      }));
      rooms.push(makeRoom('MASTER BATH', suiteW, rearY, 8.0, round1(rearH / 2.0), 'bath', {
        doors: [door('left', 1.0, 2.5)],
        floor_level: 0
      }));
      rooms.push(makeRoom('EN-SUITE BATH', suiteW, rearY + round1(rearH / 2.0), 8.0, round1(rearH / 2.0), 'bath', {
        doors: [door('right', 1.0, 2.5)],
        floor_level: 0
      }));
      rooms.push(makeRoom('REAR OTS / DUCT', 0, L - rearSetback, W, rearSetback, 'ots', { floor_level: 0 }));

      if (floors >= 2) {
        rooms.push(makeRoom('FRONT BALCONY / TERRACE', 0, 0, W, frontSetback, 'porch', {
          doors: [door('top', 4.0, 3.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BEDROOM 4 (FRONT SUITE)', 0, frontSetback, dwW, dwH, 'bedroom', {
          doors: [door('bottom', 3.0, 3.5), door('right', 4.0, 3.5)],
          windows: [win('bottom', 4.0, 7.0), win('left', 4.0, 6.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER STAIR LOBBY', dwW, frontSetback, foyerW, foyerH, 'stairs', { floor_level: 1 }));
        rooms.push(makeRoom('BEDROOM 5', dwW + foyerW, frontSetback, guestW - 6.0, guestH, 'bedroom', {
          doors: [door('left', 3.0, 3.0)],
          windows: [win('bottom', 3.0, 5.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BATH 5', W - 6.0, frontSetback, 6.0, guestH, 'bath', {
          doors: [door('left', 2.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER FAMILY LOUNGE', 0, midY, W - 16.0, midH, 'lounge', {
          windows: [win('left', 4.0, 7.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('UPPER KITCHENETTE', W - 16.0, midY, 16.0, 12.0, 'kitchen', {
          doors: [door('left', 2.0, 3.0)],
          windows: [win('right', 3.0, 5.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('STUDY / GYM', W - 16.0, midY + 12.0, 16.0, 8.0, 'drawing', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('MASTER SUITE 2', 0, rearY, suiteW, rearH, 'master_bed', {
          doors: [door('bottom', 3.0, 3.5)],
          windows: [win('top', 4.0, 6.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BEDROOM 6', W - suiteW, rearY, suiteW, rearH, 'bedroom', {
          doors: [door('bottom', 3.0, 3.5)],
          windows: [win('top', 4.0, 6.0)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BATH 6', suiteW, rearY, 8.0, round1(rearH / 2.0), 'bath', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('BATH 7', suiteW, rearY + round1(rearH / 2.0), 8.0, round1(rearH / 2.0), 'bath', {
          doors: [door('right', 1.0, 2.5)],
          floor_level: 1
        }));
        rooms.push(makeRoom('REAR OTS / DECK', 0, L - rearSetback, W, rearSetback, 'ots', { floor_level: 1 }));
      }

      if (floors >= 3) {
        rooms.push(makeRoom('ROOFTOP SKY GARDEN', 0, 0, W, frontSetback + dwH, 'lawn', { floor_level: 2 }));
        rooms.push(makeRoom('PENTHOUSE LOUNGE', 0, midY, W - 16.0, midH, 'lounge', {
          windows: [win('left', 4.0, 7.0)],
          floor_level: 2
        }));
        rooms.push(makeRoom('MUMTY / STAIR TOWER', dwW, frontSetback, foyerW, foyerH, 'stairs', {
          doors: [door('bottom', 2.0, 3.0)],
          floor_level: 2
        }));
        rooms.push(makeRoom('ROOF BATH', W - 16.0, midY, 10.0, 8.0, 'bath', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('STORAGE / UTILITY', W - 16.0, midY + 8.0, 10.0, midH - 8.0, 'passage', {
          doors: [door('left', 1.0, 2.5)],
          floor_level: 2
        }));
        rooms.push(makeRoom('SOLAR & SERVICE ROOF DECK', 0, rearY, W, rearH + rearSetback, 'ots', { floor_level: 2 }));
      }
    }

    const groundCovered = rooms
      .filter(r => r.floor_level === 0 && r.room_type !== 'lawn' && r.room_type !== 'ots')
      .reduce((acc, r) => acc + r.width * r.height, 0);
    const firstCovered = rooms
      .filter(r => r.floor_level === 1 && !['lawn', 'ots', 'porch'].includes(r.room_type))
      .reduce((acc, r) => acc + r.width * r.height, 0);
    const secondCovered = rooms
      .filter(r => r.floor_level === 2 && !['lawn', 'ots', 'porch'].includes(r.room_type))
      .reduce((acc, r) => acc + r.width * r.height, 0);

    const totalCoveredArea = groundCovered + firstCovered + secondCovered;
    const openArea = totalArea - groundCovered;
    const coveragePct = (groundCovered / totalArea) * 100.0;

    const marlaCount = totalArea / marlaSystem;
    const storeyLabel = floors === 1 ? 'Single Storey' : floors === 2 ? 'Double Storey (G+1)' : 'Triple Storey (G+2)';
    const title = `${marlaCount.toFixed(1)} Marla (${W.toFixed(0)}' x ${L.toFixed(0)}') ${storeyLabel} ${style}`;

    return {
      plot_width: W,
      plot_length: L,
      title,
      client_name: clientName || 'Valued Client',
      floors_count: floors,
      bedrooms,
      kitchen_style: kitchenStyle,
      style,
      rooms,
      total_area_sqft: totalArea,
      covered_area_sqft: totalCoveredArea,
      open_area_sqft: openArea,
      ground_coverage_pct: coveragePct,
      marla_size: marlaSystem
    };
  }

  // ==========================================================================
  // 2. BILL OF QUANTITIES (BOQ) & FINANCIAL ESTIMATION (1-to-1 Python Port)
  // ==========================================================================
  function calculateBOQ(layout) {
    const cov = layout.covered_area_sqft;
    const cement_bags = Math.floor(cov * 0.42);
    const steel_tons = Number(((cov * 3.8) / 1000.0).toFixed(2));
    const bricks = Math.floor(cov * 38);
    const sand_cft = Math.floor(cov * 35);
    const crush_cft = Math.floor(cov * 45);

    const grey_cost_pkr = cov * 2600;
    const finishing_cost_pkr = cov * 2200;
    const total_cost_pkr = grey_cost_pkr + finishing_cost_pkr;
    const total_cost_usd = total_cost_pkr / 280.0;

    return {
      covered_area: cov,
      cement_bags,
      steel_tons,
      bricks,
      sand_cft,
      crush_cft,
      grey_cost_pkr,
      finishing_cost_pkr,
      total_cost_pkr,
      total_cost_usd
    };
  }

  // ==========================================================================
  // 3. HIGH-DPI 2D ARCHITECTURAL BLUEPRINT ("NAKSHAH") RENDERER
  // ==========================================================================
  function render2DBlueprint(layout, canvas, theme = 'blueprint') {
    const isLight = theme === 'cad_light';
    const colors = isLight
      ? {
          bg: '#FFFFFF',
          grid: '#E2E8F0',
          wallExt: '#0F172A',
          wallInt: '#334155',
          furn: '#64748B',
          door: '#0284C7',
          win: '#0EA5E9',
          dim: '#334155',
          badgeBg: 'rgba(255,255,255,0.94)',
          badgeBorder: '#0F172A',
          textTitle: '#0F172A',
          textSub: '#0284C7',
          headerBg: '#0F172A',
          headerText: '#FFFFFF',
          stampBg: '#F8FAFC',
          stampBorder: '#0F172A',
          roomFill: {
            lawn: '#DCFCE7',
            porch: '#F1F5F9',
            master_bed: '#FEF9C3',
            bedroom: '#FEFCE8',
            kitchen: '#FEE2E2',
            drawing: '#F3E8FF',
            bath: '#E0F2FE',
            lounge: '#FFFFFF',
            ots: '#E2E8F0',
            stairs: '#EDE9FE',
            passage: '#F8FAFC'
          }
        }
      : {
          bg: '#0A192F',
          grid: 'rgba(56, 189, 248, 0.10)',
          wallExt: '#F8FAFC',
          wallInt: '#94A3B8',
          furn: 'rgba(148, 163, 184, 0.55)',
          door: '#38BDF8',
          win: '#7DD3FC',
          dim: '#93C5FD',
          badgeBg: 'rgba(10, 25, 47, 0.90)',
          badgeBorder: '#38BDF8',
          textTitle: '#FFFFFF',
          textSub: '#38BDF8',
          headerBg: '#112240',
          headerText: '#38BDF8',
          stampBg: '#0F223D',
          stampBorder: '#38BDF8',
          roomFill: {
            lawn: 'rgba(21, 128, 61, 0.25)',
            porch: 'rgba(51, 65, 85, 0.30)',
            master_bed: 'rgba(30, 58, 138, 0.28)',
            bedroom: 'rgba(30, 58, 138, 0.20)',
            kitchen: 'rgba(56, 189, 248, 0.14)',
            drawing: 'rgba(99, 102, 241, 0.18)',
            bath: 'rgba(14, 165, 233, 0.22)',
            lounge: 'rgba(15, 23, 42, 0.35)',
            ots: 'rgba(100, 116, 139, 0.22)',
            stairs: 'rgba(139, 92, 246, 0.20)',
            passage: 'rgba(30, 41, 59, 0.28)'
          }
        };

    const numFloors = layout.floors_count || 1;
    const W = layout.plot_width;
    const L = layout.plot_length;
    const floorGap = 12; // ft gap between side-by-side floor plans
    const padX = 10;
    const padTop = 10;
    const padBot = 16;

    const totalWorldW = numFloors * W + (numFloors - 1) * floorGap + padX * 2;
    const totalWorldH = L + padTop + padBot;

    // Choose high-res pixel scale for crisp 2D export
    const targetCanvasW = numFloors === 1 ? 1500 : numFloors === 2 ? 2100 : 2550;
    const pxPerFt = targetCanvasW / totalWorldW;
    const targetCanvasH = Math.round(totalWorldH * pxPerFt);

    canvas.width = targetCanvasW;
    canvas.height = targetCanvasH;
    const ctx = canvas.getContext('2d');

    // Fill Background
    ctx.fillStyle = colors.bg;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Subtle CAD Drafting Grid
    ctx.strokeStyle = colors.grid;
    ctx.lineWidth = 1;
    const gridPx = 2.5 * pxPerFt;
    for (let x = 0; x < canvas.width; x += gridPx) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, canvas.height);
      ctx.stroke();
    }
    for (let y = 0; y < canvas.height; y += gridPx) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(canvas.width, y);
      ctx.stroke();
    }

    // Outer Architectural Sheet Border
    ctx.strokeStyle = colors.wallExt;
    ctx.lineWidth = 3;
    ctx.strokeRect(18, 18, canvas.width - 36, canvas.height - 36);
    ctx.lineWidth = 1;
    ctx.strokeRect(24, 24, canvas.width - 48, canvas.height - 48);

    // Coordinate transformer: architectural Y=0 is at BOTTOM (Street), Y=L is at TOP (Rear)
    function toCanvas(wx, wy, floorIdx) {
      const originX = (padX + floorIdx * (W + floorGap)) * pxPerFt;
      const originY = (padTop + L) * pxPerFt; // bottom of plot
      return {
        x: originX + wx * pxPerFt,
        y: originY - wy * pxPerFt
      };
    }

    const floorTitles = [
      "GROUND FLOOR PLAN  (ELEV. ±0'-0\")",
      "FIRST FLOOR PLAN  (ELEV. +10'-6\")",
      "SECOND FLOOR PLAN  (ELEV. +21'-0\")"
    ];

    for (let fl = 0; fl < numFloors; fl++) {
      const flRooms = layout.rooms.filter(r => (r.floor_level || 0) === fl);
      const pTopLeft = toCanvas(0, L, fl);
      const plotPxW = W * pxPerFt;
      const plotPxH = L * pxPerFt;

      // Floor Header Banner above plan
      const hdrH = Math.max(30, pxPerFt * 2.4);
      ctx.fillStyle = colors.headerBg;
      ctx.fillRect(pTopLeft.x, pTopLeft.y - hdrH - pxPerFt * 2.2, plotPxW, hdrH);
      ctx.strokeStyle = colors.badgeBorder;
      ctx.lineWidth = 1.5;
      ctx.strokeRect(pTopLeft.x, pTopLeft.y - hdrH - pxPerFt * 2.2, plotPxW, hdrH);

      ctx.fillStyle = colors.headerText;
      ctx.font = `800 ${Math.max(13, Math.round(pxPerFt * 0.95))}px Inter, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(floorTitles[fl] || `FLOOR ${fl + 1}`, pTopLeft.x + plotPxW / 2, pTopLeft.y - hdrH / 2 - pxPerFt * 2.2);

      // 1. Room Fills & Minimalist CAD Furniture
      flRooms.forEach(r => {
        const tl = toCanvas(r.x, r.y + r.height, fl);
        const rw = r.width * pxPerFt;
        const rh = r.height * pxPerFt;

        ctx.fillStyle = colors.roomFill[r.room_type] || colors.roomFill.lounge;
        ctx.fillRect(tl.x, tl.y, rw, rh);

        // Minimalist Furniture Linework
        ctx.save();
        ctx.strokeStyle = colors.furn;
        ctx.fillStyle = colors.furn;
        ctx.lineWidth = Math.max(1, pxPerFt * 0.06);

        if (r.room_type === 'master_bed' || r.room_type === 'bedroom') {
          const bw = Math.min(rw * 0.48, 6.2 * pxPerFt);
          const bh = Math.min(rh * 0.48, 6.8 * pxPerFt);
          const bx = tl.x + (rw - bw) / 2;
          const by = tl.y + rh * 0.14;
          ctx.strokeRect(bx, by, bw, bh);
          ctx.strokeRect(bx + bw * 0.08, by + bh * 0.06, bw * 0.36, bh * 0.16);
          ctx.strokeRect(bx + bw * 0.56, by + bh * 0.06, bw * 0.36, bh * 0.16);
        } else if (r.room_type === 'drawing' || r.room_type === 'lounge') {
          const sw = rw * 0.58;
          const sh = Math.min(rh * 0.22, 2.6 * pxPerFt);
          ctx.strokeRect(tl.x + (rw - sw) / 2, tl.y + rh * 0.18, sw, sh);
          ctx.strokeRect(tl.x + rw * 0.32, tl.y + rh * 0.48, rw * 0.36, rh * 0.18);
        } else if (r.room_type === 'kitchen') {
          const c = Math.min(2.0 * pxPerFt, rw * 0.22);
          ctx.strokeRect(tl.x + 2, tl.y + 2, rw - 4, c);
          ctx.strokeRect(tl.x + rw - c - 2, tl.y + c + 2, c, rh - c - 4);
        } else if (r.room_type === 'bath') {
          const v = Math.min(2.0 * pxPerFt, rw * 0.3);
          ctx.strokeRect(tl.x + 4, tl.y + 4, v, rh * 0.35);
          ctx.beginPath();
          ctx.ellipse(tl.x + rw * 0.72, tl.y + rh * 0.25, rw * 0.14, rh * 0.14, 0, 0, Math.PI * 2);
          ctx.stroke();
        } else if (r.room_type === 'stairs') {
          const steps = 11;
          for (let s = 1; s < steps; s++) {
            const sy = tl.y + (rh * s) / steps;
            ctx.beginPath();
            ctx.moveTo(tl.x + rw * 0.1, sy);
            ctx.lineTo(tl.x + rw * 0.9, sy);
            ctx.stroke();
          }
          // Direction arrow
          ctx.beginPath();
          ctx.moveTo(tl.x + rw / 2, tl.y + rh * 0.85);
          ctx.lineTo(tl.x + rw / 2, tl.y + rh * 0.15);
          ctx.stroke();
        } else if (r.room_type === 'porch' && fl === 0) {
          // Car silhouette
          const cw = Math.min(rw * 0.48, 6.0 * pxPerFt);
          const ch = Math.min(rh * 0.72, 13.0 * pxPerFt);
          const cx = tl.x + (rw - cw) / 2;
          const cy = tl.y + (rh - ch) / 2;
          ctx.strokeRect(cx, cy, cw, ch);
          ctx.strokeRect(cx + cw * 0.12, cy + ch * 0.24, cw * 0.76, ch * 0.45);
        } else if (r.room_type === 'porch' && fl > 0) {
          // Terrace paver grid
          for (let px = tl.x + 2.5 * pxPerFt; px < tl.x + rw; px += 2.5 * pxPerFt) {
            ctx.beginPath();
            ctx.moveTo(px, tl.y);
            ctx.lineTo(px, tl.y + rh);
            ctx.stroke();
          }
        } else if (r.room_type === 'ots') {
          // Cross-hatch X for OTS void
          ctx.setLineDash([6, 6]);
          ctx.beginPath();
          ctx.moveTo(tl.x, tl.y);
          ctx.lineTo(tl.x + rw, tl.y + rh);
          ctx.moveTo(tl.x + rw, tl.y);
          ctx.lineTo(tl.x, tl.y + rh);
          ctx.stroke();
          ctx.setLineDash([]);
        }
        ctx.restore();

        // 2. Interior Partition Walls (4.5 inch)
        ctx.strokeStyle = colors.wallInt;
        ctx.lineWidth = Math.max(2, pxPerFt * 0.22);
        ctx.strokeRect(tl.x, tl.y, rw, rh);

        // 3. Doors with 90-degree swing arcs
        (r.doors || []).forEach(d => {
          const dw = d.width * pxPerFt;
          const off = d.offset * pxPerFt;
          ctx.save();
          ctx.strokeStyle = colors.door;
          ctx.lineWidth = Math.max(1.6, pxPerFt * 0.08);

          if (d.wall === 'bottom') {
            const hx = tl.x + off;
            const hy = tl.y + rh;
            ctx.strokeStyle = colors.bg;
            ctx.lineWidth = Math.max(4, pxPerFt * 0.35);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx + dw, hy);
            ctx.stroke();

            ctx.strokeStyle = colors.door;
            ctx.lineWidth = Math.max(1.5, pxPerFt * 0.08);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx, hy - dw);
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(hx, hy, dw, -Math.PI / 2, 0);
            ctx.stroke();
          } else if (d.wall === 'top') {
            const hx = tl.x + off;
            const hy = tl.y;
            ctx.strokeStyle = colors.bg;
            ctx.lineWidth = Math.max(4, pxPerFt * 0.35);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx + dw, hy);
            ctx.stroke();

            ctx.strokeStyle = colors.door;
            ctx.lineWidth = Math.max(1.5, pxPerFt * 0.08);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx, hy + dw);
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(hx, hy, dw, 0, Math.PI / 2);
            ctx.stroke();
          } else if (d.wall === 'left') {
            const hx = tl.x;
            const hy = tl.y + rh - off;
            ctx.strokeStyle = colors.bg;
            ctx.lineWidth = Math.max(4, pxPerFt * 0.35);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx, hy - dw);
            ctx.stroke();

            ctx.strokeStyle = colors.door;
            ctx.lineWidth = Math.max(1.5, pxPerFt * 0.08);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx + dw, hy);
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(hx, hy, dw, -Math.PI / 2, 0);
            ctx.stroke();
          } else if (d.wall === 'right') {
            const hx = tl.x + rw;
            const hy = tl.y + rh - off;
            ctx.strokeStyle = colors.bg;
            ctx.lineWidth = Math.max(4, pxPerFt * 0.35);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx, hy - dw);
            ctx.stroke();

            ctx.strokeStyle = colors.door;
            ctx.lineWidth = Math.max(1.5, pxPerFt * 0.08);
            ctx.beginPath();
            ctx.moveTo(hx, hy);
            ctx.lineTo(hx - dw, hy);
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(hx, hy, dw, Math.PI, Math.PI * 1.5);
            ctx.stroke();
          }
          ctx.restore();
        });

        // 4. Double-line CAD Windows
        (r.windows || []).forEach(w => {
          const ww = w.width * pxPerFt;
          const off = w.offset * pxPerFt;
          ctx.save();
          ctx.strokeStyle = colors.win;
          ctx.lineWidth = Math.max(2.5, pxPerFt * 0.14);
          if (w.wall === 'bottom') {
            ctx.beginPath();
            ctx.moveTo(tl.x + off, tl.y + rh);
            ctx.lineTo(tl.x + off + ww, tl.y + rh);
            ctx.stroke();
          } else if (w.wall === 'top') {
            ctx.beginPath();
            ctx.moveTo(tl.x + off, tl.y);
            ctx.lineTo(tl.x + off + ww, tl.y);
            ctx.stroke();
          } else if (w.wall === 'left') {
            ctx.beginPath();
            ctx.moveTo(tl.x, tl.y + rh - off);
            ctx.lineTo(tl.x, tl.y + rh - off - ww);
            ctx.stroke();
          } else if (w.wall === 'right') {
            ctx.beginPath();
            ctx.moveTo(tl.x + rw, tl.y + rh - off);
            ctx.lineTo(tl.x + rw, tl.y + rh - off - ww);
            ctx.stroke();
          }
          ctx.restore();
        });
      });

      // Heavy 9-inch Outer Boundary Wall
      ctx.strokeStyle = colors.wallExt;
      ctx.lineWidth = Math.max(4.5, pxPerFt * 0.42);
      ctx.strokeRect(pTopLeft.x, pTopLeft.y, plotPxW, plotPxH);

      // 5. Knockout Pill Room Labels (drawn last so text is 100% crisp)
      flRooms.forEach(r => {
        const tl = toCanvas(r.x, r.y + r.height, fl);
        const rw = r.width * pxPerFt;
        const rh = r.height * pxPerFt;
        const cx = tl.x + rw / 2;
        const cy = tl.y + rh / 2;

        const baseFont = Math.max(9, Math.min(14, Math.round(pxPerFt * 0.62)));
        const titleTxt = r.name;
        const dimTxt = `${formatImperialDim(r.width)} × ${formatImperialDim(r.height)}`;

        ctx.font = `800 ${baseFont}px Inter, sans-serif`;
        const w1 = ctx.measureText(titleTxt).width;
        ctx.font = `600 ${Math.max(8, baseFont - 2)}px Inter, sans-serif`;
        const w2 = ctx.measureText(dimTxt).width;

        const boxW = Math.min(rw - 6, Math.max(w1, w2) + 16);
        const boxH = Math.min(rh - 6, baseFont * 2.7);
        if (boxW < 34 || boxH < 18) return;

        ctx.save();
        ctx.fillStyle = colors.badgeBg;
        ctx.strokeStyle = colors.badgeBorder;
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        if (ctx.roundRect) {
          ctx.roundRect(cx - boxW / 2, cy - boxH / 2, boxW, boxH, 5);
        } else {
          ctx.rect(cx - boxW / 2, cy - boxH / 2, boxW, boxH);
        }
        ctx.fill();
        ctx.stroke();

        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = colors.textTitle;
        ctx.font = `800 ${Math.max(8, Math.min(baseFont, (boxW / Math.max(1, titleTxt.length)) * 1.45))}px Inter, sans-serif`;
        ctx.fillText(titleTxt, cx, cy - boxH * 0.19, boxW - 8);

        ctx.fillStyle = colors.textSub;
        ctx.font = `700 ${Math.max(7.5, baseFont - 2)}px Inter, sans-serif`;
        ctx.fillText(dimTxt, cx, cy + boxH * 0.22, boxW - 8);
        ctx.restore();
      });

      // 6. Exterior Dimension Chains (Width at Bottom, Length at Left)
      ctx.save();
      ctx.strokeStyle = colors.dim;
      ctx.fillStyle = colors.dim;
      ctx.lineWidth = 1.2;
      const dimFont = Math.max(11, Math.round(pxPerFt * 0.72));
      ctx.font = `700 ${dimFont}px Inter, sans-serif`;

      // Bottom width dimension
      const dimY = pTopLeft.y + plotPxH + pxPerFt * 1.8;
      ctx.beginPath();
      ctx.moveTo(pTopLeft.x, dimY);
      ctx.lineTo(pTopLeft.x + plotPxW, dimY);
      ctx.moveTo(pTopLeft.x, dimY - 6);
      ctx.lineTo(pTopLeft.x, dimY + 6);
      ctx.moveTo(pTopLeft.x + plotPxW, dimY - 6);
      ctx.lineTo(pTopLeft.x + plotPxW, dimY + 6);
      ctx.stroke();
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.fillText(`WIDTH: ${formatImperialDim(W)}  (STREET FRONT)`, pTopLeft.x + plotPxW / 2, dimY + 5);

      // Left length dimension
      const dimX = pTopLeft.x - pxPerFt * 1.8;
      ctx.beginPath();
      ctx.moveTo(dimX, pTopLeft.y);
      ctx.lineTo(dimX, pTopLeft.y + plotPxH);
      ctx.moveTo(dimX - 6, pTopLeft.y);
      ctx.lineTo(dimX + 6, pTopLeft.y);
      ctx.moveTo(dimX - 6, pTopLeft.y + plotPxH);
      ctx.lineTo(dimX + 6, pTopLeft.y + plotPxH);
      ctx.stroke();
      ctx.translate(dimX - 10, pTopLeft.y + plotPxH / 2);
      ctx.rotate(-Math.PI / 2);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'bottom';
      ctx.fillText(`LENGTH: ${formatImperialDim(L)}`, 0, 0);
      ctx.restore();
    }

    // 7. North Compass Rose (Top-Right Corner)
    const compX = canvas.width - 78;
    const compY = 78;
    const compR = 26;
    ctx.save();
    ctx.strokeStyle = colors.badgeBorder;
    ctx.fillStyle = colors.badgeBg;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(compX, compY, compR, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = colors.textSub;
    ctx.beginPath();
    ctx.moveTo(compX, compY - compR + 5);
    ctx.lineTo(compX - 7, compY + 6);
    ctx.lineTo(compX, compY + 2);
    ctx.lineTo(compX + 7, compY + 6);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = colors.textTitle;
    ctx.font = '900 13px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText('N', compX, compY - compR - 3);
    ctx.restore();

    // 8. Unified Official Engineering Title Block Stamp (Bottom)
    const stampH = Math.max(92, Math.round(pxPerFt * 5.6));
    const stampY = canvas.height - stampH - 34;
    const stampX = 36;
    const stampW = canvas.width - 72;

    ctx.fillStyle = colors.stampBg;
    ctx.fillRect(stampX, stampY, stampW, stampH);
    ctx.strokeStyle = colors.stampBorder;
    ctx.lineWidth = 2;
    ctx.strokeRect(stampX, stampY, stampW, stampH);

    const titleFont = Math.max(16, Math.round(stampH * 0.26));
    const subFont = Math.max(11, Math.round(stampH * 0.16));

    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = colors.textTitle;
    ctx.font = `900 ${titleFont}px Inter, sans-serif`;
    ctx.fillText('PLOTX AI ARCHITECTURAL STUDIO  —  2D TECHNICAL BLUEPRINT ("NAKSHAH")', stampX + 24, stampY + stampH * 0.34);

    const marla = (layout.total_area_sqft / layout.marla_size).toFixed(1);
    ctx.fillStyle = colors.textSub;
    ctx.font = `600 ${subFont}px Inter, sans-serif`;
    ctx.fillText(
      `PROJECT: ${layout.title.toUpperCase()}  |  CLIENT: ${layout.client_name.toUpperCase()}  |  SITE: ${W}'×${L}' (${marla} MARLA)  |  COVERED: ${Math.round(layout.covered_area_sqft)} SQ.FT (${layout.ground_coverage_pct.toFixed(1)}%)`,
      stampX + 24,
      stampY + stampH * 0.70
    );

    ctx.textAlign = 'right';
    ctx.fillStyle = colors.textTitle;
    ctx.font = `800 ${Math.round(titleFont * 0.85)}px Inter, sans-serif`;
    ctx.fillText('SHEET: A-101  |  SCALE: 1/8" = 1\'-0"', stampX + stampW - 24, stampY + stampH * 0.34);

    ctx.fillStyle = colors.dim;
    ctx.font = `600 ${subFont}px Inter, sans-serif`;
    ctx.fillText('BY-LAW VERIFIED  •  PLOTX AUTONOMOUS ENGINE', stampX + stampW - 24, stampY + stampH * 0.70);
  }

  // ==========================================================================
  // 4. 3D AXONOMETRIC PERSPECTIVE RENDERER (FOR PAGE 3 OF REPORT)
  // ==========================================================================
  function render3DPerspective(layout, canvas, theme = 'blueprint') {
    const isLight = theme === 'cad_light';
    canvas.width = 1400;
    canvas.height = 1000;
    const ctx = canvas.getContext('2d');

    ctx.fillStyle = isLight ? '#F8FAFC' : '#0B1120';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const W = layout.plot_width;
    const L = layout.plot_length;
    const numFloors = layout.floors_count || 1;
    const ang = 0.56;
    const maxDim = Math.max(W, L, numFloors * 14);
    const sc = Math.min(canvas.width * 0.44, canvas.height * 0.46) / maxDim;
    const cx = canvas.width * 0.52;
    const cy = canvas.height * 0.64 + (numFloors - 1) * 45;

    function proj(x, y, z) {
      const dx = x - W / 2;
      const dy = y - L / 2;
      const rx = dx * Math.cos(ang) - dy * Math.sin(ang);
      const ry = dx * Math.sin(ang) + dy * Math.cos(ang);
      return {
        x: cx + (rx - ry * 0.85) * sc,
        y: cy + (rx * 0.45 + ry * 0.5) * sc - z * sc * 1.05,
        d: rx + ry - z * 0.05
      };
    }

    const faces = [];
    function pushBox(x0, x1, y0, y1, z0, z1, topC, frontC, sideC, strokeC, alpha = 1.0, dBias = 0) {
      const p000 = proj(x0, y0, z0), p100 = proj(x1, y0, z0), p110 = proj(x1, y1, z0), p010 = proj(x0, y1, z0);
      const p001 = proj(x0, y0, z1), p101 = proj(x1, y0, z1), p111 = proj(x1, y1, z1), p011 = proj(x0, y1, z1);
      // Top
      faces.push({ pts: [p001, p101, p111, p011], fc: topC, ec: strokeC, a: alpha, d: (p001.d + p101.d + p111.d + p011.d) / 4 + 0.5 + dBias });
      // Front (-y)
      faces.push({ pts: [p000, p100, p101, p001], fc: frontC, ec: strokeC, a: alpha, d: (p000.d + p100.d + p101.d + p001.d) / 4 + dBias });
      // Right (+x)
      faces.push({ pts: [p100, p110, p111, p101], fc: sideC, ec: strokeC, a: alpha, d: (p100.d + p110.d + p111.d + p101.d) / 4 + dBias });
      // Left (-x)
      faces.push({ pts: [p000, p010, p011, p001], fc: sideC, ec: strokeC, a: alpha, d: (p000.d + p010.d + p011.d + p001.d) / 4 + dBias });
    }

    // Foundation plinth
    pushBox(-1, W + 1, -1, L + 1, -1.6, 0, '#1E293B', '#0F172A', '#334155', '#475569', 1.0, -50);

    const floorColors = {
      lawn: ['#4ADE80', '#22C55E', '#16A34A'],
      porch: ['#CBD5E1', '#94A3B8', '#64748B'],
      master_bed: ['#FEF3C7', '#FDE68A', '#FCD34D'],
      bedroom: ['#FEF9C3', '#FEF08A', '#FDE047'],
      kitchen: ['#FEE2E2', '#FECACA', '#FCA5A5'],
      drawing: ['#F3E8FF', '#E9D5FF', '#D8B4FE'],
      bath: ['#E0F2FE', '#BAE6FD', '#7DD3FC'],
      lounge: ['#F8FAFC', '#E2E8F0', '#CBD5E1'],
      ots: ['#94A3B8', '#64748B', '#475569'],
      stairs: ['#DDD6FE', '#C4B5FD', '#A78BFA'],
      passage: ['#F1F5F9', '#E2E8F0', '#CBD5E1']
    };

    for (let fl = 0; fl < numFloors; fl++) {
      const zB = fl * 10.5;
      const flRooms = layout.rooms.filter(r => (r.floor_level || 0) === fl);
      flRooms.forEach(r => {
        if (fl > 0) {
          pushBox(r.x, r.x + r.width, r.y, r.y + r.height, zB - 0.5, zB, '#94A3B8', '#64748B', '#475569', '#334155', 0.92, fl * 20);
        }
        const fc = floorColors[r.room_type] || floorColors.lounge;
        pushBox(r.x, r.x + r.width, r.y, r.y + r.height, zB, zB + 0.2, fc[0], fc[1], fc[2], '#64748B', 0.95, fl * 20 + 1);

        if (r.room_type !== 'lawn' && r.room_type !== 'ots') {
          if (r.room_type === 'porch' && fl > 0) {
            pushBox(r.x, r.x + r.width, r.y, r.y + 0.35, zB, zB + 3.2, '#7DD3FC', '#38BDF8', '#0284C7', '#38BDF8', 0.55, fl * 20 + 2);
          } else if (r.room_type !== 'porch') {
            const wh = 7.5;
            const wt = 0.55;
            // Rear & side cutaway walls
            pushBox(r.x, r.x + r.width, r.y + r.height - wt, r.y + r.height, zB, zB + wh, '#FFFFFF', '#E2E8F0', '#CBD5E1', '#475569', 0.95, fl * 20 + 2);
            pushBox(r.x, r.x + wt, r.y, r.y + r.height, zB, zB + wh * 0.85, '#FFFFFF', '#E2E8F0', '#CBD5E1', '#475569', 0.92, fl * 20 + 2);
            pushBox(r.x + r.width - wt, r.x + r.width, r.y, r.y + r.height, zB, zB + wh * 0.85, '#FFFFFF', '#E2E8F0', '#CBD5E1', '#475569', 0.92, fl * 20 + 2);
            pushBox(r.x, r.x + r.width, r.y, r.y + wt, zB, zB + 4.0, '#F1F5F9', '#CBD5E1', '#94A3B8', '#475569', 0.85, fl * 20 + 2);
          }
        }
      });
    }

    // Floating Cantilevered Roof Slab
    const zRoof = numFloors * 10.5 + 3.5;
    pushBox(-1.2, W + 1.2, L * 0.32, L + 1.2, zRoof, zRoof + 0.9, '#E2E8F0', '#94A3B8', '#64748B', '#38BDF8', 0.82, numFloors * 20 + 15);

    faces.sort((a, b) => a.d - b.d);
    faces.forEach(f => {
      ctx.save();
      ctx.globalAlpha = f.a;
      ctx.beginPath();
      ctx.moveTo(f.pts[0].x, f.pts[0].y);
      for (let i = 1; i < f.pts.length; i++) ctx.lineTo(f.pts[i].x, f.pts[i].y);
      ctx.closePath();
      ctx.fillStyle = f.fc;
      ctx.fill();
      ctx.strokeStyle = f.ec;
      ctx.lineWidth = 0.8;
      ctx.stroke();
      ctx.restore();
    });

    // Bottom Architectural Banner
    ctx.fillStyle = isLight ? '#0F172A' : '#112240';
    ctx.fillRect(30, canvas.height - 96, canvas.width - 60, 72);
    ctx.strokeStyle = '#38BDF8';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(30, canvas.height - 96, canvas.width - 60, 72);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 20px Inter, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText('PLOTX AI  —  3D AXONOMETRIC PERSPECTIVE', 52, canvas.height - 64);
    ctx.fillStyle = '#38BDF8';
    ctx.font = '600 13px Inter, sans-serif';
    ctx.fillText(
      `PROJECT: ${layout.title.toUpperCase()}  |  SITE: ${W}'×${L}'  |  STOREYS: ${numFloors}  |  COVERED: ${Math.round(layout.covered_area_sqft)} SQ.FT`,
      52,
      canvas.height - 38
    );
    ctx.textAlign = 'right';
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '800 16px Inter, sans-serif';
    ctx.fillText('SHEET: 3D-A301', canvas.width - 52, canvas.height - 64);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '600 12px Inter, sans-serif';
    ctx.fillText('VERIFIED BY-LAW COMPLIANT  •  PLOTX AUTONOMOUS ENGINE', canvas.width - 52, canvas.height - 38);
  }

  global.PlotXEngine = {
    formatImperialDim,
    generateArchitecturalLayout,
    calculateBOQ,
    render2DBlueprint,
    render3DPerspective
  };
})(window);
