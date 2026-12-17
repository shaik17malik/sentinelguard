"""Smoke-render each Streamlit entry point without requiring backend credentials."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = [
    ROOT / "frontend" / "app.py",
    *sorted((ROOT / "frontend" / "pages").glob("*.py")),
]

for script in SCRIPTS:
    app = AppTest.from_file(str(script), default_timeout=20).run()
    if len(app.exception):
        messages = [item.message for item in app.exception]
        raise AssertionError(f"{script.name} failed to render: {messages}")
    print(f"OK: {script.relative_to(ROOT)}")
