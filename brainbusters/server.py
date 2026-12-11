"""Web-API für BrainBusters. Start: python -m uvicorn server:app"""
import hmac
import os
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

import fragenbank
from duell import Spielhalle
from quiz import lade_kategorien
from rangliste import Rangliste
from spiel import FRAGEN_PRO_RUNDE

VORLAGE = Path(__file__).parent / "fragen"
# Wo die Fragen liegen: normalerweise im Ordner "fragen", per Umgebungsvariable änderbar
FRAGEN_ORDNER = Path(os.environ.get("FRAGEN_ORDNER", VORLAGE))
fragenbank.vorbereiten(FRAGEN_ORDNER, VORLAGE)

app = FastAPI(title="BrainBusters")
# Die Rangliste liegt in einer eigenen Datei, getrennt von den Fragen
DATEN_ORDNER = Path(os.environ.get("DATEN_ORDNER", Path(__file__).parent / "daten"))
halle = Spielhalle(lade_kategorien(FRAGEN_ORDNER), Rangliste(DATEN_ORDNER / "rangliste.json"))


def admin_passwort():
    # Zum Ausprobieren gilt "admin". Im Internet unbedingt ADMIN_PASSWORT setzen!
    return os.environ.get("ADMIN_PASSWORT", "admin")


def nur_admin(x_admin_passwort: str = Header(default="")):
    if not hmac.compare_digest(x_admin_passwort.encode(), admin_passwort().encode()):
        raise HTTPException(401, "Falsches Passwort.")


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
    duell = _ausfuehren(lambda: halle.freund_einladen(daten.name))
    return {"id": duell.id, "hinweis": "Schick diesen Code an deinen Freund."}


@app.post("/duelle/beitreten")
def beitreten(daten: Beitritt):
    duell = _ausfuehren(lambda: halle.beitreten(daten.code, daten.name))
    return {"id": duell.id}


@app.post("/duelle/zufall")
def zufall(daten: Name):
    duell = _ausfuehren(lambda: halle.zufallsgegner(daten.name))
    return {"id": duell.id, "phase": duell.phase()}


@app.get("/rangliste")
def rangliste(zeitraum: str = "gesamt", name: str | None = None):
    """Globale Rangliste. zeitraum: gesamt, monat (30 Tage), woche (7 Tage) oder tag (24 Stunden)."""
    return _ausfuehren(lambda: halle.rangliste.ansicht(zeitraum, name))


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


# --- Admin: Fragen verwalten -------------------------------------------
class NeueFrage(BaseModel):
    kategorie: str
    frage: str
    antworten: list[str]
    richtig: int | None = None


class FrageAendern(NeueFrage):
    alte_frage: str


class KategorieName(BaseModel):
    name: str


class KategorieUmbenennen(BaseModel):
    name: str
    neuer_name: str


class FrageLoeschen(BaseModel):
    kategorie: str
    frage: str


@app.get("/admin", include_in_schema=False)
def admin_seite():
    return FileResponse(Path(__file__).parent / "static" / "admin.html")


@app.get("/admin/fragen", dependencies=[Depends(nur_admin)])
def fragen_anzeigen():
    return halle.kategorien


@app.post("/admin/fragen", dependencies=[Depends(nur_admin)])
def frage_hinzufuegen(daten: NeueFrage):
    name = _ausfuehren(lambda: fragenbank.fuege_hinzu(
        halle.kategorien, FRAGEN_ORDNER, daten.kategorie, daten.frage, daten.antworten, daten.richtig))
    return {"ok": True, "kategorie": name, "anzahl": len(halle.kategorien[name])}


@app.post("/admin/fragen/loeschen", dependencies=[Depends(nur_admin)])
def frage_loeschen(daten: FrageLoeschen):
    _ausfuehren(lambda: fragenbank.loesche(halle.kategorien, FRAGEN_ORDNER, daten.kategorie, daten.frage))
    return {"ok": True}


@app.post("/admin/fragen/aendern", dependencies=[Depends(nur_admin)])
def frage_aendern(daten: FrageAendern):
    _ausfuehren(lambda: fragenbank.aendere_frage(
        halle.kategorien, FRAGEN_ORDNER, daten.kategorie, daten.alte_frage,
        daten.frage, daten.antworten, daten.richtig))
    return {"ok": True}


@app.get("/admin/kategorien", dependencies=[Depends(nur_admin)])
def kategorien_anzeigen():
    return [{"name": name, "anzahl": len(fragen), "spielbar": len(fragen) >= FRAGEN_PRO_RUNDE}
            for name, fragen in halle.kategorien.items()]


@app.post("/admin/kategorien", dependencies=[Depends(nur_admin)])
def kategorie_anlegen(daten: KategorieName):
    name = _ausfuehren(lambda: fragenbank.lege_kategorie_an(halle.kategorien, FRAGEN_ORDNER, daten.name))
    return {"ok": True, "kategorie": name}


@app.post("/admin/kategorien/umbenennen", dependencies=[Depends(nur_admin)])
def kategorie_umbenennen(daten: KategorieUmbenennen):
    name = _ausfuehren(lambda: fragenbank.benenne_kategorie_um(
        halle.kategorien, FRAGEN_ORDNER, daten.name, daten.neuer_name))
    return {"ok": True, "kategorie": name}


@app.post("/admin/kategorien/loeschen", dependencies=[Depends(nur_admin)])
def kategorie_loeschen(daten: KategorieName):
    _ausfuehren(lambda: fragenbank.loesche_kategorie(halle.kategorien, FRAGEN_ORDNER, daten.name))
    return {"ok": True}
