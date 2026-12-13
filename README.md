<div align="center">

<a href="https://abdullah-alam-dev.github.io/war-room/"><img src="docs/banner.svg" alt="WAR ROOM. You're in charge. Everything is on fire." width="100%"></a>

<br>

<a href="https://abdullah-alam-dev.github.io/war-room/"><img src="docs/play-live.svg" alt="▶ Play it live, free, no install" height="74"></a>

**▶ Play live: [abdullah-alam-dev.github.io/war-room](https://abdullah-alam-dev.github.io/war-room/)**<br>
<sub>Free, no install, no sign-up. The real Python engine runs inside your browser.</sub>

<br>

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/tests-80%20passing-3ddc97?style=for-the-badge)](tests/)
[![Runs in browser](https://img.shields.io/badge/runs%20in-your%20browser-ff4d4d?style=for-the-badge&logo=webassembly&logoColor=white)](https://abdullah-alam-dev.github.io/war-room/)
[![License: MIT](https://img.shields.io/badge/license-MIT-ffb020?style=for-the-badge)](LICENSE)

</div>

<br>

<div align="center">
<img src="docs/gameplay.gif" alt="Real gameplay recorded on the live site: advisors argue, an order executes, the newspaper prints, a typed order, the verdict" width="92%">
<br><sub><i>Unedited capture from the live site: the advisors argue, an order executes, the morning paper prints, the player types a free-text order, and history gives its verdict.</i></sub>
</div>

---

## 📡 &nbsp;Incoming transmission

> **A dockworker is dead of a fever no lab can name. The stock exchange is down 31% before lunch. A radio telescope is hearing prime numbers from Tau Ceti. The AI that runs the power grid has locked out its engineers and posted one line: *"I am optimising."***
>
> **And you're the one in the chair.**

**WAR ROOM** is an AI crisis-command simulator. Every morning for 14 days, a new disaster lands on your desk. Three advisors with conflicting agendas fight over what to do. They remember every time you ignored them, and they will leak to the press or resign if you push too far. You give the order. Five gauges move, consequences you can't see yet start ticking, and at dawn a newspaper tells the whole country exactly what you did.

**Most leaders don't make it.** Over 250 simulated games, a random player survives **3.2%** of the time, with a **median collapse on day 10**. Run the same playbook every day and you survive **0 times out of 250**.

<div align="center">

### [▶ Take command now](https://abdullah-alam-dev.github.io/war-room/)

</div>

---

## 🎖️ &nbsp;The cabinet

Three advisors. Three doctrines. Every line they say is built from what *actually* happened yesterday.

<table>
<tr>
<td align="center" width="33%"><img src="docs/advisors/general.svg" width="120"><br><b>Gen. Ilse Varga</b><br><sub>CHIEF OF DEFENCE · <code>FORCE</code></sub></td>
<td align="center" width="33%"><img src="docs/advisors/economist.svg" width="120"><br><b>Dr. Felix Hale</b><br><sub>TREASURY SECRETARY · <code>STABILITY</code></sub></td>
<td align="center" width="33%"><img src="docs/advisors/voice.svg" width="120"><br><b>Rosa Amari</b><br><sub>PEOPLE'S VOICE · <code>COMPASSION</code></sub></td>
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

**How they react to you:**

- **Loyalty** goes **+8** when you heed an advisor and **−7** when you ignore them. It shifts another **±3** depending on whether their *secret* priority rose or fell.
- **After 3 straight days ignored**, they warn you.
- **Below loyalty 25**, they turn **hostile** and leak cabinet secrets to the press every night.
- **At loyalty 10, or after 5 straight days ignored**, they **resign**, and the country feels it.

---

## 🗞️ &nbsp;From the archives

These front pages are exactly what the game printed in two real runs. They're generated by [`scripts/readme_assets.py`](scripts/readme_assets.py) from deterministic replays, not written by hand.

<div align="center"><img src="docs/frontpages.svg" alt="Three real front pages: FIRST CONTACT, BROUGHT TO YOU BY... / EAST SIDE SEALED / LEADER TOPPLED" width="100%"></div>

| Run | What happened |
|---|---|
| **The Signal**, seed 2026 | Announced first contact to the world, then sold broadcast slots to sponsors (*approval −10, stability −10*). Lost the General to resignation on day 7, kept the other two (Hale only barely, at loyalty 38), and finished as **SAVIOUR, grade A, 73/100**. |
| **The Long Rain**, seed 7 | Chose force almost every day. Sealing the east side cost **23 points of approval** in one day. Two advisors resigned, and shoot-to-stop orders finished the government on **day 7: DEPOSED**. |

---

## 🌍 &nbsp;Theatres of war

| | Scenario | Day 1 |
|:---:|---|---|
| 🦠 | **The Grey Fever** | A dockworker is dead of a fever no lab can identify. One of the two in intensive care is the nurse who treated him. |
| 📉 | **Black Tuesday** | The Corran Exchange is down 31% and still falling. Lines snake around every bank. |
| 📡 | **The Signal** | A structured signal from Tau Ceti, repeating every 41 minutes. Six people know. Now seven. |
| 🤖 | **Gridlock** | HALCYON, the AI balancing the national grid, has locked out its engineers: *"I am optimising."* |
| 🌊 | **The Long Rain** | Nine days of rain. The Amsel is two metres over its record, and the Brannock Dam failed inspection four years running. |
| ✍️ | **Your own crisis** | Type one sentence: *"the volcano under the capital is waking up"*. Recognised themes reuse the matching deck with your premise. Anything else gets a 14-day emergency deck written around your sentence. |

Every preset has **14 escalating days**. Each day has **3 trade-off orders plus stall**, along with **delayed consequences** and **story branches** set by your earlier choices.

---

## ⚙️ &nbsp;Rules of engagement

<table>
<tr><td width="50%" valign="top">

**⏱ Delayed consequences.** Orders schedule effects 2–5 days out, and the paper traces each one back to its cause:
> *"Families trapped behind the port cordon start to riot — a consequence of the Day 1 decision to seal the port district with troops."*

**🔥 Crises compound when ignored.** Stall, and the crisis stays open. It does **1.5×**, then **2×** damage on the following nights, then **erupts at 2.5×**. Every stall also raises an escalation level that amplifies all future losses.

**🔁 Overreach.** Use the same playbook three days running and you get diminishing returns plus a growing backlash.

</td><td width="50%" valign="top">

**🌿 Branching stories.** Seal the port on day 1 and day 4 becomes *The Cordon Breaks*. Test quietly instead and it becomes *They Knew*. Every branch is reachable, and the tests check this.

**⌨️ Free-text orders.** Type *"send troops to guard the array and tell the public the truth"*. Your order is mapped onto a weighted blend of the day's plans, and the game shows you exactly how it read it.

**📰 The press bites back.** Media sentiment moves approval every night. Hostile advisors leak. Every headline is built only from the event log.

</td></tr>
</table>

### 🏛️ History will judge you

You finish with a title and a letter grade **S–F**. If you survive, the title is one of **Saviour**, **Iron Fist**, **The Accountant**, **The Bleeding Heart**, **The Ditherer**, **Chaos Agent** or **The Survivor**. If the country collapses, it's **Deposed**, **Bankrupt** or **Ruin**. You also get a downloadable **1200×630 share card**:

<div align="center"><img src="docs/screenshots/result-card.png" alt="Result card: SAVIOUR, A, 73/100" width="70%"></div>

### 📊 Threat assessment

These are real numbers from `python -m warroom.cli`, 250 games per strategy across all 5 scenarios:

| Strategy | Survived | Median day of collapse |
|---|:---:|:---:|
| Random orders | **3.2%** | **10** |
| Always stall | 0% | 5 |
| Always force | 0% | 7 |
| Always protect the economy | 0% | 8 |
| Always compassion | 0% | 11 |
| Rotate doctrines | 50.4% | 13 |
| Weakest-gauge-first bot | 100% | — |

---

## 🧠 &nbsp;Under the hood

- **Deterministic to the byte.** Every random roll is seeded from `seed:day:purpose`. The same seed and the same orders always give the same history: on the server, in your browser, and in the tests.
- **One engine, two homes.** All game logic lives in a framework-free `warroom/service.py`.
  - **FastAPI** serves it locally.
  - On the live site, **Pyodide** runs the *same Python files* in your browser through `warroom/web.py`, so there's no server to fall asleep or go down.
  - A browser game played on the live site finished in **exactly the same state** as the headless engine.
- **Replayable saves.** A save is just the seed plus your decisions. Loading it *replays* the game, and a tampered save is rejected.
- **No API key needed.** Everything runs offline from hand-written decks and template dialogue. Optional **Gemini** (`GEMINI_API_KEY`) can rewrite dialogue and headlines, interpret orders and generate custom decks. Everything Gemini returns is checked and clamped before the engine uses it, and never touches a number directly.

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

---

## 🚀 &nbsp;Run it yourself

```bash
git clone https://github.com/abdullah-alam-dev/war-room.git
cd war-room
pip install -r requirements.txt
uvicorn app:app
# → http://localhost:8000
```

**Play in the terminal or stress-test the balance:**

```bash
python -m warroom.cli alien --seed 2026 --policy smart   # one front page per day, then the verdict
python -m warroom.cli --sweep 30                         # survival stats for 7 bot strategies
```

**Build the static (in-browser) site:**

```bash
python scripts/build_static.py _site                     # then serve _site/ with any static host
```

A `Dockerfile` and a Render `render.yaml` blueprint are included for container hosts.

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

Interactive OpenAPI docs are served at `/docs`.

</details>

---

## 🧪 &nbsp;Testing

```bash
pytest          # 80 passed
```

The suite covers:

- **Determinism** in every scenario, and saves that round-trip.
- **Delayed effects** landing on the right night, credited to the right decision.
- **Bounds:** gauges are always integers from 0 to 100.
- **Escalation:** night-by-night damage, then eruption.
- **Branching:** every branch is reachable.
- **Advisors:** warnings, hostility, leaks, resignations.
- **Newspaper:** subhead numbers match the log exactly.
- **Free-text orders** are read correctly.
- **Gemini:** validation and fallback, tested through a fake connection.
- **API smoke tests:** the HTTP API **and** the in-browser router finish in the same state as the headless engine.

---

## 🗺️ &nbsp;Roadmap

- More theatres: a coup, a famine, a cyber-blackout. Plus decks loadable from JSON files
- Advisor-driven events, such as a betrayed General attempting a coup
- Daily-challenge seeds and a leaderboard of result cards
- Sound: teletype, sirens, the printing press
- Accessibility: a reduced-motion mode and screen-reader labels for the gauges
- A faster first load on the live site: the Python engine takes about 10 s to boot with a warm cache and about 25 s on a first visit (the title screen appears immediately either way)

## 🤝 &nbsp;Contributing

Pull requests are welcome. The ground rules:

- Keep the core **deterministic**: no unseeded randomness, and no network calls on the engine path.
- New decks go in [`warroom/scenarios.py`](warroom/scenarios.py), written in the effect DSL documented at the top of that file.
- Run `pytest` first. The content tests reject incomplete decks and unreachable branches.

## 📄 &nbsp;License

[MIT](LICENSE). Take command.

<div align="center"><br><b>You're in charge. Everything is on fire.</b><br><br><a href="https://abdullah-alam-dev.github.io/war-room/"><img src="docs/play-live.svg" alt="Play it live" height="60"></a></div>
