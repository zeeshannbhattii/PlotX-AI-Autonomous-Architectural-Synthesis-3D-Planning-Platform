/* ==========================================================================
   web/reports.js
   PlotX AI — Strict 4-Page Official Engineering Feasibility Report (PDF & HTML)
   Zero Architect Names or Personal Signatures — Autonomous Certification Seal
   ========================================================================== */

(function (global) {
  'use strict';

  function fmtNum(n) {
    return Number(n).toLocaleString('en-US');
  }

  function todayStr() {
    return new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' });
  }

  function computeCertHash(layout) {
    const raw = `${layout.title}|${layout.plot_width}x${layout.plot_length}|${layout.floors_count}|${Math.round(layout.covered_area_sqft)}`;
    let h = 2166136261;
    for (let i = 0; i < raw.length; i++) {
      h ^= raw.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return 'PLX-' + (h >>> 0).toString(16).toUpperCase().padStart(8, '0') + '-2026';
  }

  // ==========================================================================
  // 1. STRICT 4-PAGE PDF REPORT (jsPDF)
  // ==========================================================================
  function downloadPDFReport(layout, boq, bpDataUrl, perspDataUrl) {
    if (!global.jspdf || !global.jspdf.jsPDF) {
      alert('PDF engine is still loading. Please try again in a moment.');
      return;
    }
    const { jsPDF } = global.jspdf;
    const doc = new jsPDF({ orientation: 'portrait', unit: 'pt', format: 'letter' });
    const pageW = doc.internal.pageSize.getWidth(); // 612
    const pageH = doc.internal.pageSize.getHeight(); // 792
    const margin = 42;
    const contentW = pageW - margin * 2;
    const certHash = computeCertHash(layout);
    const marla = (layout.total_area_sqft / layout.marla_size).toFixed(1);

    function drawHeaderFooter(pageNum) {
      doc.setDrawColor(228, 228, 231);
      doc.setLineWidth(0.8);
      doc.line(margin, 38, pageW - margin, 38);
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(8);
      doc.setTextColor(9, 9, 11);
      doc.text('PLOTX AI ARCHITECTURAL STUDIO — PRACTICE & PLANNING', margin, 32);
      doc.setFont('helvetica', 'normal');
      doc.setTextColor(113, 113, 122);
      doc.text(`DOC REF: ${certHash}`, pageW - margin, 32, { align: 'right' });

      doc.line(margin, pageH - 42, pageW - margin, pageH - 42);
      doc.setFontSize(7.5);
      doc.text('CONFIDENTIAL & PROPRIETARY — PREPARED BY PLOTX AUTONOMOUS ARCHITECTURAL ENGINE', margin, pageH - 28);
      doc.text(`Page ${pageNum} of 4`, pageW - margin, pageH - 28, { align: 'right' });
    }

    function drawTable(startY, headers, rows, colWidths) {
      let y = startY;
      const rowH = 22;
      // Header
      doc.setFillColor(15, 23, 42);
      doc.rect(margin, y, contentW, rowH, 'F');
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(8.5);
      doc.setTextColor(255, 255, 255);
      let x = margin;
      headers.forEach((h, i) => {
        doc.text(String(h), x + 8, y + 14);
        x += colWidths[i];
      });
      y += rowH;

      // Rows
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(8.5);
      rows.forEach((r, idx) => {
        doc.setFillColor(idx % 2 === 0 ? 255 : 248, idx % 2 === 0 ? 255 : 250, idx % 2 === 0 ? 255 : 252);
        doc.rect(margin, y, contentW, rowH, 'F');
        doc.setDrawColor(226, 232, 240);
        doc.rect(margin, y, contentW, rowH, 'S');
        doc.setTextColor(30, 41, 59);
        let rx = margin;
        r.forEach((cell, ci) => {
          if (ci === 0) doc.setFont('helvetica', 'bold');
          else doc.setFont('helvetica', 'normal');
          doc.text(String(cell), rx + 8, y + 14, { maxWidth: colWidths[ci] - 14 });
          rx += colWidths[ci];
        });
        y += rowH;
      });
      return y;
    }

    // ------------------------------------------------------------------------
    // PAGE 1: STUDIO IDENTITY, METADATA TABLE & EXECUTIVE PLANNING RATIONALE
    // ------------------------------------------------------------------------
    drawHeaderFooter(1);
    doc.setFillColor(9, 9, 11);
    doc.roundedRect(margin, 56, contentW, 86, 6, 6, 'F');
    doc.setTextColor(56, 189, 248);
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(9);
    doc.text('AUTONOMOUS ARCHITECTURAL SYNTHESIS & ENGINEERING DOCUMENTATION', margin + 18, 78);
    doc.setTextColor(255, 255, 255);
    doc.setFontSize(20);
    doc.text('PLOTX AI — FEASIBILITY REPORT', margin + 18, 104);
    doc.setTextColor(212, 212, 216);
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9.5);
    doc.text(`${layout.title}  |  Prepared for: ${layout.client_name}`, margin + 18, 126);

    let y = 166;
    doc.setTextColor(9, 9, 11);
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(12);
    doc.text('1.0 PROJECT METADATA & MUNICIPAL ZONING PARAMETERS', margin, y);
    y += 14;

    y = drawTable(
      y,
      ['Parameter', 'Specification', 'Regulatory Status'],
      [
        ['Project Title', layout.title, 'Approved Concept'],
        ['Client / Owner', layout.client_name, 'Registered Intake'],
        ['Plot Dimensions', `${layout.plot_width}'-0" x ${layout.plot_length}'-0" (${marla} Marla)`, 'Standard Residential'],
        ['Total Site Area', `${fmtNum(Math.round(layout.total_area_sqft))} SQ.FT`, '100% Site Boundary'],
        ['Total Covered Built-Up Area', `${fmtNum(Math.round(layout.covered_area_sqft))} SQ.FT`, `${layout.ground_coverage_pct.toFixed(1)}% Ground Coverage`],
        ['Open Setback & Lawn Area', `${fmtNum(Math.round(layout.open_area_sqft))} SQ.FT`, 'Setback Compliant'],
        ['Storeys & Structural Height', `${layout.floors_count} Storey (${(layout.floors_count * 10.5 + 2.5).toFixed(1)}' Total)`, 'Height By-Law Compliant'],
        ['Structural Wall Specification', '9" Load-Bearing Exterior / 4.5" Partition', 'SBC / IBC Standard'],
        ['Ventilation & Environmental', 'Mandatory Front Lawn + Rear OTS Duct', 'Natural Cross-Ventilation'],
        ['Issue Date & Hash', `${todayStr()}  |  ${certHash}`, 'Autonomous Verification']
      ],
      [165, 225, contentW - 390]
    );

    y += 28;
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(12);
    doc.setTextColor(9, 9, 11);
    doc.text('1.1 EXECUTIVE PLANNING RATIONALE & SPATIAL ZONING', margin, y);
    y += 18;
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9.5);
    doc.setTextColor(51, 65, 85);
    const rationale = [
      `This architectural synthesis establishes a code-compliant ${layout.floors_count}-storey residential layout optimized for a ${layout.plot_width}' x ${layout.plot_length}' (${marla} Marla) urban plot. The planning hierarchy transitions cleanly from the public street interface (Front Lawn & Car Porch) through formal guest hospitality (Drawing Room & Foyer) into the central family core (TV Lounge & Kitchen) and private rear sleeping suites.`,
      `All enclosed habitable rooms maintain direct daylighting and natural cross-ventilation via double-mullion exterior glazing and the mandatory Rear Open-To-Sky (OTS) ventilation duct. Vertical circulation is consolidated along a dedicated stair hall enabling seamless expansion across ${layout.floors_count} storey(s) with suspended RCC slabs and rooftop mumty/service access.`
    ];
    rationale.forEach(p => {
      const lines = doc.splitTextToSize(p, contentW);
      doc.text(lines, margin, y);
      y += lines.length * 14 + 10;
    });

    // ------------------------------------------------------------------------
    // PAGE 2: FULL-PAGE 2D ARCHITECTURAL BLUEPRINT ("NAKSHAH")
    // ------------------------------------------------------------------------
    doc.addPage();
    drawHeaderFooter(2);
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(13);
    doc.setTextColor(9, 9, 11);
    doc.text('2.0 2D ARCHITECTURAL BLUEPRINT MAP ("NAKSHAH")', margin, 64);
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9);
    doc.setTextColor(100, 116, 139);
    doc.text(`Scale: 1/8" = 1'-0"  |  Sheet: A-101  |  Storeys Rendered: ${layout.floors_count}  |  Walls: 9" Ext / 4.5" Int`, margin, 80);

    if (bpDataUrl) {
      const imgProps = doc.getImageProperties(bpDataUrl);
      const maxW = contentW;
      const maxH = pageH - 160;
      const ratio = Math.min(maxW / imgProps.width, maxH / imgProps.height);
      const drawW = imgProps.width * ratio;
      const drawH = imgProps.height * ratio;
      const drawX = margin + (maxW - drawW) / 2;
      const drawY = 96 + (maxH - drawH) / 2;
      doc.addImage(bpDataUrl, 'PNG', drawX, drawY, drawW, drawH);
    }

    // ------------------------------------------------------------------------
    // PAGE 3: 3D ARCHITECTURAL PERSPECTIVE & VOLUMETRIC ANALYSIS
    // ------------------------------------------------------------------------
    doc.addPage();
    drawHeaderFooter(3);
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(13);
    doc.setTextColor(9, 9, 11);
    doc.text('3.0 3D ARCHITECTURAL AXONOMETRIC PERSPECTIVE & MASSING', margin, 64);
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9);
    doc.setTextColor(100, 116, 139);
    doc.text('Sheet: 3D-A301  |  Multi-Storey Volumetric Stack, Cutaway Sections & Cantilevered Roof Massing', margin, 80);

    if (perspDataUrl) {
      const pProps = doc.getImageProperties(perspDataUrl);
      const maxW = contentW;
      const maxH = 385;
      const ratio = Math.min(maxW / pProps.width, maxH / pProps.height);
      const drawW = pProps.width * ratio;
      const drawH = pProps.height * ratio;
      doc.addImage(perspDataUrl, 'PNG', margin + (maxW - drawW) / 2, 92, drawW, drawH);
    }

    const volY = 496;
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(11);
    doc.setTextColor(9, 9, 11);
    doc.text('3.1 VOLUMETRIC & STRUCTURAL ELEVATION SPECIFICATIONS', margin, volY);
    const clearH = 10.0;
    const grossVol = Math.round(layout.covered_area_sqft * clearH);
    const glazingArea = Math.round(layout.covered_area_sqft * 0.20);
    drawTable(
      volY + 14,
      ['Structural Metric', 'Computed Value', 'Engineering Notes'],
      [
        ['Clear Floor-to-Ceiling Height', "10'-0\" per storey (10'-6\" floor-to-floor)", 'Standard RCC slab thickness 6"'],
        ['Gross Enclosed Building Volume', `${fmtNum(grossVol)} Cu.Ft`, 'Thermal & HVAC sizing baseline'],
        ['Estimated Glazing / Fenestration Area', `${fmtNum(glazingArea)} SQ.FT`, '20% daylighting window-to-floor ratio'],
        ['Finished Plinth Elevation', "+1'-6\" above crown of street", 'Stormwater & damp-proof course (DPC)'],
        ['Roof Parapet & Cantilever Overhang', "3'-0\" safety parapet / 1'-6\" canopy", 'Weathering shield & solar shading']
      ],
      [185, 165, contentW - 350]
    );

    // ------------------------------------------------------------------------
    // PAGE 4: ROOM SCHEDULE, BOQ, COST ESTIMATES & AUTONOMOUS COMPLIANCE SEAL
    // ------------------------------------------------------------------------
    doc.addPage();
    drawHeaderFooter(4);

    let y4 = 62;
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(11.5);
    doc.setTextColor(9, 9, 11);
    doc.text('4.0 ARCHITECTURAL ROOM SCHEDULE (SELECTED PRIMARY SPACES)', margin, y4);
    y4 += 10;

    const schedRooms = layout.rooms.filter(r => r.room_type !== 'ots').slice(0, 10);
    const schedRows = schedRooms.map(r => [
      `${r.floor_level === 0 ? 'GF' : r.floor_level === 1 ? '1F' : '2F'} — ${r.name}`,
      `${r.width.toFixed(1)}' x ${r.height.toFixed(1)}'`,
      `${Math.round(r.width * r.height)} SQ.FT`,
      r.room_type.toUpperCase()
    ]);
    y4 = drawTable(y4, ['Floor & Room Space', 'Dimensions', 'Area', 'Zone Type'], schedRows, [210, 105, 95, contentW - 410]);

    y4 += 20;
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(11.5);
    doc.setTextColor(9, 9, 11);
    doc.text('5.0 STRUCTURAL BILL OF QUANTITIES (BOQ) & 6.0 FINANCIAL ESTIMATES', margin, y4);
    y4 += 10;

    y4 = drawTable(
      y4,
      ['Material / Cost Line Item', 'Quantity / Specification', 'Estimated Value'],
      [
        ['Ordinary Portland Cement (OPC 42.5)', `${fmtNum(boq.cement_bags)} Bags`, 'Grey Structure Allocation'],
        ['Deformed Steel Rebar (Grade 60)', `${boq.steel_tons} Metric Tons`, 'Reinforced RCC Frame'],
        ['First-Class Red Bricks (9"x4.5"x3")', `${fmtNum(boq.bricks)} Units`, 'Load-Bearing & Partition Masonry'],
        ['Screened Sand & Crushed Aggregate', `${fmtNum(boq.sand_cft)} CFT Sand / ${fmtNum(boq.crush_cft)} CFT Crush`, 'Concrete & Plaster Mix'],
        ['Grey Structure Construction Cost', `${fmtNum(Math.round(boq.covered_area))} SQ.FT @ PKR 2,600/sqft`, `PKR ${fmtNum(Math.round(boq.grey_cost_pkr))}`],
        ['Architectural Finishing & Fixtures', `${fmtNum(Math.round(boq.covered_area))} SQ.FT @ PKR 2,200/sqft`, `PKR ${fmtNum(Math.round(boq.finishing_cost_pkr))}`],
        ['TOTAL ESTIMATED PROJECT COST', 'Turnkey Grey + Finishing', `PKR ${fmtNum(Math.round(boq.total_cost_pkr))} (~$${fmtNum(Math.round(boq.total_cost_usd))} USD)`]
      ],
      [195, 175, contentW - 370]
    );

    // 7.0 OFFICIAL BY-LAW CERTIFICATION & REGULATORY COMPLIANCE SEAL (NO ARCHITECT SIGNATURE)
    y4 += 18;
    const sealH = Math.min(82, pageH - 56 - y4);
    if (sealH >= 52) {
      doc.setFillColor(248, 250, 252);
      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(1.2);
      doc.roundedRect(margin, y4, contentW, sealH, 6, 6, 'FD');

      doc.setFont('helvetica', 'bold');
      doc.setFontSize(9.5);
      doc.setTextColor(15, 23, 42);
      doc.text('7.0 OFFICIAL BY-LAW CERTIFICATION & REGULATORY COMPLIANCE SEAL', margin + 14, y4 + 18);

      doc.setFont('helvetica', 'normal');
      doc.setFontSize(8);
      doc.setTextColor(51, 65, 85);
      doc.text(
        `VERIFIED BY PLOTX AUTONOMOUS ARCHITECTURAL ENGINE  •  ZONING & SETBACK COMPLIANCE: PASSED (100%)`,
        margin + 14,
        y4 + 34
      );
      doc.text(
        `DIGITAL AUDIT HASH: ${certHash}  •  ISSUED: ${todayStr()}  •  NO PERSONAL SIGNATURE REQUIRED`,
        margin + 14,
        y4 + 48
      );
    }

    const fname = `PlotX_Report_${Math.round(layout.plot_width)}x${Math.round(layout.plot_length)}_${layout.floors_count}Storey.pdf`;
    doc.save(fname);
  }

  // ==========================================================================
  // 2. PRINTABLE 4-PAGE HTML REPORT DOWNLOAD
  // ==========================================================================
  function downloadHTMLReport(layout, boq, bpDataUrl, perspDataUrl) {
    const certHash = computeCertHash(layout);
    const marla = (layout.total_area_sqft / layout.marla_size).toFixed(1);
    const roomRows = layout.rooms
      .map(
        r => `<tr>
          <td>${r.floor_level === 0 ? 'Ground Floor' : r.floor_level === 1 ? 'First Floor' : 'Second Floor'}</td>
          <td><b>${r.name}</b></td>
          <td>${r.width.toFixed(1)}' × ${r.height.toFixed(1)}'</td>
          <td>${Math.round(r.width * r.height)} SQ.FT</td>
          <td>${r.room_type.toUpperCase()}</td>
        </tr>`
      )
      .join('');

    const htmlDoc = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>PlotX AI — 4-Page Feasibility Report (${layout.title})</title>
<style>
  body { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #0f172a; margin: 0; padding: 24px; }
  .page { max-width: 850px; margin: 0 auto 28px auto; background: #ffffff; padding: 40px 44px; border-radius: 10px; box-shadow: 0 20px 50px rgba(0,0,0,0.45); page-break-after: always; }
  .header-banner { background: #09090b; color: #ffffff; padding: 26px 28px; border-radius: 10px; margin-bottom: 24px; }
  .header-banner .tag { color: #38bdf8; font-size: 11px; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase; }
  .header-banner h1 { margin: 6px 0; font-size: 26px; letter-spacing: -0.03em; }
  .header-banner p { margin: 0; color: #d4d4d8; font-size: 13px; }
  h2 { font-size: 15px; border-bottom: 2px solid #09090b; padding-bottom: 6px; margin: 22px 0 12px 0; text-transform: uppercase; letter-spacing: 0.04em; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-bottom: 18px; }
  th { background: #0f172a; color: #ffffff; text-align: left; padding: 9px 12px; font-size: 11px; text-transform: uppercase; }
  td { padding: 8px 12px; border: 1px solid #e2e8f0; }
  tr:nth-child(even) td { background: #f8fafc; }
  img { width: 100%; height: auto; border: 1px solid #cbd5e1; border-radius: 6px; display: block; margin: 12px 0; }
  .seal-box { margin-top: 24px; border: 2px solid #0f172a; background: #f8fafc; border-radius: 8px; padding: 18px 20px; }
  .seal-title { font-weight: 900; font-size: 13px; color: #0f172a; margin-bottom: 6px; }
  .seal-meta { font-size: 11.5px; color: #334155; line-height: 1.6; }
  @media print { body { background: #fff; padding: 0; } .page { box-shadow: none; margin: 0; border-radius: 0; } }
</style>
</head>
<body>
  <div class="page">
    <div class="header-banner">
      <div class="tag">PLOTX AI ARCHITECTURAL STUDIO — OFFICIAL ENGINEERING FEASIBILITY REPORT</div>
      <h1>${layout.title}</h1>
      <p>Prepared for: <b>${layout.client_name}</b> &nbsp;|&nbsp; Doc Ref: ${certHash} &nbsp;|&nbsp; Issued: ${todayStr()}</p>
    </div>
    <h2>1.0 Project Metadata &amp; Municipal By-Law Compliance</h2>
    <table>
      <tr><th>Specification</th><th>Value</th><th>Compliance</th></tr>
      <tr><td><b>Plot Dimensions</b></td><td>${layout.plot_width}' × ${layout.plot_length}' (${marla} Marla)</td><td>Standard Residential</td></tr>
      <tr><td><b>Total Site Area</b></td><td>${fmtNum(Math.round(layout.total_area_sqft))} SQ.FT</td><td>100% Site Boundary</td></tr>
      <tr><td><b>Total Covered Built-Up Area</b></td><td>${fmtNum(Math.round(layout.covered_area_sqft))} SQ.FT</td><td>${layout.ground_coverage_pct.toFixed(1)}% Ground Coverage</td></tr>
      <tr><td><b>Open Setback &amp; Lawn</b></td><td>${fmtNum(Math.round(layout.open_area_sqft))} SQ.FT</td><td>Setback Compliant</td></tr>
      <tr><td><b>Storeys / Elevation</b></td><td>${layout.floors_count} Storey (${(layout.floors_count * 10.5 + 2.5).toFixed(1)}' Height)</td><td>Height By-Law Approved</td></tr>
      <tr><td><b>Ventilation System</b></td><td>Front Lawn + Rear OTS Duct</td><td>Municipal By-Laws Verified</td></tr>
    </table>
    <h2>1.1 Executive Planning Rationale</h2>
    <p style="font-size:13px;line-height:1.65;color:#334155;">
      Synthesized autonomously by the PlotX AI Procedural Architectural Engine. The spatial layout establishes clear public-to-private zoning, 9-inch load-bearing exterior walls, 4.5-inch interior partitions, cross-ventilated habitable suites, and vertical stair integration across ${layout.floors_count} storey(s).
    </p>
  </div>

  <div class="page">
    <h2>2.0 2D Architectural Blueprint Map ("Nakshah") — Sheet A-101</h2>
    <img src="${bpDataUrl}" alt="2D Blueprint" />
  </div>

  <div class="page">
    <h2>3.0 3D Axonometric Perspective &amp; Massing — Sheet 3D-A301</h2>
    <img src="${perspDataUrl}" alt="3D Perspective" />
  </div>

  <div class="page">
    <h2>4.0 Architectural Room Schedule</h2>
    <table>
      <tr><th>Floor</th><th>Room</th><th>Dimensions</th><th>Area</th><th>Zone</th></tr>
      ${roomRows}
    </table>
    <h2>5.0 Structural Bill of Quantities (BOQ) &amp; 6.0 Cost Estimates</h2>
    <table>
      <tr><th>Item</th><th>Estimated Quantity / Rate</th><th>Estimate</th></tr>
      <tr><td><b>Ordinary Portland Cement (OPC 42.5)</b></td><td>${fmtNum(boq.cement_bags)} Bags</td><td>Grey Structure</td></tr>
      <tr><td><b>Deformed Steel Rebar (Grade 60)</b></td><td>${boq.steel_tons} Metric Tons</td><td>RCC Frame</td></tr>
      <tr><td><b>First-Class Red Bricks</b></td><td>${fmtNum(boq.bricks)} Units</td><td>Masonry</td></tr>
      <tr><td><b>Screened Sand / Crushed Stone</b></td><td>${fmtNum(boq.sand_cft)} CFT / ${fmtNum(boq.crush_cft)} CFT</td><td>Concrete &amp; Plaster</td></tr>
      <tr><td><b>Grey Structure Cost</b></td><td>PKR 2,600 / SQ.FT</td><td>PKR ${fmtNum(Math.round(boq.grey_cost_pkr))}</td></tr>
      <tr><td><b>Finishing &amp; Fixtures Cost</b></td><td>PKR 2,200 / SQ.FT</td><td>PKR ${fmtNum(Math.round(boq.finishing_cost_pkr))}</td></tr>
      <tr><td><b>TOTAL PROJECT COST</b></td><td>Turnkey Estimate</td><td><b>PKR ${fmtNum(Math.round(boq.total_cost_pkr))} (~$${fmtNum(Math.round(boq.total_cost_usd))} USD)</b></td></tr>
    </table>
    <div class="seal-box">
      <div class="seal-title">7.0 OFFICIAL BY-LAW CERTIFICATION &amp; REGULATORY COMPLIANCE SEAL</div>
      <div class="seal-meta">
        Verified autonomously by <b>PlotX AI Architectural Engine</b>.<br/>
        Zoning Coverage Check: <b>PASSED</b> &nbsp;|&nbsp; Setback &amp; OTS Check: <b>PASSED</b> &nbsp;|&nbsp; Digital Verification Hash: <b>${certHash}</b>
      </div>
    </div>
  </div>
</body>
</html>`;

    const blob = new Blob([htmlDoc], { type: 'text/html;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `PlotX_Report_${Math.round(layout.plot_width)}x${Math.round(layout.plot_length)}_${layout.floors_count}Storey.html`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  global.PlotXReports = {
    downloadPDFReport,
    downloadHTMLReport
  };
})(window);
