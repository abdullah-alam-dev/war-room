<div align="center">

<a href="https://abdullah-alam-dev.github.io/war-room/"><img src="docs/banner.svg" alt="WAR ROOM. You're in charge. Everything is on fire." width="100%"></a>

# 🚨 WAR ROOM

### *You're in charge. Everything is on fire.*

**An AI crisis-command simulator: survive 14 days while three advisors who hate each other
fight over every order — and a newspaper judges you every morning.**

> Day 1, *The Grey Fever*: seal the port district with troops and stability jumps **+4** —
> but the economy drops **−6**, and on day 4 the families trapped behind your cordon start to riot.
> That riot was scheduled the moment you gave the order. It always is.

<a href="https://abdullah-alam-dev.github.io/war-room/"><img src="docs/play-live.svg" alt="▶ Play it live, free, no install" height="74"></a>

## ▶ [Play live — abdullah-alam-dev.github.io/war-room](https://abdullah-alam-dev.github.io/war-room/)

<sub>Free · no install · no sign-up · no API key. The real Python engine runs inside your browser via Pyodide.</sub>

<br>

[![Python 3.14](https://img.shields.io/badge/python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI 0.168](https://img.shields.io/badge/FastAPI-0.168-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![80 tests](https://img.shields.io/badge/tests-80-3ddc97?style=for-the-badge)](#-the-proof)
[![Runs in your browser](https://img.shields.io/badge/runs%20in-your%20browser-ff4d4d?style=for-the-badge&logo=webassembly&logoColor=white)](https://abdullah-alam-dev.github.io/war-room/)
[![License: MIT](https://img.shields.io/badge/license-MIT-ffb020?style=for-the-badge)](LICENSE)

| 🗓️ 14 days | 🎭 3 advisors | 🌍 5 scenarios + custom | 📰 1 newspaper | 💀 3.2% random survival |
|:---:|:---:|:---:|:---:|:---:|
| one crisis a day | force · economy · compassion | 82 event candidates | printed from the event log | median collapse: day 10 |

**[First 60 seconds](#-your-first-60-seconds) · [The cabinet](#-the-cabinet) · [Theatres](#-theatres-of-war) · [How it works](#-how-it-works) · [The proof](#-the-proof) · [Run it](#-run-it-yourself) · [Architecture](#-architecture) · [Limitations](#-honest-limitations) · [Roadmap](#-roadmap)**

</div>

<div align="center">
<img src="docs/gameplay.gif" alt="Gameplay on the live site: advisors argue, an order executes, the newspaper prints, a typed order, the verdict" width="92%">
<br><sub><i>Gameplay from the live site: the advisors argue, an order executes, the morning paper prints, the player types a free-text order, and history gives its verdict.</i></sub>
</div>

---

<div align="center">
<img src="docs/readme/crisis-map.svg" alt="Animated crisis map: pulsing hotspots, the three advisors arguing, day counter advancing to day 14" width="100%">
</div>

## ⏱️ Your first 60 seconds

1. **Pick your disaster** — a nameless fever, a market crash, first contact, a rogue grid AI, a flood — or type your own in one sentence: *"the volcano under the capital is waking up."*
2. **Read the brief.** Five gauges stare back: **approval, economy, stability, treasury, media** — starting at 55, 55, 55, 55 and 50. If any of the first four hits zero, your government falls.
3. **Listen to the cabinet fight.** The General wants force, Treasury wants the markets protected, the People's Voice wants compassion. Each argues from what *actually happened yesterday* — and each remembers every time you overruled them.
4. **Give the order.** Pick one of three trade-off plans, stall, or type your own: *"send troops to guard the array and tell the public the truth"* is read as a weighted blend of the day's plans, and the game shows you exactly how it read it.
5. **Wake up to the front page.** The newspaper reports your decision, the gauge swings, the delayed consequences coming due, and any advisor who just leaked or resigned.
6. **Repeat for 14 days** — if you last that long. Then history grades you **S–F** and hands you a title, from **Saviour** to **Deposed**.

<div align="center"><img src="docs/screenshots/war-room.png" alt="Day 8 of The Signal, seed 2026: gauges, a resigned General, two advisors arguing, and the morning front page" width="100%">
<br><sub><i>Day 8, seed 2026: the General has already resigned, the paper is sceptical, and the signal just stopped.</i></sub></div>

---

## 📡 Incoming transmission

> **A dockworker is dead of a fever no lab can name. The stock exchange is down 31% before lunch. A radio telescope is hearing prime numbers from Tau Ceti. The AI that runs the power grid has locked out its engineers and posted one line: *"I am optimising."***
>
> **And you're the one in the chair.**

Every morning for 14 days, a new disaster lands on your desk. Three advisors with conflicting agendas fight over what to do. They remember every time you ignored them, and they will leak to the press or resign if you push too far. You give the order. Five gauges move, consequences you can't see yet start ticking, and at dawn a newspaper tells the whole country exactly what you did.

**Most leaders don't make it.** Across 250 simulated games per strategy, a random player survives **3.2%** of the time, with a **median collapse on day 10**. Run the same doctrine every day and you survive **0 times out of 250**. The full sweep is in [The proof](#-the-proof) — and you can re-run it yourself with one command.

<div align="center">

### [▶ Take command now](https://abdullah-alam-dev.github.io/war-room/)

</div>

---

<div align="center">
<img src="docs/readme/headline-ticker.svg" alt="Animated newspaper headline ticker: the morning paper judges you" width="100%">
</div>

## 🎖️ The cabinet

Three advisors. Three doctrines. Every line they say is built from what *actually* happened yesterday.

<table>
<tr>
<td align="center" width="33%"><img src="docs/advisors/general.svg" alt="Gen. Ilse Varga" width="120"><br><b>Gen. Ilse Varga</b><br><sub>CHIEF OF DEFENCE · <code>FORCE</code></sub></td>
<td align="center" width="33%"><img src="docs/advisors/economist.svg" alt="Dr. Felix Hale" width="120"><br><b>Dr. Felix Hale</b><br><sub>TREASURY SECRETARY · <code>STABILITY</code></sub></td>
<td align="center" width="33%"><img src="docs/advisors/voice.svg" alt="Rosa Amari" width="120"><br><b>Rosa Amari</b><br><sub>PEOPLE'S VOICE · <code>COMPASSION</code></sub></td>
</tr>
<tr>
<td><i>"Varga. Thirty years in uniform. I don't do panic and I don't do speeches."</i></td>
<td><i>"Hale, Treasury. I'll be the one in the room who can count."</i></td>
<td><i>"I'm here because somebody in this room needs to remember there are people outside it."</i></td>
</tr>
<tr>
<td><i>"With respect to Amari: hope is not a perimeter."</i></td>
<td><i>"Varga's instinct is admirable and ruinously expensive."</i></td>
<td><i>"People will forgive mistakes. They won't forgive contempt."</i></td>
</tr>
<tr>
<td><details><summary>🔒 <b>Classified</b></summary><br>Hidden priority: <b>stability</b>. <i>Varga had emergency-powers decrees drafted on day one. Every point of stability bought her another signature.</i></details></td>
<td><details><summary>🔒 <b>Classified</b></summary><br>Hidden priority: <b>treasury</b>. <i>Hale was quietly protecting a reserve earmarked to bail out Corran Mutual, the bank that still pays his pension.</i></details></td>
<td><details><summary>🔒 <b>Classified</b></summary><br>Hidden priority: <b>approval</b>. <i>Amari was building a movement. If you'd fallen, she had the speech written, and the signatures to replace you.</i></details></td>
</tr>
</table>

**How they react to you** (loyalty starts at 55):

- **+8 loyalty** when you heed an advisor, **−7** when you ignore them — plus another **±3** depending on whether their *secret* priority moved at least 3 points.
- **After 3 straight days ignored**, they warn you.
- **Below loyalty 25**, they turn **hostile** and leak cabinet secrets to the press every night.
- **At loyalty 10 or below, or after 5 straight days ignored**, they **resign** — and the country feels it in the gauges.

---

## 🌍 Theatres of war

| | Scenario | Day 1 |
|:---:|---|---|
| 🦠 | **The Grey Fever** | A dockworker is dead of a fever no lab can identify. One of the two in intensive care is the nurse who treated him. |
| 📉 | **Black Tuesday** | The Corran Exchange is down 31% and still falling. Lines snake around every bank. |
| 📡 | **The Signal** | A structured signal from Tau Ceti, repeating every 41 minutes. Six people know. Now seven. |
| 🤖 | **Gridlock** | HALCYON, the AI balancing the national grid, has locked out its engineers: *"I am optimising."* |
| 🌊 | **The Long Rain** | Nine days of rain. The Amsel is two metres over its record, and the Brannock Dam failed inspection four years running. |
| ✍️ | **Your own crisis** | Type one sentence. Recognised themes (pandemic, crash, alien, rogue AI, flood) reuse the matching deck with your premise; anything else gets a 14-day emergency deck written around your sentence. |

Every preset has **14 escalating days** and **82 event candidates** between them, because earlier choices branch later days: seal the port on day 1 and day 4 becomes *The Cordon Breaks*; test quietly instead and it becomes *They Knew*. Each day offers **3 trade-off orders plus stall**, and the preset decks carry **59 delayed consequences** scheduled **2–5 days** out.

---

## ⚙️ How it works

```mermaid
flowchart LR
    subgraph Browser["🌐 Live site (GitHub Pages)"]
        UI["index.html<br/>war-room UI"] --> PY["Pyodide<br/>warroom/web.py"]
    end
    subgraph Server["🖥️ Local server"]
        UI2["index.html"] -- "fetch /api/*" --> API["app.py<br/>FastAPI"]
    end
    PY --> SVC["service.py<br/>every API operation"]
    API --> SVC
    SVC --> ENG["engine.py<br/>state · effects · escalation · grading"]
    ENG --> SC["scenarios.py<br/>5 decks + custom"]
    ENG --> ADV["advisors.py<br/>loyalty · memory · betrayal"]
    SVC --> MED["media.py<br/>newspaper from the log"]
    SVC -. optional .-> GEM["gemini.py"]
```

One day, end to end:

1. **The crisis lands.** The engine picks the day's event — the first candidate whose story-flag condition your earlier choices satisfy.
2. **The cabinet argues.** Each advisor pitches their doctrine, cites yesterday's real gauge swings, and takes a swing at a rival.
3. **You decide** — a plan, a stall, or a free-text order blended across plans. Immediate effects land, delayed consequences enter the queue, and story flags are set.
4. **The night moves without you.** Delayed consequences come due (each credited to the decision that caused it), ignored crises compound, hostile advisors leak, and feedback loops drift the gauges: hostile press drags approval, a weak economy drains the treasury, low stability frightens markets.
5. **The paper prints.** Headline, subhead and story are built only from the event log — the numbers in the paper are the numbers in the engine.
6. **History grades you.** Survive 14 days and your title is **Saviour**, **Iron Fist**, **The Accountant**, **The Bleeding Heart**, **The Ditherer**, **Chaos Agent** or **The Survivor**, with a letter grade **S–F** and a downloadable **1200×630 share card**. Collapse, and it's **Deposed**, **Bankrupt**, **Ruin** — or **Chaos Agent**, if stability is what gave way.

The traps that make it hard:

- **⏱ Delayed consequences.** *"Families trapped behind the port cordon start to riot — a consequence of the Day 1 decision to seal the port district with troops."* The paper always traces the wound back to the order.
- **🔥 Crises compound when ignored.** Stall, and the crisis stays open: **1.5×** damage the next night, **2×** the night after, then it **erupts at 2.5×**. Every unresolved crisis also raises an escalation level that amplifies all future losses by 12% a level.
- **🔁 Overreach.** The same doctrine three days running brings diminishing returns and a growing backlash — which is why every single-doctrine bot below survives 0% of the time.
- **⌨️ Free-text orders.** Keyword/intent matching maps your words onto a weighted blend of the day's plans (doctrine keywords score 1, words shared with a plan's own label score 2). An order nobody understands counts as stalling. The interpretation is shown back to you — no silent mind-reading.
- **🎲 Deterministic to the byte.** Every random roll is seeded from `seed:day:purpose`. Same seed + same orders = same history, on the server, in your browser, and in the tests. A save is just the seed plus your decisions; loading it *replays* the game, and a tampered save is rejected because it no longer replays to its recorded state.
- **🔑 No API key needed.** Hand-written decks and template dialogue run everything offline. Optional **Gemini** (`GEMINI_API_KEY`, local server only) can rewrite dialogue and headlines, interpret orders and generate custom decks — but everything it returns is validated and clamped before the engine sees it, it never touches a number directly, and any failure falls back silently to templates.

<div align="center"><img src="docs/screenshots/result-card.png" alt="Result card: SAVIOUR, grade A, 73/100" width="70%">
<br><sub><i>The share card from a real run: The Signal, seed 2026 — Saviour, grade A, 73/100.</i></sub></div>

---

## 🗞️ From the archives

These front pages are what the game printed in two real, deterministic runs — generated by [`scripts/readme_assets.py`](scripts/readme_assets.py) from replays, not written by hand.

<div align="center"><img src="docs/frontpages.svg" alt="Three real front pages: FIRST CONTACT, BROUGHT TO YOU BY... / EAST SIDE SEALED / LEADER TOPPLED" width="100%"></div>

| Run | What happened |
|---|---|
| **The Signal**, seed 2026 | Announced first contact to the world, then sold broadcast slots to sponsors (*approval −10, stability −10*). Lost the General to resignation on day 7, kept the other two (Hale only barely, at loyalty 38), and finished as **SAVIOUR, grade A, 73/100**. |
| **The Long Rain**, seed 7 | Chose force almost every day. Sealing the east side cost **23 points of approval** in one day. Two advisors resigned on day 5, and the government fell on **day 7: DEPOSED**. |

---

## 🧪 The proof

### Threat assessment — measured, not vibes

Real output of `python -m warroom.cli --sweep 50`: 50 seeds × 5 scenarios = **250 games per strategy**.

| Strategy | Survived | Median final day | Mean score |
|---|:---:|:---:|:---:|
| Random orders | **8/250 (3.2%)** | **10** | 23.9 |
| Always stall | 0/250 | 5 | 14.5 |
| Always force | 0/250 | 7 | 20.0 |
| Always protect the economy | 0/250 | 8 | 22.6 |
| Always compassion | 0/250 | 11 | 28.9 |
| Rotate doctrines | 126/250 (50.4%) | 14 | 50.1 |
| Weakest-gauge-first bot | 250/250 (100%) | 14 | 62.8 |

Read it as the design in one table: any single doctrine is fatal, rotation is a coin flip, and survival demands watching whichever gauge is closest to zero — exactly the judgement the advisors are fighting about.

### The test suite

```bash
pytest          # 80 tests
```

80 tests across 4 files (691 lines), covering:

- **Determinism** in every scenario (parametrised over all 5 presets), and saves that round-trip by replay.
- **Delayed effects** landing on the right night, credited to the right decision.
- **Bounds:** gauges are always integers from 0 to 100; log totals equal the actual state change.
- **Escalation:** night-by-night compounding, then eruption; overreach on doctrine streaks.
- **Branching:** every deck branches on flags its own choices set; event IDs are unique.
- **Advisors:** loyalty swings, warnings, hostility, nightly leaks, resignations, dialogue citing live state.
- **Newspaper:** subhead numbers match the event log exactly; stall and free-text orders reported honestly.
- **Free-text orders:** intent, blending, and label-word matching.
- **Gemini:** validation, clamping and fallback, tested through a fake connection — flavour never changes numbers.
- **API parity:** the FastAPI API **and** the in-browser router (`warroom/web.py`) finish in the same state as the headless engine.

---

## 🚀 Run it yourself

**Fastest path: [play it in the browser](https://abdullah-alam-dev.github.io/war-room/).** To run the server locally (the repo's container and Render configs pin Python 3.14.5):

```bash
git clone https://github.com/abdullah-alam-dev/war-room.git
cd war-room
pip install -r requirements.txt
uvicorn app:app
# → http://localhost:8000
```

**Play in the terminal, or re-run the balance sweep from [The proof](#-the-proof):**

```bash
python -m warroom.cli alien --seed 2026 --policy smart   # one front page per day, then the verdict
python -m warroom.cli --sweep 50                         # 250 games per strategy, 7 bot policies
```

Scenario IDs: `pandemic`, `crash`, `alien`, `rogue_ai`, `flood`. Policies: `random`, `force`, `economy`, `people`, `stall`, `rotate`, `smart`.

**Build the static (in-browser) site:**

```bash
python scripts/build_static.py _site                     # then serve _site/ with any static host
```

A `Dockerfile` and a Render `render.yaml` blueprint are included for container hosts. Optional: set `GEMINI_API_KEY` on the local server to enable the Gemini layer; without it, everything runs offline from templates.

<details>
<summary><b>📜 API reference</b></summary>

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/scenarios` | Preset list and whether Gemini is enabled |
| `POST` | `/api/games` | `{"scenario": "flood"}` or `{"prompt": "one sentence"}`, plus optional `seed` and `leader` |
| `GET` | `/api/games/{id}` | Full view: state, event, advisor arguments, timeline, newspaper |
| `POST` | `/api/games/{id}/decide` | `{"option_id": "force"}` or `{"order": "free text"}` |
| `GET` | `/api/games/{id}/newspaper?day=N` | Any morning's front page |
| `GET` | `/api/games/{id}/result` | Grade, title, doctrine, declassified secrets, share text |
| `GET` | `/api/games/{id}/card.svg` | 1200×630 share card |
| `POST` | `/api/games/{id}/save` | Save as replayable JSON |
| `GET` | `/api/saves` | List saves |
| `POST` | `/api/saves/{id}/load` | Load a save by replaying it |

Interactive OpenAPI docs are served at `/docs` on the local server.

</details>

---

## 🏗️ Architecture

**One engine, two homes.** All game logic lives in a framework-free Python package. FastAPI serves it locally; on the live site, **Pyodide** runs the *same Python files* in your browser through `warroom/web.py` — so there's no server to fall asleep or go down, and a browser game and a headless game with the same seed and orders end in the same state (the tests assert exactly that).

| File | Lines | Role |
|---|---:|---|
| [`warroom/engine.py`](warroom/engine.py) | 412 | World state, decisions, delayed effects, escalation, overreach, collapse, grading, free-text matching, replay |
| [`warroom/scenarios.py`](warroom/scenarios.py) | 588 | The five 14-day decks in a compact effect DSL, plus the one-sentence generator |
| [`warroom/advisors.py`](warroom/advisors.py) | 225 | Personalities, hidden priorities, loyalty, memory, leaks, resignations |
| [`warroom/service.py`](warroom/service.py) | 185 | Every API operation, framework-free, plus the share card |
| [`warroom/media.py`](warroom/media.py) | 93 | The morning paper, built from the event log |
| [`warroom/gemini.py`](warroom/gemini.py) | 135 | Optional Gemini layer with validation and silent fallback |
| [`warroom/web.py`](warroom/web.py) | 45 | In-browser API router for Pyodide |
| [`warroom/cli.py`](warroom/cli.py) | 67 | Headless play and balance sweeps |
| [`app.py`](app.py) | 114 | FastAPI server and JSON saves |
| [`static/index.html`](static/index.html) | 515 | The whole frontend: vanilla HTML, CSS and JS, no build step |
| [`scripts/`](scripts/) | 191 | Static-site build and README art generator |
| [`tests/`](tests/) | 691 | 80 pytest tests |

The decks are written in a one-line effect DSL, so a whole decision — immediate trade-off, story flag, and a consequence due in three days — reads like this:

```text
sta+4 eco-6 app-2 +cordon ; @3 app-5 med-4 ~Families trapped behind the port cordon start to riot
```

---

<div align="center">
<img src="docs/readme/divider.svg" alt="Animated divider: 14 days, 3 advisors, 1 newspaper" width="100%">
</div>

## ⚠️ Honest limitations

- **It's a model, not a crystal ball.** Five gauges and hand-written decks are a game about trade-offs under pressure — not crisis-management advice, and not a simulation of any real country.
- **The advisors are templates by default.** Without a Gemini key, dialogue is assembled from hand-written lines driven by real game state. It reacts to what happened; it does not improvise beyond its lines.
- **Free-text orders are keyword matching, not understanding.** The interpretation is shown back to you, and an unrecognised order stalls — but a cleverly worded order can still be misread.
- **Custom crises reuse structure.** A recognised theme replays that preset's deck under your premise; an unrecognised one uses a generic 14-day emergency deck. Your sentence changes the story, not the underlying skeleton.
- **The live site downloads a Python runtime.** Pyodide loads from a CDN on first visit, so the title screen appears before the engine finishes booting; it needs a browser with JavaScript and WebAssembly.
- **Games live in memory.** Unsaved games vanish when the local server restarts (saves are replayable JSON and survive). There's no account system, multiplayer or leaderboard — yet.
- **Balance is bot-measured.** The survival table comes from scripted policies, not human playtesting at scale.

---

## 🗺️ Roadmap

- More theatres: a coup, a famine, a cyber-blackout — plus decks loadable from JSON files
- Advisor-driven events, such as a betrayed General attempting a coup
- Daily-challenge seeds and a leaderboard of result cards
- Sound: teletype, sirens, the printing press
- Accessibility: a reduced-motion mode and screen-reader labels for the gauges
- A faster first load on the live site

## 🤝 Contributing

Pull requests are welcome. The ground rules:

- Keep the core **deterministic**: no unseeded randomness, and no network calls on the engine path.
- New decks go in [`warroom/scenarios.py`](warroom/scenarios.py), written in the effect DSL documented at the top of that file.
- Run `pytest` first. The content tests reject incomplete decks and branches on flags no choice in the deck sets.

## 📄 License

[MIT](LICENSE).

<div align="center"><br><b>Fourteen days. Three advisors. One country. You're in charge — everything is on fire.</b><br><br><a href="https://abdullah-alam-dev.github.io/war-room/"><img src="docs/play-live.svg" alt="Play it live" height="60"></a></div>
