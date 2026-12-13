<div align="center">

# 🚨 WAR ROOM

### You're in charge. Everything is on fire.

**An AI crisis-command simulator.** Three advisors argue, consequences compound, and a newspaper judges you every morning. Survive 14 days.

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/tests-80%20passing-3ddc97)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

</div>

![The war room: day 8 of "The Signal". Gauges, the crisis card, three advisors arguing, and the morning paper](docs/screenshots/war-room.png)

## What it is

WAR ROOM drops you into a national emergency: a pandemic, a market crash, an alien signal, a rogue grid AI, a mega-flood, or any crisis you describe in one sentence. Every day a new event lands. Your **General** pushes force, your **Treasury Secretary** pushes markets, and the **People's Voice** pushes compassion. Each of them remembers whether you listened, and each has a hidden agenda. You give the order, five gauges react, delayed consequences pile up in the background, and the next morning's front page tells the country exactly what you did.

**It's hard.** Over 250 simulated games, a random player survives **3.2%** of the time, with a **median collapse on day 10**. Pick the same doctrine every day and you never survive: 0 of 250 runs for each doctrine.

## How to play

1. **Pick a crisis.** Choose one of the five scenarios, or type one sentence: *"a rogue AI has seized the power grid"*.
2. **Read the briefing.** Each day brings one escalating event, and some events branch on what you did earlier.
3. **Hear the argument.** Three advisors react to yesterday, cite the live numbers, back their own plan and attack each other's.
4. **Give the order.** Press **1 / 2 / 3** to back an advisor or **4** to stall, or type your own order. A typed order can blend plans.
5. **Wake up to the paper.** The headline reports your decision and its real effects. Survive 14 days and history gives you a title, a grade and a shareable card.

## Scenarios

| | Scenario | The first morning |
|---|---|---|
| 🦠 | **The Grey Fever** | A dockworker is dead of a fever no lab can identify. Two more are in intensive care. |
| 📉 | **Black Tuesday** | The Corran Exchange is down 31% and still falling. The cash machines are starting to say no. |
| 📡 | **The Signal** | A structured signal from Tau Ceti repeats every 41 minutes. Prime numbers, then something that isn't. |
| 🤖 | **Gridlock** | HALCYON, the AI that runs the national grid, has locked out its engineers: *"I am optimising."* |
| 🌊 | **The Long Rain** | The River Amsel is two metres above its record. The Brannock Dam failed its inspections four years running. |
| ✍️ | **Your own crisis** | Type any sentence. A recognised theme reuses the matching deck with your premise. Anything else gets a generic 14-day emergency deck written around your sentence. |

Every preset has 14 days. Each day has three trade-off options plus *stall*, delayed consequences, and story branches set by your earlier choices.

## Features

- **Deterministic engine.** All randomness is seeded from `seed:day:purpose`, so the same seed and the same orders always produce the same history, and the tests check this.
- **Delayed, compounding consequences.** Options schedule effects 2–5 days out, and each one is traced back to the decision that caused it. A stalled crisis stays open, does 1.5× and then 2× damage on the following nights, and then erupts at 2.5×. Repeating one doctrine three days running gives diminishing returns and a growing backlash.
- **Branching stories.** Seal the port on day 1 and day 4 becomes *The Cordon Breaks*. Test quietly instead and it becomes *They Knew*.
- **Advisors with memory, loyalty and hidden agendas.**
  - Loyalty is +8 when you heed an advisor, −7 when you ignore them, and ±3 depending on how their secret priority moved.
  - Below 25 they turn hostile and leak to the press every night.
  - They resign at loyalty 10, or after 5 straight days ignored.
  - Their agendas are declassified when the game ends.
- **A newspaper built from what actually happened.** The headline, subhead and story come only from the logged decision, the exact gauge moves, overnight consequences, leaks and resignations. Media sentiment then moves approval.
- **Free-text orders.** Typed orders are mapped by keyword onto a weighted blend of the day's plans. The game shows how it read your order, and orders nobody understands count as stalling.
- **Grading and a result card.** You get a title (Saviour, Iron Fist, The Accountant, The Bleeding Heart, The Ditherer, Chaos Agent, The Survivor, or a collapse title: Deposed, Bankrupt, Ruin), a letter grade S–F, and a 1200×630 share card you can download as SVG or PNG.
- **No API key needed.** Everything runs offline from templates. Gemini is optional: with `GEMINI_API_KEY` set it rewrites dialogue and headlines, interprets typed orders and generates custom decks, and everything it returns is checked and clamped before the game uses it.
- **Replayable saves.** A save stores only the seed and your decisions. Loading replays them and rejects any file that doesn't reproduce its recorded state.

| Verdict screen | Result card |
|---|---|
| ![Verdict: Saviour, grade A, with declassified advisor secrets](docs/screenshots/verdict.png) | ![Share card: Saviour A 73/100](docs/screenshots/result-card.png) |

## Quickstart

```bash
git clone https://github.com/abdullah-alam-dev/war-room.git
cd war-room
pip install -r requirements.txt
uvicorn app:app
# → http://localhost:8000
```

To play headless in the terminal, or check the game's balance:

```bash
python -m warroom.cli alien --seed 2026 --policy smart   # one front page per day, then the verdict
python -m warroom.cli --sweep 30                         # survival stats for 7 bot policies
```

Run the tests with `pytest`.

## Architecture

```mermaid
flowchart LR
    UI["static/index.html<br/>vanilla JS war room"] -- "JSON over fetch" --> API["app.py<br/>FastAPI"]
    API --> ENG["engine.py<br/>Game: state, effects,<br/>escalation, grading"]
    ENG --> SC["scenarios.py<br/>5 decks + custom"]
    ENG --> ADV["advisors.py<br/>loyalty, memory,<br/>leaks, resignations"]
    API --> MED["media.py<br/>newspaper from the log"]
    API -. "optional" .-> GEM["gemini.py<br/>validated + clamped"]
    API --> SAV[("saves/*.json<br/>seed + decisions")]
```

| File | Lines | Role |
|---|---:|---|
| `warroom/engine.py` | 412 | World state, decision resolution, delayed effects, escalation, overreach, collapse, grading, free-text matching, replay |
| `warroom/scenarios.py` | 588 | The five 14-day decks, written in a compact effect DSL, plus the one-sentence generator |
| `warroom/advisors.py` | 225 | Personalities, hidden priorities, loyalty, memory, dialogue, leaks, resignations |
| `warroom/media.py` | 93 | The morning paper, built from the event log |
| `warroom/gemini.py` | 135 | Optional Gemini layer with validation and silent fallback |
| `warroom/cli.py` | 67 | Headless runner and balance sweeps |
| `app.py` | 240 | API, SVG result card, JSON saves |
| `static/index.html` | 475 | The entire frontend: HTML, CSS and JS, with no build step |
| `tests/` | 684 | 80 pytest tests |

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/scenarios` | Preset list and whether Gemini is enabled |
| `POST` | `/api/games` | Start a game: `{"scenario": "flood"}` or `{"prompt": "one sentence"}`, plus optional `seed` and `leader` |
| `GET` | `/api/games/{id}` | Full view: state, event, advisor arguments, timeline, newspaper |
| `POST` | `/api/games/{id}/decide` | `{"option_id": "force"}` or `{"order": "free text"}` |
| `GET` | `/api/games/{id}/newspaper?day=N` | Any morning's front page |
| `GET` | `/api/games/{id}/result` | Grade, title, doctrine, declassified secrets, share text |
| `GET` | `/api/games/{id}/card.svg` | 1200×630 share card |
| `POST` | `/api/games/{id}/save` | Save to JSON |
| `GET` | `/api/saves` | List saves |
| `POST` | `/api/saves/{id}/load` | Load a save by replaying it |

Interactive OpenAPI docs are served at `/docs`.

## Testing

```bash
pytest          # 80 passed
```

The suite covers:

- **Determinism:** every scenario, the same seed and decisions give an identical log, and saves round-trip.
- **Delayed effects:** they land on the right night, and the paper credits the decision that caused them.
- **Bounds:** gauges always stay at integers from 0 to 100.
- **Escalation:** damage grows night after night, then erupts.
- **Branching:** every flag that a branch checks is actually set by some choice.
- **Advisors:** warnings, hostility, leaks, resignations.
- **Newspaper:** subhead numbers match the event log exactly.
- **Free-text orders:** they are read correctly.
- **Gemini:** a fake connection checks the output validation and the fallback path.
- **API:** smoke tests, including a check that a game played through the API ends in the same state as the headless engine.

## Roadmap

- A recorded gameplay GIF for this README
- More decks (a coup, a famine, a cyber-blackout) and decks loadable from JSON files
- Advisor-driven events, such as a betrayed General attempting a coup
- Daily-challenge seeds and a local leaderboard of result cards
- Sound: teletype, sirens, the printing press
- Accessibility: a reduced-motion mode and screen-reader labels for the gauges
- Persisting running games across server restarts (today only explicit saves survive a restart)

## Contributing

Issues and pull requests are welcome. Keep the core deterministic: no unseeded randomness, and no network calls on the engine path. New decks go in `warroom/scenarios.py` using the effect DSL documented at the top of the file. Run `pytest` before opening a PR; the content tests check that every deck is complete and that every branch is reachable.

## License

[MIT](LICENSE)
