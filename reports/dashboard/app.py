"""Run the Phase 6 Streamlit dashboard from the requested reports directory."""

from pathlib import Path
import runpy


dashboard = Path(__file__).resolve().parents[2] / "app" / "phase6_dashboard.py"
runpy.run_path(str(dashboard), run_name="__main__")
