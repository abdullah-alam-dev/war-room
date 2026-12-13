"""Build the GitHub Pages site: the same frontend + the same Python engine, run in the browser by Pyodide.

    python scripts/build_static.py _site

No server is involved: static/index.html is copied with a small config block that switches
its API calls to warroom/web.py, and the warroom package is copied alongside it.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/"  # Python 3.14, the version the test suite runs on
ROOT = Path(__file__).resolve().parents[1]


def build(out: Path) -> Path:
    if out.exists():
        shutil.rmtree(out)
    (out / "py" / "warroom").mkdir(parents=True)
    files = []
    for src in sorted((ROOT / "warroom").glob("*.py")):
        if src.name == "cli.py":
            continue
        shutil.copy2(src, out / "py" / "warroom" / src.name)
        files.append(f"warroom/{src.name}")
    sys.path.insert(0, str(ROOT))
    from warroom.service import Service
    scenarios = Service().scenarios()["scenarios"]  # baked in so the title screen renders before Python boots
    config = (f"<script>window.WARROOM_STATIC=true;window.WARROOM_PYODIDE={json.dumps(PYODIDE)};"
              f"window.WARROOM_FILES={json.dumps(files)};window.WARROOM_SCENARIOS={json.dumps(scenarios)};</script>\n"
              f'<script src="{PYODIDE}pyodide.js"></script>\n')
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    assert "</head>" in html
    (out / "index.html").write_text(html.replace("</head>", config + "</head>", 1), encoding="utf-8")
    shutil.copy2(ROOT / "docs" / "screenshots" / "result-card.png", out / "og.png")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return out


if __name__ == "__main__":
    out = build(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    print(f"built {out} ({sum(1 for _ in out.rglob('*') if _.is_file())} files)")
