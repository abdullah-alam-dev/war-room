"""Optional Gemini layer. Set GEMINI_API_KEY to enable; everything degrades silently to templates.

Gemini only ever writes *words* (dialogue, headlines) or proposes *structured input*
(a custom deck, an order interpretation) that is validated and clamped before the
deterministic engine sees it. The resolved result is stored in the save, so replays
never call the network.
"""
from __future__ import annotations

import json
import os

from .engine import KINDS, Event, Game
from .media import newspaper
from .scenarios import E, S

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
transport = None  # tests may inject: fn(url, body: dict, headers: dict) -> dict


def available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY") or transport)


def ask(prompt: str, as_json: bool = True) -> dict | str | None:
    if not available():
        return None
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.9, **({"responseMimeType": "application/json"} if as_json else {})}}
    headers = {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")}
    url = URL.format(model=MODEL)
    try:
        if transport:
            raw = transport(url, body, headers)
        else:
            import urllib.request  # imported lazily: the in-browser build never needs it
            req = urllib.request.Request(url, json.dumps(body).encode(), headers, method="POST")
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = json.load(r)
        text = raw["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text) if as_json else text.strip()
    except Exception:  # network, quota, malformed output: the template path takes over
        return None


def _clean(s, limit: int) -> str:
    return " ".join(str(s).split())[:limit]


def interpret_order(text: str, event: Event) -> dict | None:
    opts = "\n".join(f"- {o.id}: {o.label}" for o in event.options)
    out = ask(f"""You are the chief of staff in a crisis simulator. Today's crisis: "{event.title}: {event.brief}"
The leader typed this order: "{text}"
Available options:\n{opts}
Map the order onto the options as weights between 0 and 1 that sum to 1 (use "stall" if the order is
evasive or does nothing). Reply as JSON: {{"weights": {{"<option id>": <weight>}}}}""")
    try:
        w = {k: float(v) for k, v in out["weights"].items() if float(v) > 0}
        ids = {o.id for o in event.options}
        return w if w and set(w) <= ids else None
    except Exception:
        return None


def advisor_lines(game: Game) -> None:
    """Rewrite today's template arguments in character; keeps the same option each advisor backs."""
    args = [a for a in game.advisor_arguments() if a["option_id"]]
    if not args or game.over:
        return
    facts = {"day": game.day, "crisis": f"{game.event.title}: {game.event.brief}", "state": game.state,
             "yesterday": game.log[-1]["decision"]["label"] if game.log else None,
             "yesterday_changes": game.log[-1]["totals"] if game.log else {},
             "advisors": [{"id": a["id"], "name": a["name"], "role": a["role"], "status": a["status"], "loyalty": a["loyalty"],
                           "days_ignored_in_a_row": a["ignored_streak"],
                           "argues_for": next(o.label for o in game.event.options if o.id == a["option_id"]),
                           "template_lines": a["lines"]} for a in args]}
    out = ask("""Three advisors argue in a crisis war room: a hawkish General (force), a cold Treasury economist
(stability, markets) and the People's Voice (compassion). Rewrite each advisor's lines in sharp, in-character
dialogue: 2-4 short sentences each, reacting to yesterday and attacking a rival's position. Use ONLY these facts;
never invent numbers. Facts: """ + json.dumps(facts) + """
Reply as JSON: {"<advisor id>": ["line", "line"]}""")
    if isinstance(out, dict):
        for a in args:
            lines = out.get(a["id"])
            if isinstance(lines, list) and lines:
                game.flavor[f"advisor:{game.day}:{a['id']}"] = [_clean(x, 280) for x in lines[:4]]


def front_page(game: Game) -> None:
    paper = newspaper(game)
    if not paper:
        return
    out = ask(f"""You are the editor of {game.scenario.paper}. Write tomorrow's front page using ONLY these facts
(do not invent numbers or events): {json.dumps(paper)}
Reply as JSON: {{"headline": "<max 8 words, upper case>", "story": "<2 punchy sentences>"}}""")
    if isinstance(out, dict) and out.get("headline") and out.get("story"):
        game.flavor[f"paper:{paper['day']}"] = {"headline": _clean(out["headline"], 80).upper(), "story": _clean(out["story"], 400)}


def _fx(d: dict) -> str:
    codes = {"approval": "app", "economy": "eco", "stability": "sta", "treasury": "tre", "media": "med"}
    return " ".join(f"{codes[k]}{max(-10, min(10, int(v))):+d}" for k, v in (d or {}).items() if k in codes and int(v))


def custom_scenario(sentence: str):
    out = ask(f"""Design a 14-day crisis for a leadership simulator from this premise: "{sentence}".
Each day is one escalating event with three options: "force" (the General's hard line), "economy"
(the Treasury's market-protecting line) and "people" (the People's Voice compassionate line).
Every option has trade-offs. Effects are integers from -10 to 10 on approval, economy, stability,
treasury, media. Reply as JSON:
{{"name": "<3-5 word title>", "paper": "<newspaper name>", "events": [{{"title": "...", "brief": "<1-2 sentences>",
"options": {{"force": {{"label": "<imperative, max 9 words>", "headline": "<UPPER CASE, max 7 words>",
"effects": {{"stability": 4, "approval": -3}}, "delayed": {{"days": 2, "effects": {{"approval": -4}}, "note": "<what happens>"}}}},
"economy": {{...}}, "people": {{...}}}}}}]}}""")
    try:
        events = out["events"][:14]
        assert len(events) == 14
        days = []
        for ev in events:
            specs = []
            for k in KINDS:
                o = ev["options"][k]
                fx = _fx(o.get("effects")) or "sta+1"
                dl = o.get("delayed") or {}
                if dl.get("effects") and _fx(dl["effects"]):
                    fx += f" ; @{max(1, min(4, int(dl.get('days', 2))))} {_fx(dl['effects'])} ~{_clean(dl.get('note', 'The consequences arrive'), 120)}"
                specs.append((_clean(o["label"], 70), _clean(o["headline"], 60).upper(), fx))
            days.append(E(_clean(ev["title"], 50), _clean(ev["brief"], 300), *specs))
        sc = S("custom", _clean(out.get("name") or sentence, 48), "A crisis of your own making.", _clean(sentence, 160) + ".",
               _clean(out.get("paper") or "The National Dispatch", 40), days)
        sc.custom = True
        return sc
    except Exception:
        return None
