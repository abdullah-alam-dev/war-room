"""The morning paper. Every word is derived from yesterday's log entry: the decision taken,
the state changes it caused, and the consequences that landed overnight. Nothing canned."""
from __future__ import annotations

NAMES = {"approval": "Approval", "economy": "The economy", "stability": "Stability",
         "treasury": "The treasury", "media": "Press sentiment"}
UP = {"approval": "climbs", "economy": "rallies", "stability": "firms", "treasury": "swells", "media": "warms"}
DOWN = {"approval": "slides", "economy": "sinks", "stability": "cracks", "treasury": "drains", "media": "sours"}
BIG_UP = {"approval": "soars", "economy": "surges", "stability": "hardens", "treasury": "booms", "media": "gushes"}
BIG_DOWN = {"approval": "craters", "economy": "plunges", "stability": "collapses", "treasury": "haemorrhages", "media": "turns savage"}
TONES = [(35, "hostile", "This paper no longer believes the war room has a plan."),
         (48, "sceptical", "The war room has yet to explain where this ends."),
         (62, "measured", "For now, this paper is willing to give the war room the benefit of the doubt."),
         (101, "admiring", "Whatever else is said of these days, someone in the war room is finally leading.")]


def movement(stat: str, n: int) -> str:
    verb = (BIG_UP if n >= 7 else UP)[stat] if n > 0 else (BIG_DOWN if n <= -7 else DOWN)[stat]
    return f"{NAMES[stat]} {verb} {abs(n)}"


def subhead(totals: dict) -> str:
    ranked = sorted(totals.items(), key=lambda kv: (kv[0] == "media", -abs(kv[1]), kv[0]))[:2]
    if not ranked:
        return "The country holds its breath as nothing moves"
    return "; ".join(movement(s, n) for s, n in ranked)


def tone(media: int) -> tuple[str, str]:
    for limit, name, line in TONES:
        if media < limit:
            return name, line
    return TONES[-1][1], TONES[-1][2]


def _low(s: str) -> str:
    return s[:1].lower() + s[1:]


def newspaper(game, day: int | None = None) -> dict | None:
    """Front page for the morning after `day` (default: the most recent decision)."""
    if not game.log:
        return None
    entry = game.log[-1] if day is None else next((e for e in game.log if e["day"] == day), None)
    if entry is None:
        return None
    d, dec = entry["day"], entry["decision"]
    who = game.leader
    crisis = f"‘{entry['event']['title']}’"
    if dec["freeform"]:
        lede = f"Confronted with {crisis} on Day {d}, {who} issued a direct order: “{dec['label']}”"
    elif dec["kind"] == "stall":
        lede = f"Confronted with {crisis} on Day {d}, {who} gave no order at all, commissioning a report instead"
    else:
        lede = f"Confronted with {crisis} on Day {d}, {who} chose to {_low(dec['label'])}"
    paras = [lede + "."]
    imm = {k: v for k, v in entry["immediate"].items() if k != "media"}
    if imm:
        paras.append("Within hours: " + ", ".join(_low(movement(s, n)) for s, n in sorted(imm.items(), key=lambda kv: -abs(kv[1]))) + ".")
    overnight = []
    for n in entry["notes"]:
        t = n["type"]
        if t == "delayed":
            overnight.append(f"{n['note']} — a consequence of the Day {n['from']} decision to {_low(n['source'])}.")
        elif t in ("eruption", "crisis", "resignation", "leak", "overreach", "ignored"):
            overnight.append(n["note"])
    if overnight:
        paras.append("Overnight: " + " ".join(overnight))
    if entry["collapse"]:
        from .engine import COLLAPSE
        paras.append(COLLAPSE[entry["collapse"]][1])
    tone_name, editorial = tone(entry["state"]["media"])
    paras.append(editorial)
    headline = dec["headline"]
    if entry["collapse"]:
        headline = {"approval": "LEADER TOPPLED", "stability": "THE COUNTRY FALLS APART", "treasury": "THE STATE IS BROKE",
                    "economy": "ECONOMY IN FREEFALL; GOVERNMENT FALLS"}[entry["collapse"]]
    paper = {"paper": game.scenario.paper, "morning_of": d + 1, "day": d, "headline": headline,
             "subhead": subhead(entry["totals"]), "story": paras, "tone": tone_name, "media": entry["state"]["media"],
             "totals": entry["totals"], "source": "template"}
    flav = game.flavor.get(f"paper:{d}")
    if flav:
        paper.update(headline=flav["headline"], story=[flav["story"]] + paras[1:], source="gemini")
    return paper


def best_headline(game) -> dict | None:
    """The most dramatic front page of the run (largest total swing)."""
    if not game.log:
        return None
    entry = max(game.log, key=lambda e: (sum(abs(v) for k, v in e["totals"].items() if k != "media"), -e["day"]))
    p = newspaper(game, entry["day"])
    return {"day": entry["day"], "headline": p["headline"], "subhead": p["subhead"]}
