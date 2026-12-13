"""WAR ROOM game engine.

World state, decision resolution (immediate + delayed effects), escalation of
ignored crises, overnight feedback loops, collapse detection and final grading.

Everything here is deterministic: all randomness comes from RNGs seeded with
``f"{seed}:{day}:{purpose}"`` so the same seed + same decisions always
reproduce the same game, byte for byte.
"""
from __future__ import annotations

import random
from dataclasses import asdict, dataclass, field

from .advisors import Council

STATS = ("approval", "economy", "stability", "treasury", "media")
VITAL = ("approval", "economy", "stability", "treasury")
KINDS = ("force", "economy", "people")
START = {"approval": 55, "economy": 55, "stability": 55, "treasury": 55, "media": 50}
DAYS = 14
ERUPT_AGE = 3  # an ignored crisis compounds for this many nights, then erupts

COLLAPSE = {
    "approval": ("Deposed", "The public turned on you. Crowds took the square and the cabinet voted you out by sundown."),
    "stability": ("Chaos Agent", "Order dissolved. Rival factions carved up the capital while you were still in the briefing room."),
    "treasury": ("Bankrupt", "The treasury ran dry. Soldiers went unpaid, then went home."),
    "economy": ("Ruin", "The economy seized. Factories shuttered, the currency died, and you fell with it."),
}
TITLES = {
    "Saviour": "History will build statues. You held the line and kept your soul.",
    "Iron Fist": "The country survived. Whether it forgave you is another question.",
    "The Accountant": "The books balanced. The people noticed what it cost them.",
    "The Bleeding Heart": "You chose people over prudence every time — and somehow it held.",
    "The Ditherer": "You survived by never quite deciding. Historians are still waiting for a decision.",
    "Chaos Agent": "Fourteen days of lurching from fire to fire. The country lived in spite of you.",
    "The Survivor": "Not glorious. Not a disaster. You were still standing on day fourteen.",
}


def clamp(v: float) -> int:
    return max(0, min(100, int(round(v))))


@dataclass
class Delayed:
    delay: int
    effects: dict
    note: str


@dataclass
class Option:
    id: str
    kind: str
    label: str
    headline: str
    effects: dict
    later: list = field(default_factory=list)
    sets: list = field(default_factory=list)
    contains: bool = True


@dataclass
class Event:
    id: str
    title: str
    brief: str
    options: list
    pressure: dict
    when: str | None = None

    def option(self, oid: str) -> Option:
        for o in self.options:
            if o.id == oid:
                return o
        raise KeyError(f"unknown option {oid!r} for event {self.id!r}")


@dataclass
class Scenario:
    id: str
    name: str
    tagline: str
    premise: str
    paper: str
    days: list  # list[list[Event]] — candidates per day, first matching `when` wins
    custom: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Scenario":
        def opt(o):
            return Option(**{**o, "later": [Delayed(**x) for x in o.get("later", [])]})

        days = [[Event(**{**e, "options": [opt(o) for o in e["options"]]}) for e in day] for day in d["days"]]
        return cls(**{**d, "days": days})


def condition_holds(when: str | None, flags: set) -> bool:
    if not when:
        return True
    for part in when.split(","):
        part = part.strip()
        if part.startswith("!") and part[1:] in flags:
            return False
        if not part.startswith("!") and part not in flags:
            return False
    return True


class Game:
    def __init__(self, scenario: Scenario, seed: int = 0, leader: str = "The Leader"):
        self.scenario, self.seed, self.leader = scenario, int(seed), leader
        self.state = dict(START)
        self.day = 1
        self.flags: set[str] = set()
        self.queue: list[dict] = []        # scheduled delayed effects
        self.open: list[dict] = []         # ignored crises still burning
        self.escalation = 0
        self.streak = ("", 0)              # (kind, consecutive count)
        self.log: list[dict] = []
        self.decisions: list[dict] = []    # replayable record
        self.history = [dict(self.state)]
        self.over = False
        self.collapse: str | None = None
        self.flavor: dict = {}             # optional AI-written text, keyed by "kind:day"
        self.council = Council()
        self.event = self._pick_event()

    # ------------------------------------------------------------------ helpers
    def rng(self, purpose: str, day: int | None = None) -> random.Random:
        return random.Random(f"{self.seed}:{day or self.day}:{purpose}")

    def _pick_event(self) -> Event:
        for ev in self.scenario.days[self.day - 1]:
            if condition_holds(ev.when, self.flags):
                return ev
        return self.scenario.days[self.day - 1][-1]

    def _apply(self, effects: dict, neg_mult: float = 1.0, scale: float = 1.0, noise: random.Random | None = None, pos_mult: float = 1.0) -> dict:
        changes = {}
        for stat, v in effects.items():
            v = v * scale
            v *= neg_mult if v < 0 else pos_mult
            if noise and v:
                v += noise.choice((-1, 0, 0, 1))
            before = self.state[stat]
            self.state[stat] = clamp(before + v)
            if self.state[stat] != before:
                changes[stat] = self.state[stat] - before
        return changes

    @staticmethod
    def _merge(total: dict, changes: dict) -> None:
        for k, v in changes.items():
            total[k] = total.get(k, 0) + v

    # --------------------------------------------------------------- decisions
    def decide(self, option_id: str | None = None, weights: dict | None = None, text: str | None = None) -> dict:
        """Resolve today's decision. Pass an option id, or blend weights (from a free-text order)."""
        if self.over:
            raise RuntimeError("game is over")
        if weights is None:
            if option_id is None:
                raise ValueError("need option_id or weights")
            self.event.option(option_id)  # validate
            weights = {option_id: 1.0}
        weights = {k: float(v) for k, v in weights.items() if v > 0}
        total_w = sum(weights.values()) or 1.0
        weights = {k: v / total_w for k, v in sorted(weights.items())}
        for oid in weights:
            self.event.option(oid)
        self.decisions.append({"day": self.day, "weights": weights, "text": text})
        return self._resolve(weights, text)

    def _resolve(self, weights: dict, text: str | None) -> dict:
        ev, day = self.event, self.day
        before = dict(self.state)
        main = self.event.option(max(weights, key=lambda k: (weights[k], k)))
        kind = main.kind
        kind_weights: dict = {}
        for oid, w in weights.items():
            k = ev.option(oid).kind
            kind_weights[k] = kind_weights.get(k, 0) + w

        # compounding: repeating the same doctrine breeds backlash; ignored crises raise the stakes
        n = self.streak[1] + 1 if self.streak[0] == kind else 1
        self.streak = (kind, n)
        overreach = 1 + 0.25 * max(0, n - 2) if kind in KINDS else 1.0
        neg_mult = (1 + 0.12 * self.escalation) * overreach

        immediate: dict = {}
        noise = self.rng("noise")
        contained = 0.0
        for oid, w in weights.items():
            opt = ev.option(oid)
            self._merge(immediate, self._apply(opt.effects, neg_mult, w, noise, pos_mult=1 / overreach))
            for d in opt.later:
                self.queue.append({"day": day + d.delay, "effects": {k: round(v * w * (overreach if v < 0 else 1), 1) for k, v in d.effects.items()},
                                   "note": d.note, "from": day, "source": opt.label})
            if w >= 0.5:
                self.flags.update(opt.sets)
            contained += w if opt.contains else 0
        notes: list[dict] = []
        if overreach > 1:
            notes.append({"type": "overreach", "note": f"Day {n} in a row of the same playbook: diminishing returns, compounding backlash (x{overreach:.2f}).", "effects": {}})
        if contained < 0.5:
            self.escalation += 1
            self.open.append({"title": ev.title, "pressure": dict(ev.pressure), "age": 0, "from": day})
            notes.append({"type": "ignored", "note": f"'{ev.title}' was left unresolved. It will compound every night.", "effects": {}})

        # media reacts to the decision itself
        bias = {"force": -3, "economy": -1, "people": 2, "stall": -4}
        m = sum(bias.get(k, 0) * w for k, w in kind_weights.items()) + 0.4 * immediate.get("approval", 0)
        self._merge(immediate, self._apply({"media": m}))

        # advisors judge the decision
        after_decision = dict(self.state)
        for inc in self.council.react(day, kind_weights, text or main.label, before, after_decision):
            inc["effects"] = self._apply(inc["effects"])
            notes.append(inc)

        notes += self._overnight(day + 1)
        totals = {k: self.state[k] - before[k] for k in STATS if self.state[k] != before[k]}
        label = text.strip()[:90] if text else main.label
        entry = {
            "day": day, "event": {"id": ev.id, "title": ev.title},
            "decision": {"label": label, "kind": kind if contained >= 0.5 or kind == "stall" else "stall",
                         "headline": main.headline if contained >= 0.5 or kind == "stall" else f"ORDERS FAIL TO MEET {ev.title.upper()}",
                         "weights": weights, "freeform": bool(text)},
            "immediate": immediate, "notes": notes, "totals": totals, "state": dict(self.state), "collapse": None,
        }
        self.history.append(dict(self.state))
        self.log.append(entry)

        dead = [s for s in VITAL if self.state[s] <= 0]
        if dead:
            self.over, self.collapse = True, dead[0]
            entry["collapse"] = dead[0]
        elif day >= DAYS:
            self.over = True
        else:
            self.day += 1
            self.event = self._pick_event()
        return entry

    def _overnight(self, next_day: int) -> list[dict]:
        notes = []

        def note(kind, text, effects, **extra):
            ch = self._apply(effects)
            notes.append({"type": kind, "note": text, "effects": ch, **extra})

        # 1. delayed consequences come due
        due = [q for q in self.queue if q["day"] == next_day]
        self.queue = [q for q in self.queue if q["day"] != next_day]
        for q in due:
            note("delayed", q["note"], q["effects"], due=next_day, **{"from": q["from"], "source": q["source"]})
        # 2. ignored crises compound, then erupt
        still = []
        for c in self.open:
            c["age"] += 1
            if c["age"] >= ERUPT_AGE:
                note("eruption", f"'{c['title']}' erupts after {c['age']} nights of neglect.", {k: v * 2.5 for k, v in c["pressure"].items()})
            else:
                note("crisis", f"'{c['title']}' is still burning (night {c['age']}).", {k: v * (1 + 0.5 * c["age"]) for k, v in c["pressure"].items()})
                still.append(c)
        self.open = still
        # 3. hostile advisors leak
        for inc in self.council.overnight(next_day - 1):
            note(inc["type"], inc["note"], inc["effects"])
        # 4. the country's feedback loops
        s = self.state
        loops = {
            "approval": (s["media"] - 50) / 9 - (2 if s["stability"] < 30 else 0) - (1 if next_day > 5 else 0),
            "treasury": (s["economy"] - 55) / 10 - 1.5,
            "economy": (-2 if s["stability"] < 35 else (1 if s["stability"] > 70 else 0)) - (1 if next_day > 8 else 0),
            "stability": (-2 if s["approval"] < 30 else 0) - (1 if next_day > 3 else 0) - (1 if next_day > 9 else 0),
            "media": (50 - s["media"]) * 0.15,
        }
        loops = {k: v for k, v in loops.items() if round(v)}
        if loops:
            note("drift", "Overnight, the country moves on its own.", loops)
        return notes

    # ------------------------------------------------------------------ outputs
    def doctrine(self) -> dict:
        tally = {k: 0 for k in (*KINDS, "stall")}
        for e in self.log:
            tally[e["decision"]["kind"]] += 1
        n = max(1, len(self.log))
        return {k: round(v / n, 3) for k, v in tally.items()}

    def score(self) -> int:
        s = self.state
        base = 0.3 * s["approval"] + 0.25 * s["stability"] + 0.25 * s["economy"] + 0.2 * s["treasury"]
        if self.collapse:
            return min(34, int(round(base * 0.3 + 25 * len(self.log) / DAYS)))  # collapse is always an F
        loyal = len(self.council.active())  # a cabinet that still serves you is part of the verdict
        return int(round(max(0, min(100, 15 + base + 4 * loyal - 2 * len(self.open)))))

    def grade(self) -> dict:
        score = self.score()
        letter = next(l for t, l in ((85, "S"), (72, "A"), (60, "B"), (48, "C"), (35, "D"), (-1, "F")) if score >= t)
        doc = self.doctrine()
        if self.collapse:
            title, epitaph = COLLAPSE[self.collapse]
        elif score >= 72:
            title = "Saviour"
        elif doc["force"] >= 0.4:
            title = "Iron Fist"
        elif doc["economy"] >= 0.4:
            title = "The Accountant"
        elif doc["people"] >= 0.4:
            title = "The Bleeding Heart"
        elif doc["stall"] >= 0.3:
            title = "The Ditherer"
        elif score < 45:
            title = "Chaos Agent"
        else:
            title = "The Survivor"
        if not self.collapse:
            epitaph = TITLES[title]
        return {"title": title, "letter": letter, "score": score, "epitaph": epitaph, "doctrine": doc,
                "survived": not self.collapse, "days": len(self.log), "collapse": self.collapse}

    def advisor_arguments(self) -> list[dict]:
        last = self.log[-1] if self.log else None
        args = self.council.arguments(self.event, self.state, self.day, last, len(self.open), self.rng("advisors"))
        for a in args:
            lines = self.flavor.get(f"advisor:{self.day}:{a['id']}")
            if lines and a["option_id"]:
                a["lines"], a["source"] = lines, "gemini"
        return args

    def view(self) -> dict:
        """Everything the war room screen needs, nothing it shouldn't know (flags, queue contents)."""
        ev = self.event
        return {
            "scenario": {"id": self.scenario.id, "name": self.scenario.name, "tagline": self.scenario.tagline,
                         "premise": self.scenario.premise, "paper": self.scenario.paper},
            "leader": self.leader, "seed": self.seed, "day": self.day, "days": DAYS, "over": self.over,
            "collapse": self.collapse, "state": dict(self.state), "history": self.history,
            "escalation": self.escalation, "streak": {"kind": self.streak[0], "count": self.streak[1]},
            "open_crises": [{"title": c["title"], "age": c["age"]} for c in self.open],
            "pending_consequences": len(self.queue),
            "event": None if self.over else {
                "id": ev.id, "title": ev.title, "brief": ev.brief,
                "options": [{"id": o.id, "kind": o.kind, "label": o.label, "contains": o.contains} for o in ev.options]},
            "advisors": self.advisor_arguments() if not self.over else [a.to_dict() for a in self.council.advisors.values()],
            "timeline": [{"day": e["day"], "title": e["event"]["title"], "kind": e["decision"]["kind"], "label": e["decision"]["label"],
                          "headline": e["decision"]["headline"], "totals": e["totals"], "collapse": e["collapse"]} for e in self.log],
        }

    # -------------------------------------------------------------- persistence
    def to_dict(self) -> dict:
        return {"version": 1, "seed": self.seed, "leader": self.leader, "decisions": self.decisions,
                "flavor": self.flavor, "scenario": self.scenario.to_dict(), "state": dict(self.state), "day": self.day}

    @classmethod
    def from_dict(cls, data: dict) -> "Game":
        """Rebuild a game by replaying its decisions — saves double as determinism proofs."""
        g = cls(Scenario.from_dict(data["scenario"]), data["seed"], data.get("leader", "The Leader"))
        for d in data["decisions"]:
            g.decisions.append(d)
            g._resolve(d["weights"], d.get("text"))
        g.flavor = data.get("flavor", {})
        if data.get("state") and data["state"] != g.state:
            raise ValueError("save file does not replay to the recorded state (tampered or incompatible)")
        return g

# ------------------------------------------------------------------ free-text orders
INTENT_WORDS = {
    "force": "troops army military soldiers police arrest arrests curfew force forces martial seal lockdown quarantine blockade "
             "deploy guard guards secure crackdown crack ban seize seizure shut destroy raid raids enforce order command "
             "disperse jail detain border borders shoot strike defend defence defense weapons navy patrol patrols classify",
    "economy": "money market markets bank banks economy economic budget bond bonds tax taxes fund funds invest investment business "
               "businesses trade stimulus bailout loan loans cost costs cut cuts austerity insurance private company companies "
               "contract contracts sell price prices subsidy subsidise subsidize pay profit reserves jobs industry rates interest",
    "people": "help aid people public community communities volunteer volunteers care shelter shelters food hospital hospitals "
              "doctor doctors nurse nurses protect rescue evacuate evacuation transparent transparency truth tell honest listen talk "
              "talks negotiate peace welfare compassion citizens families vote dialogue apologise apologize speak address meet "
              "publish open free support comfort heal",
    "stall": "wait nothing delay ignore report study committee later monitor observe postpone pause",
}
_STOP = set("the a an and or to of in on for with by at our we all every this that it its from into as be is are now then".split())


def interpret_order(text: str, event: Event) -> dict:
    """Keyword/intent matching: map a typed order onto a weighted blend of today's options.

    Each option scores 1 point per doctrine keyword and 2 per word it shares with the option's
    own label. Options under a quarter of the top score are dropped; unrecognised orders stall.
    """
    import re
    words = re.findall(r"[a-z]+", text.lower())
    vocab = {k: set(v.split()) for k, v in INTENT_WORDS.items()}
    scores = {}
    for o in event.options:
        label_words = set(re.findall(r"[a-z]+", o.label.lower())) - _STOP
        s = sum(1 for w in words if w in vocab[o.kind]) + 2 * sum(1 for w in set(words) - _STOP if w in label_words)
        if s:
            scores[o.id] = s
    if not scores:
        return {"stall": 1.0}
    top = max(scores.values())
    kept = {k: v for k, v in scores.items() if v >= top * 0.25 and (k != "stall" or v == top)}
    total = sum(kept.values())
    return {k: round(v / total, 3) for k, v in sorted(kept.items())}
