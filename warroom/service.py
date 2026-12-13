"""The game service: every API operation, with no web framework attached.

The FastAPI server (app.py) and the in-browser build (warroom/web.py, run by Pyodide on
GitHub Pages) both call this module, so the live site and a local server share one code path.
"""
from __future__ import annotations

import secrets
from html import escape

from . import gemini
from .engine import DAYS, Game, interpret_order
from .media import best_headline, newspaper
from .scenarios import PRESETS, custom_scenario, get_scenario


class ServiceError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


class Service:
    def __init__(self, max_games: int = 500):
        self.games: dict[str, Game] = {}
        self.max_games = max_games

    # ------------------------------------------------------------------ helpers
    def game(self, gid: str) -> Game:
        if gid not in self.games:
            raise ServiceError(404, "No such game. It may have expired when the server restarted.")
        return self.games[gid]

    def store(self, game: Game) -> str:
        if len(self.games) >= self.max_games:
            self.games.pop(next(iter(self.games)))
        gid = secrets.token_hex(6)
        self.games[gid] = game
        return gid

    def payload(self, gid: str) -> dict:
        game = self.games[gid]
        return {"id": gid, **game.view(), "newspaper": newspaper(game), "gemini": gemini.available()}

    # --------------------------------------------------------------- operations
    def scenarios(self) -> dict:
        return {"scenarios": [{"id": s.id, "name": s.name, "tagline": s.tagline, "premise": s.premise} for s in PRESETS.values()],
                "gemini": gemini.available()}

    def new_game(self, scenario: str | None = "pandemic", prompt: str | None = None, seed: int | None = None,
                 leader: str = "The Leader") -> dict:
        seed = seed if seed is not None else secrets.randbelow(1_000_000)
        source = "preset"
        if prompt and prompt.strip():
            sc = gemini.custom_scenario(prompt[:200]) if gemini.available() else None
            source = "gemini" if sc else "template"
            sc = sc or custom_scenario(prompt[:200])
        elif scenario in PRESETS:
            sc = get_scenario(scenario)
        else:
            raise ServiceError(400, f"Unknown scenario {scenario!r}. Try one of: {', '.join(PRESETS)}")
        game = Game(sc, seed, (leader or "").strip()[:40] or "The Leader")
        if gemini.available():
            gemini.advisor_lines(game)
        gid = self.store(game)
        return {**self.payload(gid), "source": source}

    def get(self, gid: str) -> dict:
        self.game(gid)
        return self.payload(gid)

    def decide(self, gid: str, option_id: str | None = None, order: str | None = None) -> dict:
        game = self.game(gid)
        if game.over:
            raise ServiceError(409, "This game is over. History has already made up its mind.")
        interpretation = None
        try:
            if order and order.strip():
                order = order.strip()[:240]
                weights, method = (gemini.interpret_order(order, game.event) if gemini.available() else None), "gemini"
                if not weights:
                    weights, method = interpret_order(order, game.event), "keywords"
                interpretation = {"method": method, "weights": weights,
                                  "options": {k: game.event.option(k).label for k in weights}}
                entry = game.decide(weights=weights, text=order)
            elif option_id:
                entry = game.decide(option_id)
            else:
                raise ServiceError(400, "Send an option_id or a free-text order.")
        except KeyError as e:
            raise ServiceError(400, str(e.args[0]))
        if gemini.available():
            gemini.front_page(game)
            gemini.advisor_lines(game)
        return {**self.payload(gid), "entry": entry, "interpretation": interpretation}

    def newspaper(self, gid: str, day: int | None = None) -> dict:
        paper = newspaper(self.game(gid), day)
        if paper is None:
            raise ServiceError(404, "No paper yet — the presses run the morning after your first decision.")
        return paper

    def result(self, gid: str) -> dict:
        game = self.game(gid)
        if not game.over:
            raise ServiceError(409, f"History is still being written: day {game.day} of {DAYS}.")
        return result_data(game)

    def card(self, gid: str) -> str:
        game = self.game(gid)
        if not game.over:
            raise ServiceError(409, "The result card is printed when the game ends.")
        return card_svg(result_data(game))

    def export(self, gid: str) -> dict:
        return self.game(gid).to_dict()

    def load(self, data: dict) -> dict:
        """Rebuild a game from a save by replaying its decisions; rejects saves that don't reproduce."""
        try:
            game = Game.from_dict(data)
        except (ValueError, KeyError, TypeError) as e:
            raise ServiceError(422, f"Save could not be replayed: {e}")
        return self.payload(self.store(game))


def result_data(game: Game) -> dict:
    g = game.grade()
    verb = f"survived {DAYS} days of" if g["survived"] else f"lasted {g['days']} days in"
    return {**g, "leader": game.leader, "seed": game.seed, "scenario": game.scenario.name, "state": game.state,
            "history": game.history, "best_headline": best_headline(game),
            "advisors": [a.to_dict() for a in game.council.advisors.values()],
            "declassified": game.council.declassified(),
            "share_text": f"I {verb} {game.scenario.name} and history calls me {g['title'].upper()} "
                          f"(grade {g['letter']}, {g['score']}/100). Seed {game.seed}. #WarRoom"}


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
    best = r["best_headline"]
    sub = escape(best["subhead"]) if best else ""
    status = f"SURVIVED {DAYS}/{DAYS} DAYS" if r["survived"] else f"COLLAPSED ON DAY {r['days']}"
    epi_svg = _tspans(r["epitaph"], 46, 60, 30, 3)
    head_svg = _tspans(best["headline"] if best else "", 21, 780, 28, 3)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<style>.m{{font-family:'Courier New',monospace;font-weight:700}}.s{{font-family:Georgia,serif}}.h{{font-family:Impact,'Arial Black',sans-serif}}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0f15"/><stop offset="1" stop-color="#151b26"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#1a2230" stroke-width="1"/></pattern></defs>
<rect width="1200" height="630" fill="url(#bg)"/><rect width="1200" height="630" fill="url(#grid)" opacity=".6"/>
<rect x="0" y="0" width="1200" height="8" fill="{accent}"/>
<text x="60" y="70" class="m" fill="{accent}" font-size="22" letter-spacing="6">WAR ROOM // AFTER-ACTION REPORT</text>
<text x="60" y="110" class="m" fill="#8a96a8" font-size="16">{escape(r['scenario'].upper())} · {escape(r['leader'].upper())} · {status}</text>
<text x="60" y="200" class="h" fill="#e8edf3" font-size="84">{escape(r['title'].upper())}</text>
<text x="60" y="245" class="s" fill="#b8c2d0" font-size="22" font-style="italic">{epi_svg}</text>
{''.join(bars)}
<rect x="760" y="60" width="380" height="250" rx="18" fill="#10161f" stroke="{accent}" stroke-width="3"/>
<text x="950" y="230" class="h" fill="{accent}" font-size="190" text-anchor="middle">{r['letter']}</text>
<text x="950" y="290" class="m" fill="#e8edf3" font-size="26" text-anchor="middle">{r['score']}/100</text>
<rect x="760" y="340" width="380" height="190" rx="6" fill="#f1e9d8"/>
<text x="950" y="372" class="s" fill="#5a4a32" font-size="15" text-anchor="middle" letter-spacing="3">FRONT PAGE · DAY {best['day'] if best else '-'}</text>
<text x="780" y="410" class="s" fill="#1d1a14" font-size="24" font-weight="900">{head_svg}</text>
<text x="780" y="512" class="s" fill="#5a4a32" font-size="16" font-style="italic">{sub[:44]}</text>
<text x="60" y="590" class="m" fill="#5d6878" font-size="18">SEED {r['seed']} · SAME SEED + SAME ORDERS = SAME HISTORY · #WARROOM</text>
</svg>"""
