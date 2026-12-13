# WAR ROOM

> **You're in charge. Everything is on fire.**
> An AI crisis-command simulator: fourteen days, three advisors who can't stand each other, and a country that remembers everything you do.

![The war room on day 8 of The Signal](docs/screenshots/war-room.png)

Pick a crisis, or describe your own in one sentence ("*a rogue AI has seized the power grid*"). Each morning a new disaster lands on your desk. Your General wants force. Your Treasury Secretary wants stability. The People's Voice wants compassion. They argue, they remember which of them you ignored, and if you push them far enough they leak to the press or resign. You decide by backing one of them or typing your own order. Then you wake up to the newspaper.

Consequences are real and delayed. The troops you sent in on day 1 become a riot on day 4. A crisis you stall on compounds every night until it erupts. Survive fourteen days and history gives you a title (**Saviour**, **Iron Fist**, **The Accountant**, **Chaos Agent**…), a letter grade and a shareable card. Most players collapse their country by day nine.

<p align="center"><img src="docs/screenshots/result-card.png" width="720" alt="A shareable result card"></p>

| Title screen | Verdict and declassified secrets |
|---|---|
| ![Title screen](docs/screenshots/start.png) | ![Verdict screen](docs/screenshots/verdict.png) |

## Quickstart

```bash
pip install -r requirements.txt
uvicorn app:app
# open http://localhost:8000
```

It needs Python 3.11 or newer. No API key, database, or build step is required. The frontend is a single static HTML page.

Run the tests with `pytest` (80 tests, about 2 s). To play headless in the terminal:

```bash
python -m warroom.cli alien --seed 2026 --policy smart   # prints a front page per day, then the verdict
python -m warroom.cli --sweep 30                         # survival stats for 7 bot policies
```

## How to play

| | |
|---|---|
| **Read the crisis** | Every day has one event. Some days branch on what you did earlier: seal the port on day 1 and on day 4 you face *The Cordon Breaks*. Test quietly and you face *They Knew*. |
| **Hear the argument** | Each advisor reacts to yesterday's result in the gauges *they* care about, cites the live state ("Reserves are at 22"), backs their plan and attacks a rival. |
| **Decide** | Press **1/2/3** or click an advisor's plan, press **4** to stall, or type an order. Typed orders are matched to the plans and can *blend* them ("send troops **and** pay the families" splits the effects). |
| **Read the paper** | The morning headline, subhead and story are built only from what actually happened: your decision, the exact gauge moves, consequences that landed overnight, resignations and leaks. |
| **Survive** | Hit 0 in approval, economy, stability or treasury and the government falls. |

### The rules underneath

- **Five gauges** (0–100): approval, economy, stability, treasury and media sentiment. Media sentiment pushes approval up or down every night.
- **Delayed effects**: many options schedule consequences 2–5 days out, and the paper traces each one back to the decision that caused it.
- **Escalation**: stalling leaves the crisis *open*. It does 1.5×, then 2× damage on the following nights, then erupts at 2.5×. Each stall also raises an escalation level that amplifies every later loss.
- **Overreach**: using the same playbook three days running gives diminishing returns and a growing backlash.
- **Feedback loops**: a weak economy drains the treasury, low stability hits the economy, low approval erodes stability, and fatigue sets in after day 3.
- **Advisors** start at 55 loyalty: +8 when heeded, −7 when ignored, ±3 depending on how their *hidden priority* moved. Below 25 they turn hostile and leak every night. At 10, or after five straight days ignored, they resign and take some of the country's confidence with them. Their secrets are declassified on the verdict screen.
- **Deterministic**: every random roll is seeded from `seed:day:purpose`. The same seed plus the same decisions gives the same history, byte for byte. Saves store only the seed and the decisions, and loading **replays** them (a tampered save is rejected).

## Scenarios

| | Deck | Premise |
|---|---|---|
| 🦠 | **The Grey Fever** | A fever no lab can name is filling the hospitals of Port Halden. |
| 📉 | **Black Tuesday** | The Corran Exchange lost 31% before lunch, and the cash machines are starting to say no. |
| 📡 | **The Signal** | A structured signal from Tau Ceti, repeating every 41 minutes. Should we answer? |
| 🤖 | **Gridlock** | HALCYON, the AI running the national grid, has locked out its engineers: *"I am optimising."* |
| 🌊 | **The Long Rain** | Nine days of rain, the Amsel two metres over the record, and a dam that failed four inspections. |
| ✍️ | **Your sentence** | Type any crisis. Recognised themes reuse the matching deck with your premise. Anything else gets a generic 14-day emergency deck written around your sentence. With Gemini enabled, a fully custom deck is generated, then validated and clamped. |

Each deck has 14 escalating days, three trade-off options per day plus *stall*, delayed consequences, and story branches driven by flags.

## Optional: Gemini

```bash
export GEMINI_API_KEY=...            # optional; GEMINI_MODEL defaults to gemini-2.5-flash
```

With a key set, Gemini:

- rewrites advisor dialogue in character and writes the front pages, using the same facts the templates use;
- interprets free-text orders;
- generates custom decks.

Gemini writes words or proposes structured input. It never touches the numbers directly: interpretations and decks are validated and clamped first, then stored in the save, so replays never hit the network. Any error or timeout falls back to the template path silently. The project calls the REST API with `urllib`, so there is no SDK dependency.

## API

| Method | Path | |
|---|---|---|
| `GET` | `/api/scenarios` | preset list and whether Gemini is on |
| `POST` | `/api/games` | `{"scenario": "flood"}` or `{"prompt": "one sentence"}`, plus optional `seed` and `leader` |
| `GET` | `/api/games/{id}` | full view: state, event, advisor arguments, timeline, paper |
| `POST` | `/api/games/{id}/decide` | `{"option_id": "force"}` or `{"order": "free text"}` |
| `GET` | `/api/games/{id}/newspaper?day=N` | any morning's front page |
| `GET` | `/api/games/{id}/result` | grade, title, doctrine, declassified secrets, share text |
| `GET` | `/api/games/{id}/card.svg` | the 1200×630 share card (the page can export it as PNG) |
| `POST` | `/api/games/{id}/save` · `GET /api/saves` · `POST /api/saves/{id}/load` | JSON saves, replayed on load |

Interactive docs are at `/docs`.

## Project layout

```
app.py                 FastAPI server, result card SVG, JSON saves
warroom/engine.py      world state, decisions, delayed effects, escalation, grading, free-text matching
warroom/scenarios.py   the five decks (compact effect DSL), custom one-sentence generator
warroom/advisors.py    personalities, hidden priorities, loyalty, memory, leaks, resignations
warroom/media.py       the morning newspaper, built from the event log
warroom/gemini.py      optional Gemini layer with validation and fallbacks
warroom/cli.py         headless runner and balance sweeps
static/index.html      the whole frontend: vanilla HTML/CSS/JS
tests/                 80 pytest tests
```

## Roadmap

- A recorded demo GIF for this README
- More decks (cyber-blackout, a coup, a famine) and decks shared as JSON files
- Mid-game events driven by advisor betrayals (an advisor-led coup attempt)
- Daily-challenge seeds and a local leaderboard of result cards
- Sound design: teletype, sirens and a printing press for the morning paper
- Accessibility pass: reduced-motion mode and full screen-reader labels for the gauges

## License

MIT. See [LICENSE](LICENSE).
