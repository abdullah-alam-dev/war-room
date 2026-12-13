import json
import random

import pytest
from conftest import play

from warroom.engine import DAYS, STATS, VITAL, Event, Game, Option, Scenario, condition_holds
from warroom.scenarios import E, PRESETS, S, get_scenario


def run(sid, seed, policy_seed):
    rng = random.Random(policy_seed)
    g = Game(get_scenario(sid), seed)
    while not g.over:
        g.decide(rng.choice(["force", "economy", "people", "stall"]))
    return g


# ------------------------------------------------------------------ determinism
@pytest.mark.parametrize("sid", sorted(PRESETS))
def test_same_seed_same_decisions_same_outcome(sid):
    a, b = run(sid, 99, 5), run(sid, 99, 5)
    assert a.log == b.log
    assert a.history == b.history
    assert a.state == b.state


def test_different_seed_changes_noise():
    choices = ["people"] * 3 + ["force"] * 3
    histories = {json.dumps(play(Game(get_scenario("crash"), s), choices).history) for s in range(6)}
    assert len(histories) > 1


def test_save_replays_to_identical_state(game):
    play(game, ["force", "economy", "people", "stall", "people"])
    clone = Game.from_dict(json.loads(json.dumps(game.to_dict())))
    assert clone.state == game.state and clone.day == game.day and clone.log == game.log


def test_tampered_save_is_rejected(game):
    play(game, ["force", "people"])
    data = game.to_dict()
    data["state"]["approval"] = 100
    with pytest.raises(ValueError):
        Game.from_dict(data)


# ------------------------------------------------------------------ bounds and flow
@pytest.mark.parametrize("seed", range(2))
def test_state_always_within_bounds(seed):
    g = run(["pandemic", "crash", "alien", "rogue_ai", "flood"][seed % 5], seed, seed)
    for snap in g.history:
        assert set(snap) == set(STATS)
        assert all(0 <= v <= 100 and isinstance(v, int) for v in snap.values())


def test_game_ends_after_fourteen_days_or_collapse():
    g = run("flood", 3, 3)
    assert g.over
    assert len(g.log) == DAYS or g.collapse in VITAL


def test_cannot_decide_after_game_over():
    g = run("alien", 1, 1)
    with pytest.raises(RuntimeError):
        g.decide("force")


def test_unknown_option_rejected(game):
    with pytest.raises(KeyError):
        game.decide("nuke")


def test_collapse_detected_when_vital_hits_zero(game):
    game.state["treasury"] = 1
    game.decide("people")  # every people option on day 1 costs treasury
    assert game.over and game.collapse == "treasury"
    assert game.log[-1]["collapse"] == "treasury"
    assert game.grade()["letter"] == "F"


def test_log_totals_equal_state_change(game):
    play(game, ["force", "economy", "people"])
    for i, e in enumerate(game.log):
        before, after = game.history[i], game.history[i + 1]
        assert e["totals"] == {k: after[k] - before[k] for k in STATS if after[k] != before[k]}
        assert e["state"] == after


# ------------------------------------------------------------------ delayed effects
def test_delayed_effect_is_scheduled_for_the_right_day(game):
    game.decide("force")  # Seal the port: @3 app-5 med-4
    q = [x for x in game.queue if x["from"] == 1 and "cordon" in x["note"]]
    assert q and q[0]["day"] == 4


def test_delayed_effect_fires_on_the_right_night(game):
    play(game, ["force", "economy", "economy"])  # day 1 consequence lands overnight into day 4
    fired = [(e["day"], n) for e in game.log for n in e["notes"] if n["type"] == "delayed" and n["from"] == 1]
    assert [d for d, _ in fired] == [3]
    assert fired[0][1]["due"] == 4
    assert "cordon" in fired[0][1]["note"]


def test_delayed_effect_actually_moves_state():
    sc = S("t", "T", "", "", "Paper", [E(f"Day {i}", "b", ("F", "F", "sta+1 ; @2 app-10 ~Boom"), ("E", "E", "eco+1"), ("P", "P", "app+1"))
                                       for i in range(14)])
    g = Game(sc, 0)
    g.decide("force")
    g.decide("economy")
    note = next(n for n in g.log[1]["notes"] if n["type"] == "delayed")
    assert note["note"] == "Boom" and note["effects"]["approval"] <= -9


# ------------------------------------------------------------------ escalation
def test_ignored_crisis_stays_open_and_compounds(game):
    game.decide("stall")
    assert game.escalation == 1 and len(game.open) == 1
    game.decide("people")
    nights = [n["note"] for e in game.log for n in e["notes"] if n["type"] == "crisis"]
    assert len(nights) == 2 and "night 1" in nights[0] and "night 2" in nights[1]


def test_ignored_crisis_damage_grows_each_night():
    sc = S("t", "T", "", "", "Paper", [E(f"Day {i}", "b", ("F", "F", "sta+1"), ("E", "E", "eco+1"), ("P", "P", "app+1"), pressure="app-4")
                                       for i in range(14)])
    g = Game(sc, 0)
    g.decide("stall")
    hits = []
    for _ in range(3):
        g.decide("economy")
        hits += [abs(n["effects"].get("approval", 0)) for n in g.log[-1]["notes"] if n["type"] in ("crisis", "eruption")]
    assert hits == sorted(hits) and hits[0] < hits[-1]


def test_ignored_crisis_erupts_and_closes(game):
    play(game, ["stall", "people", "force", "economy"])
    assert any(n["type"] == "eruption" for e in game.log for n in e["notes"])
    assert all(c["title"] != game.log[0]["event"]["title"] for c in game.open)


def test_escalation_amplifies_later_losses():
    def loss(stalls):
        sc = S("t", "T", "", "", "Paper", [E(f"Day {i}", "b", ("F", "F", "app-10"), ("E", "E", "eco+1"), ("P", "P", "app+1"), pressure="eco-0")
                                           for i in range(14)])
        g = Game(sc, 0)
        g.escalation = stalls
        g.decide("force")
        return g.log[0]["immediate"]["approval"]
    assert loss(3) < loss(0)


def test_doctrine_streak_overreaches(game):
    play(game, ["force", "force", "force"])
    assert game.streak == ("force", 3)
    assert any(n["type"] == "overreach" for n in game.log[-1]["notes"])


# ------------------------------------------------------------------ branching
def test_flag_branches_later_event(game):
    play(game, ["force", "economy", "economy"])
    assert "cordon" in game.flags and game.event.title == "The Cordon Breaks"


def test_other_flag_takes_other_branch():
    g = play(Game(get_scenario("pandemic"), 7), ["economy", "economy", "economy"])
    assert g.event.title == "They Knew"


def test_default_branch_without_flags():
    g = play(Game(get_scenario("pandemic"), 7), ["people", "people", "people"])
    assert g.event.title == "Every District Lit Up"


def test_condition_holds_syntax():
    assert condition_holds(None, set())
    assert condition_holds("a", {"a"}) and not condition_holds("a", set())
    assert condition_holds("!a", set()) and not condition_holds("!a", {"a"})
    assert condition_holds("a,!b", {"a"}) and not condition_holds("a,!b", {"a", "b"})


# ------------------------------------------------------------------ blended orders and grading
def test_blended_weights_split_effects(game):
    entry = game.decide(weights={"force": 1, "people": 1}, text="troops and a public briefing")
    assert entry["decision"]["weights"] == {"force": 0.5, "people": 0.5}
    assert entry["decision"]["freeform"] and entry["decision"]["label"] == "troops and a public briefing"


def test_grade_titles_and_letters():
    g = run("pandemic", 2, 2)
    gr = g.grade()
    assert gr["letter"] in "SABCDF" and 0 <= gr["score"] <= 100 and gr["title"] and gr["epitaph"]
    assert abs(sum(gr["doctrine"].values()) - 1) < 0.01


def test_scenario_roundtrip_dict():
    sc = get_scenario("alien")
    again = Scenario.from_dict(json.loads(json.dumps(sc.to_dict())))
    assert isinstance(again.days[0][0], Event) and isinstance(again.days[0][0].options[0], Option)
    assert again.to_dict() == sc.to_dict()
