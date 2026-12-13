"""WAR ROOM — FastAPI server. Run: uvicorn app:app  →  http://localhost:8000

All game logic lives in warroom/service.py; this file only maps HTTP onto it and
stores JSON saves on disk. (The GitHub Pages build runs the same service in the browser.)
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from warroom.service import Service, ServiceError

ROOT = Path(__file__).parent
SAVE_DIR = Path(os.environ.get("WARROOM_SAVES", ROOT / "saves"))
SERVICE = Service()

app = FastAPI(title="WAR ROOM", version="1.0.0", description="You're in charge. Everything is on fire.")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.exception_handler(ServiceError)
def service_error(_: Request, e: ServiceError):
    return JSONResponse({"detail": e.detail}, status_code=e.status)


class NewGame(BaseModel):
    scenario: str | None = "pandemic"
    prompt: str | None = Field(None, max_length=200, description="One-sentence custom crisis; overrides `scenario`")
    seed: int | None = None
    leader: str = Field("The Leader", max_length=40)


class Decision(BaseModel):
    option_id: str | None = None
    order: str | None = Field(None, max_length=240)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/scenarios")
def scenarios():
    return SERVICE.scenarios()


@app.post("/api/games")
def new_game(req: NewGame):
    return SERVICE.new_game(req.scenario, req.prompt, req.seed, req.leader)


@app.get("/api/games/{gid}")
def get_game(gid: str):
    return SERVICE.get(gid)


@app.post("/api/games/{gid}/decide")
def decide(gid: str, req: Decision):
    return SERVICE.decide(gid, req.option_id, req.order)


@app.get("/api/games/{gid}/newspaper")
def get_newspaper(gid: str, day: int | None = None):
    return SERVICE.newspaper(gid, day)


@app.get("/api/games/{gid}/result")
def result(gid: str):
    return SERVICE.result(gid)


@app.get("/api/games/{gid}/card.svg")
def card(gid: str):
    return Response(SERVICE.card(gid), media_type="image/svg+xml",
                    headers={"Content-Disposition": f'inline; filename="warroom-{gid}.svg"'})


# ------------------------------------------------------------------ JSON saves (replayed on load)
@app.post("/api/games/{gid}/save")
def save(gid: str):
    data = SERVICE.export(gid)
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    path = SAVE_DIR / f"{gid}.json"
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return {"save_id": gid, "day": data["day"], "file": path.name}


@app.get("/api/saves")
def list_saves():
    if not SAVE_DIR.exists():
        return {"saves": []}
    out = []
    for p in sorted(SAVE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:20]:
        d = json.loads(p.read_text(encoding="utf-8"))
        out.append({"save_id": p.stem, "scenario": d["scenario"]["name"], "day": d["day"], "leader": d["leader"]})
    return {"saves": out}


@app.post("/api/saves/{save_id}/load")
def load(save_id: str):
    if not re.fullmatch(r"[a-f0-9]{12}", save_id):
        raise ServiceError(400, "Bad save id.")
    path = SAVE_DIR / f"{save_id}.json"
    if not path.exists():
        raise ServiceError(404, "No such save.")
    return SERVICE.load(json.loads(path.read_text(encoding="utf-8")))
