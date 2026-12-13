"""Advisors (loyalty, memory, betrayal) and the newspaper (must match the event log)."""
import re

from conftest import play

from warroom.advisors import Council, describe_delta
from warroom.engine import Game
from warroom.media import best_headline, newspaper, subhead
from warroom.scenarios import get_scenario


def adv(game, aid):
    return game.council.advisors[aid]


# ------------------------------------------------------------------ advisors
def test_heeded_advisor_gains_loyalty_ignored_ones_lose_it(game):
    game.decide("force")
    assert adv(game, "general").loyalty > 55
    assert adv(game, "economist").loyalty < 55 and adv(game, "voice").loyalty < 55


def test_advisors_remember_every_decision(game):
    play(game, ["force", "people", "economy"])
    mem = adv(game, "voice").memory
    assert [m["day"] for m in mem] == [1, 2, 3]
    assert [m["heeded"] for m in mem] == [False, True, False]


def test_ignored_advisor_warns_after_three_days(game):
    play(game, ["force", "force", "people"])
    lines = next(a for a in game.advisor_arguments() if a["id"] == "economist")["lines"]
    assert adv(game, "economist").ignored_streak == 3
    assert any("3 days" in l for l in lines)


def test_advisor_resigns_after_being_ignored_five_times(game):
    play(game, ["force", "people", "force", "people", "force"])
    hale = adv(game, "economist")
    assert hale.status == "resigned" and hale.resigned_day == 5
    res = [n for n in game.log[4]["notes"] if n["type"] == "resignation"]
    assert res and "Hale" in res[0]["note"] and res[0]["effects"]


def test_hostile_advisor_leaks_every_night():
    c = Council()
    c.advisors["voice"].loyalty = 20
    leaks = c.overnight(3)
    assert len(leaks) == 1 and leaks[0]["advisor"] == "voice" and leaks[0]["effects"]["media"] < 0


def test_hostile_advisor_turns_on_you_in_dialogue(game):
    adv(game, "voice").loyalty = 20
    lines = next(a for a in game.advisor_arguments() if a["id"] == "voice")["lines"]
    assert any("not going to lie" in l for l in lines)


def test_resigned_advisor_stops_arguing(game):
    play(game, ["force", "people", "force", "people", "force"])
    hale = next(a for a in game.advisor_arguments() if a["id"] == "economist")
    assert hale["option_id"] is None and "Resigned on day 5" in hale["lines"][0]


def test_advisors_react_to_yesterdays_decision(game):
    game.decide("people")
    general = next(a for a in game.advisor_arguments() if a["id"] == "general")
    label = game.log[0]["decision"]["label"]
    assert label[:1].lower() + label[1:] in general["lines"][0]


def test_each_advisor_argues_for_their_own_doctrine(game):
    args = {a["id"]: a["option_id"] for a in game.advisor_arguments()}
    assert args == {"general": "force", "economist": "economy", "voice": "people"}


def test_advisor_dialogue_cites_live_state(game):
    game.state["treasury"] = 22
    hale = next(a for a in game.advisor_arguments() if a["id"] == "economist")
    assert any("22" in l for l in hale["lines"])


def test_describe_delta_picks_biggest_swing():
    assert describe_delta({"approval": -7, "economy": 2}) == "approval fell 7 points"
    assert describe_delta({"treasury": 1}) == "the treasury rose 1 point"


# ------------------------------------------------------------------ newspaper
def test_no_paper_before_first_decision(game):
    assert newspaper(game) is None


def test_headline_reports_the_real_decision(game):
    game.decide("force")
    p = newspaper(game)
    assert p["headline"] == "TROOPS SEAL THE PORT"
    assert "seal the port district with troops" in p["story"][0]
    assert p["paper"] == "The Halden Courier" and p["morning_of"] == 2


def test_paper_numbers_match_the_event_log(game):
    play(game, ["force", "economy", "people", "stall", "people"])
    for e in game.log:
        p = newspaper(game, e["day"])
        for stat_word, n in re.findall(r"(Approval|The economy|Stability|The treasury|Press sentiment) \w+(?: \w+)? (\d+)", p["subhead"]):
            key = {"Approval": "approval", "The economy": "economy", "Stability": "stability",
                   "The treasury": "treasury", "Press sentiment": "media"}[stat_word]
            assert abs(e["totals"][key]) == int(n)


def test_paper_reports_delayed_consequences_with_their_cause(game):
    play(game, ["force", "economy", "economy"])
    story = " ".join(newspaper(game, 3)["story"])
    assert "cordon" in story and "Day 1 decision to seal the port district with troops" in story


def test_stall_and_freeform_orders_are_reported_honestly(game):
    game.decide("stall")
    assert "gave no order" in newspaper(game)["story"][0]
    game.decide(weights={"people": 1}, text="Feed every family in the district")
    assert "“Feed every family in the district”" in newspaper(game)["story"][0]


def test_collapse_front_page():
    g = Game(get_scenario("crash"), 1)
    g.state["approval"] = 1
    g.decide("economy")  # unlimited cash for the banks: approval -3
    assert g.collapse == "approval"
    assert newspaper(g)["headline"] == "LEADER TOPPLED"


def test_media_tone_tracks_sentiment(game):
    game.state["media"] = 10
    game.decide("force")
    assert newspaper(game)["tone"] == "hostile"


def test_media_sentiment_moves_approval(game):
    game.state["media"] = 5
    game.decide("economy")
    drift = next(n for n in game.log[0]["notes"] if n["type"] == "drift")
    assert drift["effects"].get("approval", 0) < 0


def test_subhead_prefers_vital_gauges():
    assert subhead({"media": -9, "approval": 2}).startswith("Approval")


def test_best_headline_is_a_real_front_page(game):
    play(game, ["force", "people", "economy"])
    best = best_headline(game)
    assert best["headline"] in [e["decision"]["headline"] for e in game.log]
