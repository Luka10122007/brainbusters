"""Rangliste: Siege, Punkte und letzte Duelle, gespeichert in einer Datei."""
import json
import threading
from pathlib import Path

from spiel import sieger

PUNKTE_SIEG = 3
PUNKTE_UNENTSCHIEDEN = 1
MAX_LETZTE = 10


class Rangliste:
    def __init__(self, datei=None):
        self.datei = Path(datei) if datei else None
        self.spieler = {}  # Name -> Zähler
        self.letzte = []   # die letzten Duelle, neueste zuerst
        self._sperre = threading.Lock()
        self._laden()

    # --- Speichern und Laden ----------------------------------------
    def _laden(self):
        if not self.datei or not self.datei.exists():
            return
        try:
            daten = json.loads(self.datei.read_text(encoding="utf-8"))
            self.spieler, self.letzte = daten["spieler"], daten["letzte"]
        except (ValueError, KeyError, TypeError):
            # Kaputte Datei nicht überschreiben, sondern beiseitelegen
            self.datei.replace(self.datei.with_suffix(".defekt"))

    def _speichern(self):
        if not self.datei:
            return
        self.datei.parent.mkdir(parents=True, exist_ok=True)
        zwischen = self.datei.with_suffix(".tmp")
        zwischen.write_text(json.dumps({"spieler": self.spieler, "letzte": self.letzte},
                                       ensure_ascii=False, indent=2), encoding="utf-8")
        zwischen.replace(self.datei)

    # --- Eintragen und Auswerten ------------------------------------
    def eintragen(self, duell):
        """Wird einmal aufgerufen, wenn ein Duell beendet ist."""
        punkte = duell.punkte()
        gewinner = sieger(punkte)
        with self._sperre:
            for name in duell.spieler:
                z = self.spieler.setdefault(name, {"spiele": 0, "siege": 0, "unentschieden": 0,
                                                   "niederlagen": 0, "richtig": 0})
                z["spiele"] += 1
                z["richtig"] += punkte[name]
                if gewinner is None:
                    z["unentschieden"] += 1
                elif gewinner == name:
                    z["siege"] += 1
                else:
                    z["niederlagen"] += 1
            self.letzte.insert(0, {"spieler": list(duell.spieler), "punkte": punkte, "sieger": gewinner})
            del self.letzte[MAX_LETZTE:]
            self._speichern()

    def tabelle(self, limit=20):
        """Sortiert nach Punkten (3 pro Sieg, 1 pro Unentschieden), dann nach richtigen Antworten."""
        with self._sperre:
            zeilen = [{"name": n, **z, "punkte": PUNKTE_SIEG * z["siege"] + PUNKTE_UNENTSCHIEDEN * z["unentschieden"]}
                      for n, z in self.spieler.items()]
        zeilen.sort(key=lambda z: (-z["punkte"], -z["richtig"], z["name"].lower()))
        for platz, zeile in enumerate(zeilen, start=1):
            zeile["platz"] = platz
        return zeilen[:limit]

    def ansicht(self):
        with self._sperre:
            letzte = list(self.letzte)
        return {"tabelle": self.tabelle(), "letzte": letzte}
