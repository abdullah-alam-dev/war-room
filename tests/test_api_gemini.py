"""API smoke tests (FastAPI TestClient) and the optional Gemini layer with a fake transport."""
import json

import pytest
from fastapi.testclient import TestClient

import app as server
from warroom import gemini
from warroom.engine import Game
from warroom.scenarios import get_scenario


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "SAVE_DIR", tmp_path)
    return TestClient(server.app)


def new(client, **kw):
    r = client.post("/api/games", json={"scenario": "pandemic", "seed": 7, **kw})
    assert r.status_code == 200, r.text
    return r.json()


def test_index_serves_the_war_room(client):
    r = client.get("/")
    assert r.status_code == 200 and "WAR <span>ROOM</span>" in r.text


def test_scenarios_listed(client):
    data = client.get("/api/scenarios").json()
    assert len(data["scenarios"]) == 5 and data["gemini"] is False


def test_start_preset_game(client):
    g = new(client)
    assert g["day"] == 1 and g["event"]["title"] == "Patient Zero" and len(g["advisors"]) == 3
    assert g["newspaper"] is None and g["source"] == "preset"


def test_start_custom_game_from_one_sentence(client):
    g = new(client, prompt="a rogue AI has seized the power grid")
    assert g["scenario"]["id"] == "custom" and g["source"] == "template"
    assert g["event"]["title"] == "I Am Optimising"


def test_unknown_scenario_400(client):
    assert client.post("/api/games", json={"scenario": "zombies"}).status_code == 400


def test_decide_option_and_get_newspaper(client):
    g = new(client)
    r = client.post(f"/api/games/{g['id']}/decide", json={"option_id": "force"}).json()
    assert r["day"] == 2 and r["entry"]["decision"]["headline"] == "TROOPS SEAL THE PORT"
    paper = client.get(f"/api/games/{g['id']}/newspaper").json()
    assert paper["headline"] == "TROOPS SEAL THE PORT"


def test_decide_free_text_order(client):
    g = new(client)
    r = client.post(f"/api/games/{g['id']}/decide", json={"order": "send the army to seal the port"}).json()
    assert r["interpretation"]["method"] == "keywords"
    assert max(r["interpretation"]["weights"], key=r["interpretation"]["weights"].get) == "force"
    assert r["entry"]["decision"]["freeform"]


def test_decide_validation(client):
    g = new(client)
    assert client.post(f"/api/games/{g['id']}/decide", json={}).status_code == 400
    assert client.post(f"/api/games/{g['id']}/decide", json={"option_id": "nuke"}).status_code == 400
    assert client.post("/api/games/deadbeef0000/decide", json={"option_id": "force"}).status_code == 404


def test_api_matches_headless_engine(client):
    g = new(client, seed=123)
    choices = ["people", "force", "economy", "people", "stall", "people"]
    for c in choices:
        last = client.post(f"/api/games/{g['id']}/decide", json={"option_id": c}).json()
    local = Game(get_scenario("pandemic"), 123)
    for c in choices:
        local.decide(c)
    assert last["state"] == local.state
    # the GitHub Pages build routes the same URLs through warroom/web.py inside the browser
    from warroom import web
    g2 = json.loads(web.handle("POST", "/api/games", json.dumps({"scenario": "pandemic", "seed": 123})))["body"]
    for c in choices:
        r = json.loads(web.handle("POST", f"/api/games/{g2['id']}/decide", json.dumps({"option_id": c})))
    assert r["status"] == 200 and r["body"]["state"] == local.state
    assert json.loads(web.handle("GET", "/api/games/nope0000/result"))["status"] == 404


def test_full_game_result_and_card(client):
    g = new(client, seed=5)
    assert client.get(f"/api/games/{g['id']}/result").status_code == 409
    r = {"over": False}
    while not r["over"]:
        r = client.post(f"/api/games/{g['id']}/decide", json={"option_id": "people"}).json()
    res = client.get(f"/api/games/{g['id']}/result").json()
    assert res["title"] and res["letter"] in "SABCDF" and "#WarRoom" in res["share_text"]
    assert {d["hidden"] for d in res["declassified"]} == {"stability", "treasury", "approval"}
    svg = client.get(f"/api/games/{g['id']}/card.svg")
    assert svg.status_code == 200 and svg.headers["content-type"].startswith("image/svg+xml")
    assert res["title"].upper() in svg.text and "<svg" in svg.text
    assert client.post(f"/api/games/{g['id']}/decide", json={"option_id": "force"}).status_code == 409


def test_save_list_and_load(client):
    g = new(client)
    for c in ("force", "people"):
        client.post(f"/api/games/{g['id']}/decide", json={"option_id": c})
    s = client.post(f"/api/games/{g['id']}/save").json()
    assert client.get("/api/saves").json()["saves"][0]["save_id"] == s["save_id"]
    loaded = client.post(f"/api/saves/{s['save_id']}/load").json()
    assert loaded["day"] == 3 and loaded["state"] == client.get(f"/api/games/{g['id']}").json()["state"]
    assert client.post("/api/saves/../../etc/load").status_code in (400, 404)


# ------------------------------------------------------------------ Gemini layer (fake transport)
def fake(reply):
    calls = []

    def transport(url, body, headers):
        calls.append(body["contents"][0]["parts"][0]["text"])
        return {"candidates": [{"content": {"parts": [{"text": reply if isinstance(reply, str) else json.dumps(reply)}]}}]}
    transport.calls = calls
    return transport


def test_gemini_unavailable_without_key():
    assert not gemini.available() and gemini.ask("hi") is None


def test_gemini_order_interpretation_is_validated(monkeypatch):
    ev = get_scenario("pandemic").days[0][0]
    monkeypatch.setattr(gemini, "transport", fake({"weights": {"force": 0.7, "people": 0.3}}))
    assert gemini.interpret_order("lock it down, then talk", ev) == {"force": 0.7, "people": 0.3}
    monkeypatch.setattr(gemini, "transport", fake({"weights": {"nuke": 1}}))
    assert gemini.interpret_order("x", ev) is None


def test_gemini_failure_falls_back(monkeypatch):
    def broken(*a):
        raise TimeoutError
    monkeypatch.setattr(gemini, "transport", broken)
    assert gemini.ask("x") is None
    monkeypatch.setattr(gemini, "transport", fake("not json"))
    assert gemini.ask("x") is None


def test_gemini_flavour_never_changes_numbers(monkeypatch):
    plain = Game(get_scenario("crash"), 9)
    flav = Game(get_scenario("crash"), 9)
    monkeypatch.setattr(gemini, "transport", fake({"headline": "markets weep", "story": "It was bad.",
                                                   "general": ["Hold."], "economist": ["Sell."], "voice": ["Listen."]}))
    for g in (plain, flav):
        g.decide("people")
    gemini.front_page(flav)
    gemini.advisor_lines(flav)
    assert plain.state == flav.state
    from warroom.media import newspaper
    p = newspaper(flav)
    assert p["headline"] == "MARKETS WEEP" and p["source"] == "gemini" and p["totals"] == plain.log[0]["totals"]
    assert next(a for a in flav.advisor_arguments() if a["id"] == "voice")["lines"] == ["Listen."]


def test_gemini_custom_deck_is_clamped_and_playable(monkeypatch):
    opt = {"label": "Do the thing", "headline": "thing done", "effects": {"approval": 99, "economy": -50},
           "delayed": {"days": 9, "effects": {"stability": -3}, "note": "It returns"}}
    deck = {"name": "Moon Falls", "paper": "Lunar Times",
            "events": [{"title": f"Day {i}", "brief": "The moon is closer.", "options": {k: opt for k in ("force", "economy", "people")}} for i in range(14)]}
    monkeypatch.setattr(gemini, "transport", fake(deck))
    sc = gemini.custom_scenario("the moon is falling")
    assert sc and sc.name == "Moon Falls" and sc.custom
    o = sc.days[0][0].options[0]
    assert o.effects == {"approval": 10, "economy": -10} and o.later[0].delay == 4 and o.headline == "THING DONE"
    g = Game(sc, 1)
    g.decide("force")
    assert Game.from_dict(g.to_dict()).state == g.state


def test_gemini_bad_deck_rejected(monkeypatch):
    monkeypatch.setattr(gemini, "transport", fake({"events": [{"title": "only one"}]}))
    assert gemini.custom_scenario("x") is None
