"""Generate the README artwork from REAL deterministic game runs (nothing hand-written).

    python scripts/readme_assets.py

Writes docs/banner.svg (animated hero with a ticker of real headlines), docs/frontpages.svg
(three front pages exactly as the game printed them), docs/play-live.svg and the advisor
portraits in docs/advisors/ (taken from the game's own frontend).
"""
from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from warroom.cli import play  # noqa: E402
from warroom.engine import Game  # noqa: E402
from warroom.media import newspaper  # noqa: E402
from warroom.scenarios import get_scenario  # noqa: E402

DOCS = ROOT / "docs"


def hawk_run() -> Game:
    """The Long Rain, seed 7: force unless stability is already above 75."""
    g = Game(get_scenario("flood"), 7, "Marshal Brandt")
    while not g.over:
        g.decide("force" if g.state["stability"] < 75 else "economy")
    return g


def wrap(text: str, width: int) -> list[str]:
    lines, line = [], ""
    for w in text.split():
        if line and len(line) + len(w) >= width:
            lines.append(line.strip())
            line = ""
        line += w + " "
    return lines + [line.strip()]


def tspans(lines, x, dy):
    return "".join(f'<tspan x="{x}" dy="{0 if i == 0 else dy}">{escape(t)}</tspan>' for i, t in enumerate(lines))


def banner(headlines: list[str]) -> str:
    ticker = "   ◆   ".join(escape(h) for h in headlines)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="420" viewBox="0 0 1280 420">
<style>
.t{{font-family:Impact,'Haettenschweiler','Arial Narrow Bold','Arial Black',sans-serif}}
.m{{font-family:Consolas,'Courier New',monospace;font-weight:700}}
.flick{{animation:flick 5s infinite}} @keyframes flick{{0%,92%,100%{{opacity:1}}93%{{opacity:.35}}95%{{opacity:1}}97%{{opacity:.6}}}}
.pulse{{animation:pulse 1.2s infinite}} @keyframes pulse{{50%{{opacity:.2}}}}
.sweep{{animation:sweep 4s linear infinite;transform-origin:1105px 205px}} @keyframes sweep{{to{{transform:rotate(360deg)}}}}
.tick{{animation:tick 60s linear infinite}} @keyframes tick{{from{{transform:translateX(0)}}to{{transform:translateX(-50%)}}}}
.type{{animation:type 3.5s steps(40) 1 both}} @keyframes type{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
</style>
<defs>
 <radialGradient id="glow" cx="30%" cy="0%" r="90%"><stop offset="0" stop-color="#2a1216"/><stop offset=".6" stop-color="#0b0e14"/><stop offset="1" stop-color="#06080c"/></radialGradient>
 <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff0d"/></pattern>
 <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#00000055"/></pattern>
 <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff4d4d" stop-opacity="0"/><stop offset="1" stop-color="#ff4d4d" stop-opacity=".55"/></linearGradient>
 <filter id="bloom"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="1280" height="420" fill="url(#glow)"/><rect width="1280" height="420" fill="url(#grid)"/>
<rect x="0" y="0" width="1280" height="6" fill="#ff4d4d"/>
<g transform="translate(60 52)"><rect width="330" height="30" fill="#ff4d4d18" stroke="#ff4d4d88"/>
 <circle cx="18" cy="15" r="5" fill="#ff4d4d" class="pulse"/><text x="34" y="20" class="m" fill="#ff4d4d" font-size="14" letter-spacing="3">PRIORITY ONE · ALL CHANNELS</text></g>
<g class="flick" filter="url(#bloom)"><text x="56" y="205" class="t" font-size="140" fill="#e8edf3" letter-spacing="4">WAR <tspan fill="#ff4d4d">ROOM</tspan></text></g>
<text x="62" y="252" class="m type" font-size="27" fill="#ffb020">You're in charge. Everything is on fire.</text>
<text x="62" y="290" class="m" font-size="16" fill="#7d8a9c">AN AI CRISIS-COMMAND SIMULATOR · 14 DAYS · 3 ADVISORS · 1 COUNTRY</text>
<g transform="translate(1105 205)"><circle r="120" fill="#0d1a14" stroke="#3ddc9744" stroke-width="2"/><circle r="80" fill="none" stroke="#3ddc9733"/><circle r="40" fill="none" stroke="#3ddc9733"/>
 <path d="M-120 0H120M0-120V120" stroke="#3ddc9722"/></g>
<g class="sweep"><path d="M1105 205 L1225 205 A120 120 0 0 0 1190 120 Z" fill="url(#beam)" opacity=".8"/></g>
<circle cx="1150" cy="150" r="5" fill="#ff4d4d" class="pulse"/><circle cx="1060" cy="260" r="4" fill="#ffb020" class="pulse"/><circle cx="1170" cy="250" r="4" fill="#ff4d4d" class="pulse"/>
<rect x="0" y="344" width="1280" height="44" fill="#ff4d4d"/>
<rect x="0" y="344" width="170" height="44" fill="#0b0e14"/><text x="18" y="373" class="m" font-size="17" fill="#ff4d4d" letter-spacing="2">● LIVE WIRE</text>
<svg x="170" y="344" width="1110" height="44"><g class="tick"><text x="20" y="29" class="m" font-size="18" fill="#0b0e14">{ticker}   ◆   {ticker}</text></g></svg>
<rect width="1280" height="420" fill="url(#scan)"/>
</svg>"""


def clipping(paper: dict, x: int, rotate: float) -> str:
    story = " ".join(paper["story"][:2])
    head = wrap(paper["headline"], 20)[:3]
    sub = wrap(paper["subhead"], 38)[:2]
    body = wrap(story, 44)[:9]
    hy = 118
    sy = hy + 34 * len(head) + 6
    by = sy + 22 * len(sub) + 16
    return f"""<g transform="translate({x} 40) rotate({rotate} 175 200)">
<rect x="6" y="8" width="350" height="400" fill="#00000066"/>
<rect width="350" height="400" fill="#efe6d2"/><rect width="350" height="400" fill="none" stroke="#b49c6a" stroke-width="2"/>
<text x="175" y="46" text-anchor="middle" font-family="'Old English Text MT',Georgia,serif" font-size="27" font-weight="900" fill="#1d1a14">{escape(paper['paper'])}</text>
<line x1="20" y1="60" x2="330" y2="60" stroke="#1d1a14" stroke-width="3"/><line x1="20" y1="65" x2="330" y2="65" stroke="#1d1a14"/>
<text x="20" y="82" font-family="Georgia,serif" font-size="11" letter-spacing="2" fill="#4b3f2c">MORNING OF DAY {paper['morning_of']}</text>
<text x="330" y="82" text-anchor="end" font-family="Georgia,serif" font-size="11" letter-spacing="2" fill="#4b3f2c">TONE: {escape(paper['tone'].upper())}</text>
<text x="20" y="{hy}" font-family="Georgia,serif" font-size="29" font-weight="900" fill="#1d1a14">{tspans(head, 20, 34)}</text>
<text x="20" y="{sy}" font-family="Georgia,serif" font-size="16" font-style="italic" fill="#5a4a32">{tspans(sub, 20, 22)}</text>
<text x="20" y="{by}" font-family="Georgia,serif" font-size="13.5" fill="#2b261d">{tspans(body, 20, 19)}</text>
</g>"""


def frontpages(papers: list[dict]) -> str:
    cl = "".join(clipping(p, 30 + i * 400, r) for i, (p, r) in enumerate(zip(papers, (-3, 1.5, -1.5))))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="490" viewBox="0 0 1260 490">
<rect width="1260" height="490" rx="14" fill="#0b0e14"/>{cl}</svg>"""


PLAY = """<svg xmlns="http://www.w3.org/2000/svg" width="560" height="86" viewBox="0 0 560 86">
<style>.p{animation:p 1.6s infinite}@keyframes p{50%{opacity:.55}}.m{font-family:Consolas,'Courier New',monospace;font-weight:700}</style>
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#ff3b3b"/><stop offset="1" stop-color="#ff7a3b"/></linearGradient></defs>
<rect x="3" y="3" width="554" height="80" rx="14" fill="none" stroke="#ff4d4d" stroke-width="3" class="p"/>
<rect x="10" y="10" width="540" height="66" rx="10" fill="url(#g)"/>
<path d="M46 26 L74 43 L46 60 Z" fill="#fff"/>
<text x="92" y="52" class="m" font-size="26" fill="#fff" letter-spacing="3">PLAY IT LIVE</text>
<text x="530" y="52" class="m" font-size="14" fill="#ffffffdd" text-anchor="end">free · no install</text>
</svg>"""


def main() -> None:
    saviour = play("alien", 2026, "smart")
    saviour.leader = "Secretary-General Imani"  # the newspaper reads the leader's name at print time
    hawk = hawk_run()
    headlines = [e["decision"]["headline"] for e in saviour.log[:8]] + [newspaper(hawk, e["day"])["headline"] for e in hawk.log]
    (DOCS / "banner.svg").write_text(banner(headlines), encoding="utf-8")
    papers = [newspaper(saviour, 7), newspaper(hawk, 5), newspaper(hawk, hawk.log[-1]["day"])]
    (DOCS / "frontpages.svg").write_text(frontpages(papers), encoding="utf-8")
    (DOCS / "play-live.svg").write_text(PLAY, encoding="utf-8")
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    (DOCS / "advisors").mkdir(exist_ok=True)
    for aid in ("general", "economist", "voice"):
        svg = re.search(aid + r":`(<svg.*?</svg>)`", html).group(1)
        svg = svg.replace('<svg viewBox="0 0 64 64">', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="160" height="160">'
                          '<defs><clipPath id="c"><circle cx="32" cy="32" r="31"/></clipPath></defs><circle cx="32" cy="32" r="31" fill="#0d1118"/><g clip-path="url(#c)">', 1)
        (DOCS / "advisors" / f"{aid}.svg").write_text(svg.replace("</svg>", "</g></svg>"), encoding="utf-8")
    for p in papers:
        print(f"front page: {p['paper']} D{p['day']}: {p['headline']} | {p['subhead']}")
    print("saviour:", saviour.grade()["title"], saviour.grade()["letter"], "| hawk:", hawk.grade()["title"], len(hawk.log), "days")


if __name__ == "__main__":
    main()
