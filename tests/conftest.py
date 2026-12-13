import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from warroom import gemini  # noqa: E402
from warroom.engine import Game  # noqa: E402
from warroom.scenarios import get_scenario  # noqa: E402


@pytest.fixture(autouse=True)
def no_gemini(monkeypatch):
    """Tests run the offline template path unless a test injects a fake transport."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(gemini, "transport", None)


@pytest.fixture
def game():
    return Game(get_scenario("pandemic"), seed=7, leader="Test Leader")


def play(game, choices):
    for c in choices:
        if game.over:
            break
        game.decide(c)
    return game
