# PlotX AI — Autonomous Architectural Synthesis & 3D Planning Platform

An AI-powered architectural design and civil engineering platform for generating municipal by-law compliant 2D floor plans ("Nakshah"), interactive 3D WebGL building construction simulations, and 4-page engineering feasibility reports.

## Overview

This project combines Conversational AI, Procedural Architectural Geometry, and 3D WebGL Visualization to convert site dimensions and user requirements into build-ready architectural concepts and material estimates.

The platform includes four integrated synthesis stages:

- AI Architectural Consultation Agent
- 2D Architectural Blueprint ("Nakshah") Generation
- Real-Time 3D WebGL Construction & Axonometric Perspective Rendering
- 4-Page Engineering Feasibility Report & Material BOQ Generation

The system supports single-storey, double-storey (G+1), and triple-storey (G+2) residential buildings across standard and custom plot sizes, with full UI parity across **Vercel Web**, **Localhost**, and **Google Colab**.

## Core Modules

### 2D Architectural Blueprint ("Nakshah")
Generates high-resolution CAD-style drawings (Scale `1/8" = 1'-0"`) with side-by-side floor layouts for:

- Ground Floor Plan (Elev. ±0'-0")
- First Floor Plan (Elev. +10'-6")
- Second Floor Plan (Elev. +21'-0")

Includes 9-inch exterior walls, 4.5-inch interior partitions, 90° door swings, double-mullion windows, procedural furniture, dimension chains, North compass rose, and a unified engineering title block.

### 3D Building Visualization
Generates both high-resolution 3D axonometric perspective renders and interactive 60 FPS Three.js WebGL scenes featuring:

- Automated 0% to 100% building construction animation
- Multi-storey stacking with suspended RCC slabs, staircases, and glass balcony railings
- Floor-by-floor Exploded View inspection mode
- Floating 3D billboard room dimension labels
- Day / Night illumination toggle and 360° turntable orbit controls

### Engineering Feasibility Report & BOQ
Compiles a formal 4-page PDF and printable HTML report containing:

- Page 1: Studio identity, project metadata table, and executive planning rationale
- Page 2: Full-page 2D Architectural Blueprint ("Nakshah")
- Page 3: 3D Architectural Perspective Model, elevation heights, and massing specifications
- Page 4: Room dimension schedule, Bill of Quantities (BOQ), cost estimates, and autonomous by-law compliance certification seal

## Key Features

- Conversational multi-turn architectural intake agent
- Municipal by-law compliance enforcement (setbacks, ground coverage ratio, rear OTS ventilation shafts)
- Single, double (G+1), and triple (G+2) storey support in 2D and 3D
- Quick municipal plot presets (5 Marla, 7 Marla, 10 Marla, 1 Kanal, Triple Storey) and custom dimensions
- Blueprint (Navy) and CAD Light (Permit White) drawing themes
- Solid 2-storey 0%–100% animated construction hero banner
- Interactive Three.js WebGL scene with camera presets (Isometric, Top Plan, Front, Rear)
- Automated Bill of Quantities (Cement, Steel Rebar, Bricks, Sand, Crush) and PKR/USD cost estimation
- Publication-grade 4-page PDF and HTML report exports
- Identical UI across Vercel Live Web, Localhost (Gradio), and Google Colab

## Technologies Used

- Python
- JavaScript (HTML5 Canvas & WebGL)
- Gradio
- Three.js & TWEEN.js
- jsPDF & ReportLab
- Hugging Face Transformers (`Qwen/Qwen2.5-1.5B-Instruct`)
- PyTorch
- Matplotlib & NumPy & Pillow
- Vercel & Google Colab

## AI Models & Engines

### Consultation Agent
**Qwen/Qwen2.5-1.5B-Instruct** (via Hugging Face Transformers / Inference API)

Conducts structured architectural consultations to gather plot dimensions, storey count, bedrooms, kitchen style, and aesthetic preferences. Includes a deterministic architectural expert fallback so the system remains functional offline, in CPU-only environments, and directly in the browser on Vercel.

### Procedural Drafting & 3D Engines
- **2D Drafting Engine (`floorplan_generator.py` / `web/engine.js`)**: Deterministic spatial zoning and CAD-standard blueprint renderer.
- **3D Perspective Engine (`perspective_renderer.py` / `web/engine.js`)**: Painter's algorithm axonometric 3D renderer with cutaway walls and elevation callouts.
- **Interactive 3D Engine (`threejs_renderer.py` / `web/viewer3d.js`)**: Real-time Three.js WebGL scene generator with `OrbitControls` and `TWEEN.js` animations.

## Supported Plot Presets & Zoning Standards

The platform includes built-in presets aligned with regional residential municipal standards:

- **5 Marla** (`25' × 50'`) — Single Storey
- **7 Marla** (`30' × 60'`) — Double Storey (G+1)
- **10 Marla** (`35' × 65'`) — Double Storey (G+1)
- **1 Kanal** (`50' × 90'`) — Double Storey Executive Villa
- **Triple Storey** (`35' × 65'`) — Triple Storey (G+2)
- **Custom Plots** (`15'–100'` width × `30'–150'` length)

**Enforced Architectural Parameters:**
- Exterior Walls: `9 inches (0.75 ft)`
- Interior Partitions: `4.5 inches (0.375 ft)`
- Floor-to-Ceiling Height: `10.5 ft` per storey
- Ground Coverage: By-law regulated with mandatory front lawn setback and rear OTS ventilation duct

## Outputs & Sample Summary

Each synthesis generates a 2D Blueprint PNG, 3D Perspective PNG, Interactive 3D WebGL scene, 4-Page PDF Report, Printable HTML Report, and BOQ breakdown.

Example project summary output:

```text
Project: 10 Marla Double Storey Residence (35' x 65')

Total Site Area:        2,275 SQ.FT
Storeys:                2 Storeys (G+1)
Ground Coverage:        ~72% (By-Law Compliant)
Cement Required:        ~1,310 Bags (OPC Grade 42.5)
Steel Rebar (Grade 60): ~13.1 Metric Tons
First-Class Bricks:     ~98,250 Units
```

## How to Run

### Vercel Live Web Deployment
1. Push this repository to GitHub.
2. Open [Vercel](https://vercel.com), click **Add New → Project**, and import the repository.
3. Click **Deploy** (`vercel.json` and `index.html` are preconfigured).

### Google Colab
1. Open [Google Colab](https://colab.research.google.com/).
2. Upload `AI_Architectural_Agent_Colab.ipynb`.
3. Click **Runtime → Run all** (`Ctrl + F9`).
4. Open the inline Gradio interface or the generated public `.gradio.live` link.

### Local Environment (Python + Gradio)
1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

2. Launch the web application:

```bash
python app.py
```

3. Open the local URL shown in the terminal (default: `http://127.0.0.1:7860`).

### Automated Verification
To verify all Python modules (2D, 3D, PDF, HTML, and AI Agent) end-to-end:

```bash
python test_pipeline.py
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
