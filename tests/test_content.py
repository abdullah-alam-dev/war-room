"""Scenarios, the effect DSL, free-text orders and custom decks."""
import pytest

from warroom.engine import KINDS, STATS, Game, interpret_order
from warroom.scenarios import PRESETS, custom_scenario, get_scenario, parse_fx


def test_five_complete_14_day_decks():
    assert set(PRESETS) == {"pandemic", "crash", "alien", "rogue_ai", "flood"}
    for sc in PRESETS.values():
        assert len(sc.days) == 14, sc.id
        _check_days(sc)


def _check_days(sc):
    for day in sc.days:
        assert day[-1].when is None, "last candidate of each day must be unconditional"
        for ev in day:
            assert ev.title and len(ev.brief) > 20
            assert [o.kind for o in ev.options] == [*KINDS, "stall"]
            for o in ev.options:
                assert set(o.effects) <= set(STATS)
                assert all(set(d.effects) <= set(STATS) and d.delay >= 1 and d.note for d in o.later)
            assert all(o.contains for o in ev.options[:3]) and not ev.options[3].contains


def test_every_deck_branches_on_flags_its_own_choices_set():
    for sc in PRESETS.values():
        assert any(len(day) > 1 for day in sc.days), sc.id
        _check_flags(sc)


def _check_flags(sc):
    sets = {f for day in sc.days for ev in day for o in ev.options for f in o.sets}
    for day in sc.days:
        for ev in day:
            for part in (ev.when or "").split(","):
                if part:
                    assert part.lstrip("!") in sets


def test_event_ids_unique_across_presets():
    ids = [ev.id for sc in PRESETS.values() for day in sc.days for ev in day]
    assert len(ids) == len(set(ids))


def test_parse_fx_full_grammar():
    fx, later, sets, contains = parse_fx("sta+4 eco-6 +cordon ; @3 app-5 med-4 ~Families riot")
    assert fx == {"stability": 4, "economy": -6} and sets == ["cordon"] and contains
    assert later[0].delay == 3 and later[0].effects == {"approval": -5, "media": -4} and later[0].note == "Families riot"


def test_parse_fx_open_flag_and_errors():
    assert parse_fx("app+1 open")[3] is False
    with pytest.raises(ValueError):
        parse_fx("happiness+9")


def test_get_scenario_returns_independent_copies():
    a, b = get_scenario("flood"), get_scenario("flood")
    a.days[0][0].title = "changed"
    assert b.days[0][0].title != "changed"


# ------------------------------------------------------------------ custom decks
CUSTOM_CASES = [
    ("a pandemic hits my city", "Patient Zero"),
    ("a rogue AI has seized the power grid", "I Am Optimising"),
    ("first contact: an alien signal just arrived", "03:17"),
    ("the stock market crashed overnight", "Freefall"),
    ("a hurricane is about to flood the coast", "Two Metres Over"),
]


def test_custom_sentence_maps_to_matching_deck():
    for sentence, deck_title in CUSTOM_CASES:
        sc = custom_scenario(sentence)
        assert sc.custom and sc.id == "custom"
        assert sc.days[0][0].title == deck_title
        assert sc.days[0][0].brief.lower().startswith(sentence.lower()[:12])


def test_custom_sentence_without_theme_uses_generic_deck():
    sc = custom_scenario("the volcano under the capital is waking up")
    assert sc.days[0][0].title == "First Reports"
    assert "The volcano under the capital is waking up" in sc.days[0][0].brief
    assert len(sc.days) == 14
    g = Game(sc, 1)
    while not g.over:
        g.decide("people")
    assert g.log


def test_custom_scenario_survives_save_roundtrip():
    g = Game(custom_scenario("giant ants are eating the wheat"), 3)
    g.decide("force")
    assert Game.from_dict(g.to_dict()).state == g.state


# ------------------------------------------------------------------ free-text orders
ORDER_CASES = [
    ("send in the troops and impose a curfew", "force"),
    ("protect the markets and cut taxes for business", "economy"),
    ("tell the public the truth and help the families", "people"),
    ("wait and commission a report", "stall"),
    ("purple elephants dance", "stall"),
]


def test_interpret_order_intent():
    ev = get_scenario("pandemic").days[0][0]
    for order, expected in ORDER_CASES:
        w = interpret_order(order, ev)
        assert max(w, key=w.get) == expected, order
        assert abs(sum(w.values()) - 1) < 0.01


def test_interpret_order_blends_mixed_orders():
    ev = get_scenario("pandemic").days[0][0]
    w = interpret_order("seal the port with troops but give free testing to the public", ev)
    assert {"force", "people"} <= set(w)


def test_interpret_order_uses_option_label_words():
    ev = get_scenario("flood").days[2][0]  # The Bridges
    w = interpret_order("pontoon bridges overnight", ev)
    assert max(w, key=w.get) == "force"
