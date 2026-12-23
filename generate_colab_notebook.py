"""
generate_colab_notebook.py
==========================
Generates a 100% self-contained, beautifully formatted Google Colab notebook:
'AI_Architectural_Agent_Colab.ipynb'.

The generated notebook runs directly in Google Colab with ZERO external file dependencies.
It installs all dependencies, loads Hugging Face model, generates 2D blueprints,
interactive 3D Three.js animation scenes, formal PDF/HTML reports, and launches
the Glassmorphism Gradio Web UI with a public live URL.
"""

import json
import os
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def create_notebook():
    # Read the modular source files to embed them into self-contained Colab cells
    with open("floorplan_generator.py", "r", encoding="utf-8") as f:
        floorplan_code = f.read()

    with open("perspective_renderer.py", "r", encoding="utf-8") as f:
        perspective_code = f.read()

    with open("threejs_renderer.py", "r", encoding="utf-8") as f:
        threejs_code = f.read()

    with open("report_generator.py", "r", encoding="utf-8") as f:
        report_code = f.read()

    with open("agent.py", "r", encoding="utf-8") as f:
        agent_code = f.read()

    with open("app.py", "r", encoding="utf-8") as f:
        app_code = f.read()

    cells = []

    # --------------------------------------------------------------------------
    # CELL 0: Title & Project Overview (Markdown)
    # --------------------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# 🏛️ PLOTX AI ARCHITECTURAL STUDIO — AUTONOMOUS DESIGN PLATFORM\n",
            "### Commercial-Grade Architectural Blueprint ('Nakshah'), 3D Simulation & 4-Page Engineering Report Generator\n",
            "\n",
            "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/)\n",
            "\n",
            "---\n",
            "\n",
            "### 🎯 Project Overview & Highlights\n",
            "This project implements the PLOTX AI autonomous architectural synthesis platform tailored for Google Colab:\n",
            "1. **Hugging Face Model Integration**: Uses Hugging Face `transformers` (`Qwen/Qwen2.5-1.5B-Instruct` / `SmolLM2`) to conduct an interactive multi-turn architectural consultation, interview the user on plot size, bedrooms, floors, kitchen style, and synthesize by-law compliant room layouts.\n",
            "2. **2D Blueprint ('Nakshah') Engine**: Procedural architectural rendering of 9-inch exterior walls, 4.5-inch partitions, authentic 90° door swings, double-mullion windows, furniture layout (King bed, sofas, dining, kitchen cooktop, sanitary ware, car silhouette), dimension chains, North arrow, and official engineering title block.\n",
            "3. **3D Real-Time Building Animations (Three.js WebGL)**: Real-time 3D interactive building visualization featuring:\n",
            "   - Automated 0% to 100% building construction simulation on load\n",
            "   - 360° auto-rotation turntable animation\n",
            "   - 'Exploded View' floor elevation animation (elevates roof to inspect floor plan)\n",
            "   - Day/Night lighting switch with glowing interior spotlights\n",
            "   - Glassmorphic UI overlay controls & OrbitControls\n",
            "4. **Official 4-Page Engineering Feasibility Report & BOQ**: Generates a publication-grade 4-page PDF report (via `reportlab`) and printable HTML report with:\n",
            "   - Page 1: Studio Identity, Document Metadata Table, Executive Planning Summary & By-Law Compliance\n",
            "   - Page 2: 2D Architectural Blueprint Map ('Nakshah')\n",
            "   - Page 3: 3D Exterior Perspective & Volumetric Visualization, Storey Height & Massing Specifications\n",
            "   - Page 4: Detailed Room Schedule, Structural Bill of Quantities (BOQ: cement, steel, bricks, sand, crush), Cost Estimates & Official Seal\n",
            "5. **Sleek Single-Page Linear Workflow**: Pure Swiss Black & White architectural luxury aesthetic with Inter typography, quick plot presets (5 Marla, 7 Marla, 10 Marla, 1 Kanal), interactive sliders, and 4 focused sections with zero academic clutter.\n",
            "\n",
            "---"
        ]
    })

    # --------------------------------------------------------------------------
    # CELL 1: Dependency Installation & Module Setup
    # --------------------------------------------------------------------------
    setup_code = f"""# Step 1: Install Required Libraries in Google Colab
!pip install -q gradio transformers huggingface_hub reportlab matplotlib pillow torch pypdf

# Initialize modular workspace files on disk so all imports execute seamlessly
import os

modules = {{
    "agent.py": {repr(agent_code)},
    "floorplan_generator.py": {repr(floorplan_code)},
    "perspective_renderer.py": {repr(perspective_code)},
    "threejs_renderer.py": {repr(threejs_code)},
    "report_generator.py": {repr(report_code)}
}}

for fname, content in modules.items():
    with open(fname, "w", encoding="utf-8") as f:
        f.write(content)

print('✅ All dependencies and modules successfully installed & initialized in Google Colab!')
"""

    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [setup_code]
    })

    # --------------------------------------------------------------------------
    # CELL 2: Hugging Face Model & AI Consultation Agent Setup
    # --------------------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 🤖 Part 1: Hugging Face AI Architectural Consultation Agent\n",
            "Loads the Hugging Face transformer model pipeline (`Qwen/Qwen2.5-1.5B-Instruct` or lightweight instruct model) to conduct conversational consultations, extract user requirements, and synthesize architectural layout reasoning."
        ]
    })

    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Step 2: Hugging Face AI Agent Definition\n",
            agent_code
        ]
    })

    # --------------------------------------------------------------------------
    # CELL 3: 2D Blueprint Engine
    # --------------------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 📐 Part 2: High-Resolution 2D Architectural Blueprint ('Nakshah') Engine\n",
            "Generates 300 DPI architectural drawings with authentic wall thicknesses, door arcs, windows, furniture placement, dimension chains, North arrow, and official title block."
        ]
    })

    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Step 3: 2D Blueprint Drafting Engine\n",
            floorplan_code
        ]
    })

    # --------------------------------------------------------------------------
    # CELL 4: 3D Three.js Building Animation Engine
    # --------------------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 🏢 Part 3: 3D Building Animations & Interactive Model (Three.js WebGL)\n",
            "Renders real-time 3D extruded architecture with 360° turntable rotation, Exploded View, Day/Night lighting, and Glassmorphic controls."
        ]
    })

    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Step 4: Three.js 3D WebGL Animation Engine\n",
            threejs_code
        ]
    })

    # --------------------------------------------------------------------------
    # CELL 5: Formal PDF & HTML Report Generator
    # --------------------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 📄 Part 4: Official 4-Page Architectural Feasibility Report & BOQ Generator\n",
            "Generates publication-grade 4-page PDF and printable HTML documents with firm logo, project specifications, embedded 2D floor plan, 3D exterior perspective model, room dimension schedules, material quantities (cement, rebar, bricks), and engineering approval stamp."
        ]
    })

    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Step 5: Official 4-Page Report & BOQ Estimation Engine\n",
            report_code
        ]
    })

    # --------------------------------------------------------------------------
    # CELL 6: Commercial Gradio Web App Launch
    # --------------------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 🚀 Part 5: Launch Commercial Architectural Web GUI in Google Colab\n",
            "Launches the full interactive PLOTX AI platform. Running this cell will provide an **inline interactive interface** AND a **public `.gradio.live` link** for evaluator review across all browsers!"
        ]
    })

    colab_launch_code = app_code.replace(
        'demo.launch(share=False, inbrowser=True, theme=theme)',
        'demo.launch(share=True, inline=True, debug=True, theme=theme)'
    ).replace(
        'demo.launch(share=False, inbrowser=False)',
        'demo.launch(share=True, inline=True, debug=True)'
    )

    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Step 6: Launch Web App with Public Shareable URL\n",
            colab_launch_code
        ]
    })

    # Assemble notebook structure
    notebook = {
        "cells": cells,
        "metadata": {
            "colab": {
                "name": "AI_Architectural_Agent_Colab.ipynb",
                "provenance": []
            },
            "kernelspec": {
                "display_name": "Python 3",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 0
    }

    out_file = "AI_Architectural_Agent_Colab.ipynb"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=2)

    print(f"✅ Successfully created self-contained Colab Notebook: {out_file} ({os.path.getsize(out_file):,} bytes)")

if __name__ == "__main__":
    create_notebook()
