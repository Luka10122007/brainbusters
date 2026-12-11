"""Globale Rangliste: Siege, Punkte, Zeiträume und letzte Duelle, gespeichert in einer Datei."""
import copy
import json
import threading
import time
from pathlib import Path

from spiel import sieger

PUNKTE_SIEG = 3
PUNKTE_UNENTSCHIEDEN = 1
MAX_LETZTE = 10
MAX_VERLAUF = 5000  # so viele beendete Duelle werden für die Zeiträume gemerkt
# Zeiträume in Tagen. "gesamt" = seit Beginn. Es sind gleitende Zeiträume (z. B. die letzten 7 Tage).
ZEITRAEUME = {"gesamt": None, "monat": 30, "woche": 7, "tag": 1}


def _leer():
    return {"spiele": 0, "siege": 0, "unentschieden": 0, "niederlagen": 0, "richtig": 0}


def _zaehle(zaehler, name, punkte, gewinner):
    """Trägt ein beendetes Duell in die Zähler eines Spielers ein."""
    zaehler["spiele"] += 1
    zaehler["richtig"] += punkte[name]
    if gewinner is None:
        zaehler["unentschieden"] += 1
    elif gewinner == name:
        zaehler["siege"] += 1
    else:
        zaehler["niederlagen"] += 1


class Rangliste:
    def __init__(self, datei=None, uhr=time.time):
        self.datei = Path(datei) if datei else None
        self._uhr = uhr    # austauschbar, damit Tests die Zeit steuern können
        self.spieler = {}  # Name -> Zähler seit Beginn
        self.letzte = []   # die letzten Duelle, neueste zuerst
        self.verlauf = []  # alle beendeten Duelle mit Zeitstempel, älteste zuerst
        self._sperre = threading.Lock()
        self._laden()

    # --- Speichern und Laden ----------------------------------------
    def _laden(self):
        if not self.datei or not self.datei.exists():
            return
        try:
            daten = json.loads(self.datei.read_text(encoding="utf-8"))
            self.spieler, self.letzte = daten["spieler"], daten["letzte"]
            self.verlauf = daten.get("verlauf", [])  # ältere Dateien kennen noch keinen Verlauf
            if not isinstance(self.verlauf, list):
                raise TypeError("verlauf")
        except (ValueError, KeyError, TypeError):
            # Kaputte Datei nicht überschreiben, sondern beiseitelegen
            self.spieler, self.letzte, self.verlauf = {}, [], []
            self.datei.replace(self.datei.with_suffix(".defekt"))

    def _speichern(self):
        if not self.datei:
            return
        self.datei.parent.mkdir(parents=True, exist_ok=True)
        zwischen = self.datei.with_suffix(".tmp")
        zwischen.write_text(json.dumps({"spieler": self.spieler, "letzte": self.letzte, "verlauf": self.verlauf},
                                       ensure_ascii=False, indent=2), encoding="utf-8")
        zwischen.replace(self.datei)

    # --- Eintragen und Auswerten ------------------------------------
    def eintragen(self, duell):
        """Wird einmal aufgerufen, wenn ein Duell beendet ist."""
        punkte = duell.punkte()
        gewinner = sieger(punkte)
        with self._sperre:
            for name in duell.spieler:
                _zaehle(self.spieler.setdefault(name, _leer()), name, punkte, gewinner)
            self.letzte.insert(0, {"spieler": list(duell.spieler), "punkte": punkte, "sieger": gewinner})
            del self.letzte[MAX_LETZTE:]
            self.verlauf.append({"zeit": int(self._uhr()), "spieler": list(duell.spieler),
                                 "punkte": punkte, "sieger": gewinner})
            del self.verlauf[:-MAX_VERLAUF]
            self._speichern()

    def _alle_zeilen(self, zeitraum):
        """Alle Spieler eines Zeitraums, sortiert: Punkte (3 pro Sieg, 1 pro Unentschieden), dann richtige Antworten."""
        if zeitraum not in ZEITRAEUME:
            raise ValueError("Unbekannter Zeitraum. Erlaubt: " + ", ".join(ZEITRAEUME))
        tage = ZEITRAEUME[zeitraum]
        with self._sperre:
            if tage is None:
                zaehler = copy.deepcopy(self.spieler)
            else:
                seit = self._uhr() - tage * 86400
                zaehler = {}
                for eintrag in self.verlauf:
                    if eintrag["zeit"] >= seit:
                        for name in eintrag["spieler"]:
                            _zaehle(zaehler.setdefault(name, _leer()), name, eintrag["punkte"], eintrag["sieger"])
        zeilen = [{"name": n, **z, "punkte": PUNKTE_SIEG * z["siege"] + PUNKTE_UNENTSCHIEDEN * z["unentschieden"]}
                  for n, z in zaehler.items()]
        zeilen.sort(key=lambda z: (-z["punkte"], -z["richtig"], z["name"].lower()))
        for platz, zeile in enumerate(zeilen, start=1):
            zeile["platz"] = platz
        return zeilen

    def tabelle(self, zeitraum="gesamt", limit=20):
        return self._alle_zeilen(zeitraum)[:limit]

    def ansicht(self, zeitraum="gesamt", name=None, limit=20):
        """Alles, was die Webseite braucht: Tabelle, eigener Platz, Spielerzahl, letzte Duelle."""
        zeilen = self._alle_zeilen(zeitraum)
        with self._sperre:
            letzte = list(self.letzte)
        return {"zeitraum": zeitraum, "tabelle": zeilen[:limit], "anzahl": len(zeilen), "letzte": letzte,
                "ich": next((z for z in zeilen if z["name"] == name), None) if name else None}
