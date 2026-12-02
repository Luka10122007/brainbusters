"""Web-API für BrainBusters. Start: python -m uvicorn server:app"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from duell import Spielhalle
from quiz import lade_kategorien

app = FastAPI(title="BrainBusters")
halle = Spielhalle(lade_kategorien())


@app.get("/", include_in_schema=False)
def startseite():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


class Name(BaseModel):
    name: str


class Beitritt(Name):
    code: str


class Wahl(Name):
    kategorie: str


class Antworten(Name):
    antworten: list[int]


def _ausfuehren(aktion):
    try:
        return aktion()
    except KeyError as fehler:
        raise HTTPException(404, str(fehler.args[0]))
    except ValueError as fehler:
        raise HTTPException(400, str(fehler))


@app.post("/duelle/freund")
def freund_einladen(daten: Name):
    duell = halle.freund_einladen(daten.name)
    return {"id": duell.id, "hinweis": "Schick diesen Code an deinen Freund."}


@app.post("/duelle/beitreten")
def beitreten(daten: Beitritt):
    duell = _ausfuehren(lambda: halle.beitreten(daten.code, daten.name))
    return {"id": duell.id}


@app.post("/duelle/zufall")
def zufall(daten: Name):
    duell = halle.zufallsgegner(daten.name)
    return {"id": duell.id, "phase": duell.phase()}


@app.get("/duelle/{duell_id}")
def status(duell_id: str, name: str):
    return _ausfuehren(lambda: halle.hole(duell_id).ansicht(name))


@app.post("/duelle/{duell_id}/kategorie")
def kategorie_waehlen(duell_id: str, daten: Wahl):
    _ausfuehren(lambda: halle.hole(duell_id).waehle_kategorie(daten.name, daten.kategorie))
    return {"ok": True}


@app.post("/duelle/{duell_id}/antworten")
def antworten(duell_id: str, daten: Antworten):
    _ausfuehren(lambda: halle.hole(duell_id).antworte(daten.name, daten.antworten))
    return {"ok": True}
