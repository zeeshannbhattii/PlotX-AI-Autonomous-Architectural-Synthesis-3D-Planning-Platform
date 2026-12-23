# PlotX AI — Autonomous Architectural Synthesis & 3D Planning Platform

An AI-powered architectural design and civil engineering platform for generating municipal by-law compliant 2D floor plans ("Nakshah"), interactive 3D WebGL building construction simulations, and 4-page engineering feasibility reports.

## Live Demo

**[Launch PlotX AI Live](https://your-vercel-link.vercel.app)**

> *Replace the URL above with your deployed Vercel link.*

## Overview

PlotX AI combines Conversational AI, Procedural Architectural Geometry, and 3D WebGL Visualization to transform plot dimensions and user preferences into build-ready residential layouts and structural material estimates.

The platform integrates four core stages:

- AI Architectural Consultation Agent
- 2D Architectural Blueprint ("Nakshah") Synthesis
- Real-Time 3D WebGL Construction & Axonometric Perspective Visualization
- 4-Page Engineering Feasibility Report & Material BOQ Generation

Supports **single-storey**, **double-storey (G+1)**, and **triple-storey (G+2)** residential designs across standard municipal presets and custom plot dimensions.

## Core Modules

### 2D Architectural Blueprint ("Nakshah")
Generates high-resolution CAD-style floor plans (Scale `1/8" = 1'-0"`) rendered side-by-side for:

- Ground Floor Plan (Elev. ±0'-0")
- First Floor Plan (Elev. +10'-6")
- Second Floor Plan (Elev. +21'-0")

Includes 9-inch exterior walls, 4.5-inch interior partitions, 90° door swings, double-mullion windows, minimalist furniture, dimension chains, North compass rose, and an engineering title block.

### 3D Building Visualization
Provides interactive 60 FPS Three.js WebGL scenes and 3D axonometric perspective renders featuring:

- Automated 0% to 100% building construction animation
- Multi-storey stacking with suspended RCC slabs, 3D staircases, and glass balcony railings
- Floor-by-floor Exploded View inspection mode
- Floating 3D billboard room dimension labels
- Day / Night illumination toggle and 360° turntable orbit controls

### Engineering Feasibility Report & BOQ
Generates a formal 4-page PDF and printable HTML report containing:

- Page 1: Studio identity, project metadata table, and executive planning rationale
- Page 2: Full-page 2D Architectural Blueprint ("Nakshah")
- Page 3: 3D Architectural Perspective Model, elevation heights, and volumetric analysis
- Page 4: Room dimension schedule, Bill of Quantities (BOQ), cost estimates, and autonomous by-law compliance certification seal

## Key Features

- Multi-turn AI architectural consultation chat with automatic form sync
- Municipal by-law compliance (setbacks, ground coverage ratio, rear OTS ventilation shafts)
- Single, double (G+1), and triple (G+2) storey support in both 2D and 3D
- Quick municipal plot presets (5 Marla, 7 Marla, 10 Marla, 1 Kanal, Triple Storey) and custom dimensions
- Blueprint (Navy) and CAD Light (Permit White) drawing themes
- Animated 2-storey 0%–100% building construction hero banner
- Automated Bill of Quantities (Cement, Steel Rebar, Bricks, Sand, Crush) and PKR/USD cost estimates
- Instant PNG blueprint, 4-page PDF, and printable HTML exports

## Technologies & AI Engines

- **Frontend & 3D Graphics:** HTML5 Canvas, Three.js (WebGL), TWEEN.js, jsPDF
- **Backend & AI Pipeline:** Python, Gradio, Hugging Face Transformers (`Qwen/Qwen2.5-1.5B-Instruct`), PyTorch
- **Drafting & Reporting:** Matplotlib, ReportLab, NumPy, Pillow
- **Deployment:** Vercel & Google Colab

## Supported Plot Presets & By-Law Standards

- **5 Marla** (`25' × 50'`) — Single Storey
- **7 Marla** (`30' × 60'`) — Double Storey (G+1)
- **10 Marla** (`35' × 65'`) — Double Storey (G+1)
- **1 Kanal** (`50' × 90'`) — Double Storey Executive Villa
- **Triple Storey** (`35' × 65'`) — Triple Storey (G+2)
- **Custom Dimensions** (`15'–100'` width × `30'–150'` length)

**Architectural Specifications:**
- Exterior Walls: `9 inches (0.75 ft)`
- Interior Partitions: `4.5 inches (0.375 ft)`
- Floor-to-Ceiling Height: `10.5 ft` per storey
- Mandatory front lawn setback and rear OTS ventilation duct

## Sample Output Summary

```text
Project: 10 Marla Double Storey Residence (35' x 65')

Total Site Area:        2,275 SQ.FT
Storeys:                2 Storeys (G+1)
Ground Coverage:        ~72% (By-Law Compliant)
Cement Required:        ~1,310 Bags (OPC Grade 42.5)
Steel Rebar (Grade 60): ~13.1 Metric Tons
First-Class Bricks:     ~98,250 Units
```

## Project Structure

```text
PlotX-AI/
├── index.html
├── vercel.json
├── .gitignore
├── web/
│   ├── styles.css
│   ├── engine.js
│   ├── viewer3d.js
│   ├── reports.js
│   └── app.js
├── app.py
├── agent.py
├── floorplan_generator.py
├── perspective_renderer.py
├── threejs_renderer.py
├── report_generator.py
├── generate_colab_notebook.py
├── AI_Architectural_Agent_Colab.ipynb
├── test_pipeline.py
├── requirements.txt
└── README.md
```

## Disclaimer

This project is developed for educational, conceptual planning, and architectural visualization purposes. Generated blueprints, structural estimates, and Bill of Quantities (BOQ) figures should not replace certified structural engineering drawings. Final construction approval and site validation should be performed by licensed architects and civil engineers in accordance with local municipal building codes.
