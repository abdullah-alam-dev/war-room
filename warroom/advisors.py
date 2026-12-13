"""The three advisors: personalities, hidden priorities, memory, loyalty, betrayal.

Each advisor champions one doctrine (force / economy / people). They remember every
decision you made, whether you listened to them, and what it did to the country.
Ignore one long enough and they turn hostile (leaking to the press every night),
then resign — taking a chunk of the country's confidence with them.
"""
from __future__ import annotations

import random

STAT_WORDS = {"approval": "approval", "economy": "the economy", "stability": "stability",
              "treasury": "the treasury", "media": "press sentiment"}

PROFILES = {
    "general": {
        "kind": "force", "watch": ("stability", "approval"), "name": "Gen. Ilse Varga", "role": "Chief of Defence", "rival": "voice",
        "hidden": "stability",
        "secret": "Varga had emergency-powers decrees drafted on day one. Every point of stability bought her another signature.",
        "resign_fx": {"stability": -9, "media": -4},
        "leak_fx": {"stability": -2, "media": -3},
        "intro": "Varga. Thirty years in uniform. I don't do panic and I don't do speeches.",
        "pitch": ["My recommendation: {label}. Today. Not after another meeting.",
                  "{Label}. Clear orders, clear lines, no improvising.",
                  "We {label}. Hesitation is the only thing that gets people killed faster than bullets."],
        "state": {"stability_low": "Stability is at {stability}. The streets can smell weakness.",
                  "stability_high": "Stability is holding at {stability}. Let's not hand that back.",
                  "open": "We have {open} unresolved fires. Fires don't negotiate.",
                  "default": "Every hour we argue, the other side moves."},
        "jab": ["{rival} wants to {rival_label}. Lovely. It won't stop a mob.",
                "With respect to {rival}: hope is not a perimeter.",
                "{rival}'s plan reads beautifully. So did every surrender I've ever witnessed."],
        "heeded_good": "Yesterday's order held — {delta}. That is what decisiveness buys.",
        "heeded_bad": "We took my line yesterday and {delta}. I own that. We hold the line anyway.",
        "ignored_bad": "You chose to {last} yesterday, and {delta}. I warned you.",
        "ignored_good": "You chose to {last} and {delta}. Fine. You got lucky. Luck is not a strategy.",
        "warning": "That's {n} days straight you've overruled me. My resignation letter is drafted. Don't make me sign it.",
        "hostile": "I've stopped expecting you to listen. Someone in this building has to plan for what comes after you.",
        "farewell": "I serve the country, not this office.",
    },
    "economist": {
        "kind": "economy", "watch": ("economy", "treasury"), "name": "Dr. Felix Hale", "role": "Treasury Secretary", "rival": "general",
        "hidden": "treasury",
        "secret": "Hale was quietly protecting a reserve earmarked to bail out Corran Mutual — the bank that still pays his pension.",
        "resign_fx": {"economy": -8, "media": -3},
        "leak_fx": {"economy": -2, "media": -3},
        "intro": "Hale, Treasury. I'll be the one in the room who can count.",
        "pitch": ["The numbers say: {label}. The numbers don't care about our feelings.",
                  "I'm recommending we {label}. It's boring. Boring is what survives.",
                  "{Label}. Protect the base and everything else can be rebuilt."],
        "state": {"treasury_low": "Reserves are at {treasury}. We are one bad day from printing money.",
                  "economy_low": "The economy is at {economy}. A frightened market is a self-fulfilling prophecy.",
                  "open": "{open} unresolved crises are already priced in. Badly.",
                  "default": "Markets open in six hours. They'll read whatever we do as a signal."},
        "jab": ["{rival} wants to {rival_label}. Has anyone costed that? I have. We can't afford it.",
                "{rival}'s instinct is admirable and ruinously expensive.",
                "Every crisis looks like a nail to {rival}. Nails are cheap. Rebuilding isn't."],
        "heeded_good": "Yesterday was the prudent call — {delta}. Prudence compounds.",
        "heeded_bad": "We followed my advice and {delta}. Short-term pain. I stand by the model.",
        "ignored_bad": "You decided to {last}. Result: {delta}. I'll send you the invoice.",
        "ignored_good": "You chose to {last} and {delta}. I'll concede the point. The bill comes later — it always does.",
        "warning": "{n} days of being overruled. The bond markets notice when a Treasury Secretary stops being listened to. So do I.",
        "hostile": "I've been taking calls from people who'd like to know how stable your government is. I've been honest.",
        "farewell": "I won't put my name to the bankruptcy of a nation.",
    },
    "voice": {
        "kind": "people", "watch": ("approval", "media"), "name": "Rosa Amari", "role": "People's Voice", "rival": "economist",
        "hidden": "approval",
        "secret": "Amari was building a movement. If you'd fallen, she had the speech written — and the signatures to replace you.",
        "resign_fx": {"approval": -9, "media": -5},
        "leak_fx": {"approval": -2, "media": -4},
        "intro": "Rosa Amari. I'm here because somebody in this room needs to remember there are people outside it.",
        "pitch": ["We {label}. People will forgive mistakes. They won't forgive contempt.",
                  "My ask is simple: {label}. Trust is the only resource that doesn't run out — until it does.",
                  "{Label}. Go to them before they come to us."],
        "state": {"approval_low": "Approval is at {approval}. That's not a number — that's a crowd forming.",
                  "media_low": "The press is turning: sentiment at {media}. They're writing the story without us.",
                  "open": "We've left {open} crises burning. Families are living inside those fires.",
                  "default": "Out there, people are deciding tonight whether they still believe us."},
        "jab": ["{rival} wants to {rival_label}. Ask the families on my phone lines what they think of spreadsheets.",
                "{rival} is measuring the wrong thing again.",
                "I've heard {rival}'s plan. It treats people like a rounding error."],
        "heeded_good": "You listened yesterday and {delta}. That's trust. Spend it wisely.",
        "heeded_bad": "We did the decent thing and {delta}. I'd do it again — and so should you.",
        "ignored_bad": "You chose to {last}. {Delta}. The people noticed who you listened to.",
        "ignored_good": "You chose to {last} and {delta}. Good. But don't mistake quiet for consent.",
        "warning": "{n} days running you've shut me out. People ask me why I'm still here. I'm running out of answers.",
        "hostile": "I'm not going to lie to the people for you anymore. They deserve to know what happens in this room.",
        "farewell": "If you won't stand with them, I'll stand with them without you.",
    },
}


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def _low(s: str) -> str:
    return s[:1].lower() + s[1:] if s and not s[:2].isupper() else s


def describe_delta(totals: dict) -> str:
    """'approval fell 7 points' — the single biggest swing of a day."""
    vital = {k: v for k, v in totals.items() if k != "media"} or totals
    if not vital:
        return "nothing moved at all"
    stat, v = max(vital.items(), key=lambda kv: (abs(kv[1]), kv[0]))
    return f"{STAT_WORDS[stat]} {'rose' if v > 0 else 'fell'} {abs(v)} point{'s' if abs(v) != 1 else ''}"


class Advisor:
    def __init__(self, aid: str):
        self.id, self.p = aid, PROFILES[aid]
        self.kind, self.name, self.role = self.p["kind"], self.p["name"], self.p["role"]
        self.loyalty = 55
        self.ignored_streak = 0
        self.memory: list[dict] = []
        self.resigned_day: int | None = None

    @property
    def status(self) -> str:
        if self.resigned_day:
            return "resigned"
        if self.loyalty < 25:
            return "hostile"
        if self.loyalty < 40 or self.ignored_streak >= 3:
            return "frustrated"
        return "loyal" if self.loyalty >= 60 else "uneasy"

    @property
    def mood(self) -> str:
        return {"resigned": "gone", "hostile": "seething", "frustrated": "bristling",
                "uneasy": "guarded", "loyal": "confident"}[self.status]

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "role": self.role, "kind": self.kind, "loyalty": self.loyalty,
                "status": self.status, "mood": self.mood, "ignored_streak": self.ignored_streak,
                "resigned_day": self.resigned_day, "heeded": sum(m["heeded"] for m in self.memory),
                "ignored": sum(not m["heeded"] for m in self.memory)}


class Council:
    def __init__(self):
        self.advisors = {aid: Advisor(aid) for aid in PROFILES}

    def active(self) -> list[Advisor]:
        return [a for a in self.advisors.values() if not a.resigned_day]

    def react(self, day: int, kind_weights: dict, label: str, before: dict, after: dict) -> list[dict]:
        """Update loyalty and memory after a decision. Returns incidents (resignations) for the engine."""
        incidents = []
        for a in self.active():
            heeded = kind_weights.get(a.kind, 0) >= 0.5
            hidden = a.p["hidden"]
            shift = after[hidden] - before[hidden]
            a.loyalty += 8 if heeded else -7
            a.loyalty += 3 if shift >= 3 else (-3 if shift <= -3 else 0)   # the hidden agenda
            a.loyalty = max(0, min(100, a.loyalty))
            a.ignored_streak = 0 if heeded else a.ignored_streak + 1
            a.memory.append({"day": day, "label": label, "heeded": heeded, "hidden_shift": shift})
            if a.loyalty <= 10 or a.ignored_streak >= 5:
                a.resigned_day = day
                incidents.append({"type": "resignation", "advisor": a.id, "effects": dict(a.p["resign_fx"]),
                                  "note": f"{a.name} resigns: “{a.p['farewell']}”"})
        return incidents

    def overnight(self, day: int) -> list[dict]:
        return [{"type": "leak", "advisor": a.id, "effects": dict(a.p["leak_fx"]),
                 "note": f"{a.name} is briefing against you. Cabinet secrets appear in the morning papers."}
                for a in self.active() if a.status == "hostile"]

    def arguments(self, event, state: dict, day: int, last: dict | None, open_count: int, rng: random.Random) -> list[dict]:
        """Each advisor's case for today's event — built from their memory, the live state and their rival."""
        by_kind = {o.kind: o for o in event.options}
        out = []
        for a in self.advisors.values():
            p = a.p
            opt = by_kind.get(a.kind)
            if a.resigned_day:
                out.append({**a.to_dict(), "option_id": None, "lines": [f"Resigned on day {a.resigned_day}: “{p['farewell']}”"]})
                continue
            lines = []
            if last is None:
                lines.append(p["intro"])
            else:
                mem = a.memory[-1]
                # each advisor judges yesterday by the gauges they actually care about
                mine = {k: v for k, v in last["totals"].items() if k in p["watch"]}
                delta = describe_delta(mine) if mine else f"{STAT_WORDS[p['watch'][0]]} didn't move an inch"
                good = sum(mine.values()) >= 0
                key = ("heeded_" if mem["heeded"] else "ignored_") + ("good" if good else "bad")
                lines.append(p[key].format(delta=delta, Delta=_cap(delta), last=_low(last["decision"]["label"])))
            if a.status == "hostile":
                lines.append(p["hostile"])
            elif a.ignored_streak >= 3:
                lines.append(p["warning"].format(n=a.ignored_streak))
            lines.append(rng.choice(p["pitch"]).format(label=_low(opt.label), Label=_cap(opt.label)))
            # live-state rationale
            st = p["state"]
            fmt = dict(state, open=open_count)
            if "stability_low" in st and state["stability"] < 40:
                lines.append(st["stability_low"].format(**fmt))
            elif "treasury_low" in st and state["treasury"] < 40:
                lines.append(st["treasury_low"].format(**fmt))
            elif "economy_low" in st and state["economy"] < 40:
                lines.append(st["economy_low"].format(**fmt))
            elif "approval_low" in st and state["approval"] < 40:
                lines.append(st["approval_low"].format(**fmt))
            elif "media_low" in st and state["media"] < 35:
                lines.append(st["media_low"].format(**fmt))
            elif open_count:
                lines.append(st["open"].format(**fmt))
            elif "stability_high" in st and state["stability"] > 70:
                lines.append(st["stability_high"].format(**fmt))
            else:
                lines.append(st["default"])
            rival = self.advisors[p["rival"]]
            if not rival.resigned_day:
                r_opt = by_kind.get(rival.kind)
                lines.append(rng.choice(p["jab"]).format(rival=rival.name.split()[-1], rival_label=_low(r_opt.label)))
            out.append({**a.to_dict(), "option_id": opt.id, "lines": lines})
        return out

    def declassified(self) -> list[dict]:
        return [{"id": a.id, "name": a.name, "hidden": a.p["hidden"], "secret": a.p["secret"]} for a in self.advisors.values()]
