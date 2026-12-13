"""Headless play: `python -m warroom.cli pandemic --seed 7 --policy smart` prints the morning papers.

Policies: random, force, economy, people, stall, rotate, smart (shores up the weakest gauge).
`--sweep N` plays N seeds per policy and prints survival statistics instead.
"""
from __future__ import annotations

import argparse
import random
import statistics

from .engine import VITAL, Game
from .media import newspaper
from .scenarios import PRESETS, get_scenario

STAT_OF = {"force": "stability", "economy": "economy", "people": "approval"}


def choose(game: Game, policy: str, rng: random.Random) -> str:
    opts = [o for o in game.event.options if o.id != "stall"]
    if policy == "random":
        return rng.choice(game.event.options).id
    if policy in STAT_OF or policy == "stall":
        return policy
    if policy == "rotate":
        return ("force", "economy", "people")[game.day % 3]
    # smart: score each option by how much it helps the weakest gauges, penalise long streaks
    def value(o):
        v = sum(n * (100 - game.state[s]) / 50 for s, n in o.effects.items() if s in VITAL)
        v += sum(n * (100 - game.state[s]) / 100 for d in o.later for s, n in d.effects.items() if s in VITAL)
        return v - (4 * game.streak[1] if game.streak[0] == o.kind else 0)
    return max(opts, key=value).id


def play(sid: str, seed: int, policy: str, verbose: bool = False) -> Game:
    game, rng = Game(get_scenario(sid), seed), random.Random(seed)
    while not game.over:
        game.decide(choose(game, policy, rng))
        if verbose:
            p = newspaper(game)
            print(f"Day {p['day']:>2} | {p['headline']:<50} | {p['subhead']}")
    return game


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scenario", nargs="?", default="pandemic", choices=sorted(PRESETS))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--policy", default="smart")
    ap.add_argument("--sweep", type=int, default=0)
    a = ap.parse_args()
    if a.sweep:
        for pol in ("random", "force", "economy", "people", "stall", "rotate", "smart"):
            games = [play(sid, s, pol) for sid in PRESETS for s in range(a.sweep)]
            days = [len(g.log) for g in games]
            alive = sum(not g.collapse for g in games)
            print(f"{pol:<8} survived {alive:>3}/{len(games)}  median day {statistics.median(days):>4}  "
                  f"mean score {statistics.mean(g.score() for g in games):5.1f}")
        return
    g = play(a.scenario, a.seed, a.policy, verbose=True)
    gr = g.grade()
    print(f"\n{gr['title']} — grade {gr['letter']} ({gr['score']}/100). {gr['epitaph']}")
    print("Final:", g.state)


if __name__ == "__main__":
    main()
