"""WAR ROOM — FastAPI server. Run: uvicorn app:app  →  http://localhost:8000"""
from __future__ import annotations

import json
import os
import re
import secrets
from html import escape
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from warroom import gemini
from warroom.engine import DAYS, Game, interpret_order
from warroom.media import best_headline, newspaper
from warroom.scenarios import PRESETS, custom_scenario, get_scenario

ROOT = Path(__file__).parent
SAVE_DIR = Path(os.environ.get("WARROOM_SAVES", ROOT / "saves"))
GAMES: dict[str, Game] = {}
MAX_GAMES = 500

app = FastAPI(title="WAR ROOM", version="1.0.0", description="You're in charge. Everything is on fire.")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class NewGame(BaseModel):
    scenario: str | None = "pandemic"
    prompt: str | None = Field(None, max_length=200, description="One-sentence custom crisis; overrides `scenario`")
    seed: int | None = None
    leader: str = Field("The Leader", max_length=40)


class Decision(BaseModel):
    option_id: str | None = None
    order: str | None = Field(None, max_length=240)


def _game(gid: str) -> Game:
    if gid not in GAMES:
        raise HTTPException(404, "No such game. It may have expired when the server restarted.")
    return GAMES[gid]


def _store(game: Game) -> str:
    if len(GAMES) >= MAX_GAMES:
        GAMES.pop(next(iter(GAMES)))
    gid = secrets.token_hex(6)
    GAMES[gid] = game
    return gid


def _payload(gid: str, game: Game) -> dict:
    return {"id": gid, **game.view(), "newspaper": newspaper(game), "gemini": gemini.available()}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/scenarios")
def scenarios():
    return {"scenarios": [{"id": s.id, "name": s.name, "tagline": s.tagline, "premise": s.premise} for s in PRESETS.values()],
            "gemini": gemini.available()}


@app.post("/api/games")
def new_game(req: NewGame):
    seed = req.seed if req.seed is not None else secrets.randbelow(1_000_000)
    source = "preset"
    if req.prompt and req.prompt.strip():
        sc = gemini.custom_scenario(req.prompt) if gemini.available() else None
        source = "gemini" if sc else "template"
        sc = sc or custom_scenario(req.prompt)
    elif req.scenario in PRESETS:
        sc = get_scenario(req.scenario)
    else:
        raise HTTPException(400, f"Unknown scenario {req.scenario!r}. Try one of: {', '.join(PRESETS)}")
    game = Game(sc, seed, req.leader.strip() or "The Leader")
    if gemini.available():
        gemini.advisor_lines(game)
    gid = _store(game)
    return {**_payload(gid, game), "source": source}


@app.get("/api/games/{gid}")
def get_game(gid: str):
    return _payload(gid, _game(gid))


@app.post("/api/games/{gid}/decide")
def decide(gid: str, req: Decision):
    game = _game(gid)
    if game.over:
        raise HTTPException(409, "This game is over. History has already made up its mind.")
    interpretation = None
    try:
        if req.order and req.order.strip():
            weights, method = (gemini.interpret_order(req.order, game.event) if gemini.available() else None), "gemini"
            if not weights:
                weights, method = interpret_order(req.order, game.event), "keywords"
            interpretation = {"method": method, "weights": weights,
                              "options": {k: game.event.option(k).label for k in weights}}
            entry = game.decide(weights=weights, text=req.order.strip())
        elif req.option_id:
            entry = game.decide(req.option_id)
        else:
            raise HTTPException(400, "Send an option_id or a free-text order.")
    except KeyError as e:
        raise HTTPException(400, str(e.args[0]))
    if gemini.available():
        gemini.front_page(game)
        gemini.advisor_lines(game)
    return {**_payload(gid, game), "entry": entry, "interpretation": interpretation}


@app.get("/api/games/{gid}/newspaper")
def get_newspaper(gid: str, day: int | None = None):
    paper = newspaper(_game(gid), day)
    if paper is None:
        raise HTTPException(404, "No paper yet — the presses run the morning after your first decision.")
    return paper


def result_data(game: Game) -> dict:
    g = game.grade()
    best = best_headline(game)
    verb = f"survived {DAYS} days of" if g["survived"] else f"lasted {g['days']} days in"
    return {**g, "leader": game.leader, "seed": game.seed, "scenario": game.scenario.name, "state": game.state,
            "history": game.history, "best_headline": best,
            "advisors": [a.to_dict() for a in game.council.advisors.values()],
            "declassified": game.council.declassified(),
            "share_text": f"I {verb} {game.scenario.name} and history calls me {g['title'].upper()} "
                          f"(grade {g['letter']}, {g['score']}/100). Seed {game.seed}. #WarRoom"}


@app.get("/api/games/{gid}/result")
def result(gid: str):
    game = _game(gid)
    if not game.over:
        raise HTTPException(409, f"History is still being written: day {game.day} of {DAYS}.")
    return result_data(game)


@app.get("/api/games/{gid}/card.svg")
def card(gid: str):
    game = _game(gid)
    if not game.over:
        raise HTTPException(409, "The result card is printed when the game ends.")
    return Response(card_svg(result_data(game)), media_type="image/svg+xml",
                    headers={"Content-Disposition": f'inline; filename="warroom-{gid}.svg"'})


def _tspans(text: str, width: int, x: int, dy: int, max_lines: int) -> str:
    lines, line = [], ""
    for w in text.split():
        if line and len(line) + len(w) >= width:
            lines.append(line)
            line = ""
        line += w + " "
    lines.append(line)
    return "".join(f'<tspan x="{x}" dy="{0 if i == 0 else dy}">{escape(t.strip())}</tspan>' for i, t in enumerate(lines[:max_lines]))


def card_svg(r: dict) -> str:
    """A 1200x630 share card: verdict, letter grade, final gauges and the run's most dramatic headline."""
    accent = "#3ddc97" if r["survived"] else "#ff4d4d"
    bars = []
    for i, (k, label) in enumerate((("approval", "APPROVAL"), ("economy", "ECONOMY"), ("stability", "STABILITY"),
                                    ("treasury", "TREASURY"), ("media", "MEDIA"))):
        v, y = r["state"][k], 372 + i * 46
        col = "#ff4d4d" if v < 25 else "#ffb020" if v < 50 else "#3ddc97"
        bars.append(f'<text x="60" y="{y}" class="m" fill="#8a96a8" font-size="20">{label}</text>'
                    f'<rect x="220" y="{y - 18}" width="420" height="20" rx="4" fill="#1c2430"/>'
                    f'<rect x="220" y="{y - 18}" width="{4.2 * v:.0f}" height="20" rx="4" fill="{col}"/>'
                    f'<text x="660" y="{y}" class="m" fill="#e8edf3" font-size="20">{v}</text>')
    sub = escape(r["best_headline"]["subhead"]) if r["best_headline"] else ""
    status = f"SURVIVED {DAYS}/{DAYS} DAYS" if r["survived"] else f"COLLAPSED ON DAY {r['days']}"
    epi_svg = _tspans(r["epitaph"], 46, 60, 30, 3)
    head_svg = _tspans(r["best_headline"]["headline"] if r["best_headline"] else "", 24, 780, 28, 3)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<style>.m{{font-family:'Courier New',monospace;font-weight:700}}.s{{font-family:Georgia,serif}}.h{{font-family:Impact,'Arial Black',sans-serif}}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0f15"/><stop offset="1" stop-color="#151b26"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#1a2230" stroke-width="1"/></pattern></defs>
<rect width="1200" height="630" fill="url(#bg)"/><rect width="1200" height="630" fill="url(#grid)" opacity=".6"/>
<rect x="0" y="0" width="1200" height="8" fill="{accent}"/>
<text x="60" y="70" class="m" fill="{accent}" font-size="22" letter-spacing="6">WAR ROOM // AFTER-ACTION REPORT</text>
<text x="60" y="110" class="m" fill="#8a96a8" font-size="20">{escape(r['scenario'].upper())} · {escape(r['leader'].upper())} · {status}</text>
<text x="60" y="200" class="h" fill="#e8edf3" font-size="84">{escape(r['title'].upper())}</text>
<text x="60" y="245" class="s" fill="#b8c2d0" font-size="22" font-style="italic">{epi_svg}</text>
{''.join(bars)}
<rect x="760" y="60" width="380" height="250" rx="18" fill="#10161f" stroke="{accent}" stroke-width="3"/>
<text x="950" y="230" class="h" fill="{accent}" font-size="190" text-anchor="middle">{r['letter']}</text>
<text x="950" y="290" class="m" fill="#e8edf3" font-size="26" text-anchor="middle">{r['score']}/100</text>
<rect x="760" y="340" width="380" height="190" rx="6" fill="#f1e9d8"/>
<text x="950" y="372" class="s" fill="#5a4a32" font-size="15" text-anchor="middle" letter-spacing="3">FRONT PAGE · DAY {r['best_headline']['day'] if r['best_headline'] else '-'}</text>
<text x="780" y="410" class="s" fill="#1d1a14" font-size="24" font-weight="900">{head_svg}</text>
<text x="780" y="512" class="s" fill="#5a4a32" font-size="16" font-style="italic">{sub[:44]}</text>
<text x="60" y="590" class="m" fill="#5d6878" font-size="18">SEED {r['seed']} · SAME SEED + SAME ORDERS = SAME HISTORY · #WARROOM</text>
</svg>"""


# ------------------------------------------------------------------ JSON saves (replayed on load)
@app.post("/api/games/{gid}/save")
def save(gid: str):
    game = _game(gid)
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    path = SAVE_DIR / f"{gid}.json"
    path.write_text(json.dumps(game.to_dict(), indent=1), encoding="utf-8")
    return {"save_id": gid, "day": game.day, "file": path.name}


@app.get("/api/saves")
def list_saves():
    if not SAVE_DIR.exists():
        return {"saves": []}
    out = []
    for p in sorted(SAVE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:20]:
        d = json.loads(p.read_text(encoding="utf-8"))
        out.append({"save_id": p.stem, "scenario": d["scenario"]["name"], "day": d["day"], "leader": d["leader"]})
    return {"saves": out}


@app.post("/api/saves/{save_id}/load")
def load(save_id: str):
    if not re.fullmatch(r"[a-f0-9]{12}", save_id):
        raise HTTPException(400, "Bad save id.")
    path = SAVE_DIR / f"{save_id}.json"
    if not path.exists():
        raise HTTPException(404, "No such save.")
    try:
        game = Game.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (ValueError, KeyError) as e:
        raise HTTPException(422, f"Save could not be replayed: {e}")
    gid = _store(game)
    return _payload(gid, game)
