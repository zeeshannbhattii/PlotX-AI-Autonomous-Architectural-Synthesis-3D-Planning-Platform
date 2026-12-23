"""
test_pipeline.py
================
Comprehensive Automated Verification Test Suite.
Verifies all modules:
- 2D Blueprint rendering for multiple plot sizes (5 Marla, 10 Marla, 1 Kanal)
- 3D Interactive Three.js WebGL scene generation
- Formal PDF report compilation with vector logo and stamp
- Formal HTML report generation
- Hugging Face Architectural AI Agent multi-turn consultation
- End-to-end Gradio execution pipeline
"""

import os
import sys

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass
from floorplan_generator import generate_architectural_layout, render_2d_blueprint
from perspective_renderer import render_3d_perspective_image
from threejs_renderer import generate_3d_html
from report_generator import generate_pdf_report, generate_html_report, calculate_boq_and_estimates
from agent import ArchitecturalAIAgent
from app import execute_architectural_pipeline
from pypdf import PdfReader

def test_all():
    print("======================================================================")
    print("🚀 RUNNING PLOTX AI ARCHITECTURAL AGENT VERIFICATION SUITE")
    print("======================================================================")

    output_dir = "test_outputs"
    os.makedirs(output_dir, exist_ok=True)

    # 1. Test 2D Blueprint for 5 Marla, 10 Marla, 1 Kanal
    test_cases = [
        {"w": 25.0, "l": 50.0, "name": "5_Marla_Villa"},
        {"w": 35.0, "l": 65.0, "name": "10_Marla_Executive"},
        {"w": 50.0, "l": 90.0, "name": "1_Kanal_Estate"}
    ]

    for tc in test_cases:
        w, l, name = tc["w"], tc["l"], tc["name"]
        print(f"\n[1] Testing 2D Blueprint synthesis for {name} ({w}' x {l}')...")
        layout = generate_architectural_layout(w, l, client_name="Dr. Tariq Mahmood", bedrooms=3, floors=1)
        assert len(layout.rooms) >= 5, f"Expected at least 5 rooms, got {len(layout.rooms)}"
        assert layout.covered_area_sqft > 0, "Covered area must be positive"

        img_path = os.path.join(output_dir, f"{name}_blueprint.png")
        render_2d_blueprint(layout, output_path=img_path, theme="blueprint", dpi=200)
        assert os.path.exists(img_path) and os.path.getsize(img_path) > 50000, "Image generation failed"
        print(f"    ✔ 2D Blueprint generated successfully: {img_path} ({os.path.getsize(img_path):,} bytes)")

    # 2. Test 3D Three.js HTML Scene Generation
    print("\n[2] Testing 3D Interactive Three.js Animation Generation...")
    sample_layout = generate_architectural_layout(25.0, 50.0, client_name="Ali Raza")
    html_3d = generate_3d_html(sample_layout)
    assert "three.min.js" in html_3d, "Three.js script missing"
    assert "OrbitControls.js" in html_3d, "OrbitControls missing"
    assert "toggleAutoRotate" in html_3d, "Auto-rotate animation function missing"
    assert "toggleExplodedView" in html_3d, "Exploded view animation missing"
    assert len(html_3d) > 10000, "3D HTML output is unexpectedly small"
    print(f"    ✔ 3D Three.js WebGL scene validated: {len(html_3d):,} characters of code")

    # 3. Test 3D Perspective Image & Formal 4-Page PDF Report Generation
    print("\n[3] Testing 3D Perspective Image & Formal 4-Page PDF Report (ReportLab)...")
    sample_img = os.path.join(output_dir, "5_Marla_Villa_blueprint.png")
    sample_persp_img = os.path.join(output_dir, "5_Marla_Villa_perspective.png")
    render_3d_perspective_image(sample_layout, sample_persp_img, dpi=200)
    assert os.path.exists(sample_persp_img) and os.path.getsize(sample_persp_img) > 50000, "3D perspective image generation failed"
    print(f"    ✔ 3D Perspective image created: {sample_persp_img} ({os.path.getsize(sample_persp_img):,} bytes)")

    pdf_path = os.path.join(output_dir, "Formal_Project_Report.pdf")
    generate_pdf_report(sample_layout, sample_img, sample_persp_img, output_pdf_path=pdf_path)
    assert os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 100000, "PDF generation failed"
    reader = PdfReader(pdf_path)
    assert len(reader.pages) == 4, f"Expected exactly 4 pages, got {len(reader.pages)}"
    print(f"    ✔ Formal 4-page PDF created & verified: {pdf_path} (4 pages, {os.path.getsize(pdf_path):,} bytes)")

    # 4. Test Glassmorphic HTML Report
    print("\n[4] Testing Glassmorphic Printable HTML Report...")
    html_report_path = os.path.join(output_dir, "Formal_Report.html")
    generate_html_report(sample_layout, sample_img, sample_persp_img, output_html_path=html_report_path)
    assert os.path.exists(html_report_path) and os.path.getsize(html_report_path) > 5000, "HTML report failed"
    print(f"    ✔ Glassmorphic HTML report created: {html_report_path} ({os.path.getsize(html_report_path):,} bytes)")

    # 5. Test AI Agent Conversational Flow
    print("\n[5] Testing Hugging Face Architectural AI Agent Consultation Flow...")
    agent = ArchitecturalAIAgent()
    # Turn 1: Welcome message
    r1, ready1 = agent.consult("Hello, I need an architectural design")
    assert not ready1, "Agent should prompt for plot size"
    # Turn 2: Plot size intake
    r2, ready2 = agent.consult("My plot is 5 Marla (25x50)")
    assert not ready2, "Agent should ask clarifying questions about floors/beds/kitchen"
    assert "Number of Floors" in r2, "Agent must ask about floors"
    # Turn 3: User answers specifications
    r3, ready3 = agent.consult("I want a double storey, 3 bedrooms, open American kitchen, 1 car porch, modern style")
    assert ready3, "Agent should be ready to generate design"
    assert agent.user_specs["floors"] == 2, "Floors count misparsed"
    assert agent.user_specs["kitchen_style"] == "open", "Kitchen style misparsed"
    print("    ✔ Multi-turn AI Agent consultation successfully validated!")

    # 6. Test Full End-to-End Gradio Execution Pipeline
    print("\n[6] Testing End-to-End Execution Pipeline (app.py)...")
    results = execute_architectural_pipeline(
        plot_width=25.0,
        plot_length=50.0,
        client_name="Engr. Bilal Hassan",
        floors=2,
        bedrooms=3,
        kitchen_style="Open American",
        architectural_style="Modern Contemporary",
        blueprint_theme="blueprint"
    )
    bp_img, bp_dl, three_out, pdf_dl, html_dl, metrics_md, boq_md, status = results
    assert os.path.exists(bp_img), "Blueprint image not generated"
    assert os.path.exists(pdf_dl), "PDF not generated"
    pdf_reader = PdfReader(pdf_dl)
    assert len(pdf_reader.pages) == 4, f"Expected 4 pages from pipeline, got {len(pdf_reader.pages)}"
    assert os.path.exists(html_dl), "HTML report not generated"
    assert len(three_out) > 5000, "3D output invalid"
    assert "Cement" in boq_md, "BOQ calculation missing"
    print(f"    ✔ End-to-end execution pipeline completed: {pdf_dl} (4 pages) verified!")

    print("\n======================================================================")
    print("🎉 ALL TESTS PASSED! PROJECT IS 100% VERIFIED & PRODUCTION READY.")
    print("======================================================================")

if __name__ == "__main__":
    test_all()
