"""Füllt die Rangliste mit Beispieldaten, damit man die Reiter (Gesamt, 30 Tage, 7 Tage, 24 Std) ausprobieren kann.

Aufruf:  py demo_daten.py
Schreibt nach daten/rangliste.json. Eine vorhandene Datei wird nicht überschrieben, außer man ruft auf:
         py demo_daten.py --ueberschreiben
"""
import sys
import time
from pathlib import Path

from rangliste import Rangliste

DATEI = Path(__file__).parent / "daten" / "rangliste.json"
TAG = 86400


class Beispielduell:
    """Ersetzt ein echtes Duell: zwei Spieler und ihre Punkte."""

    def __init__(self, a, b, punkte_a, punkte_b):
        self.spieler = [a, b]
        self._punkte = {a: punkte_a, b: punkte_b}

    def punkte(self):
        return dict(self._punkte)


def fuelle(datei, jetzt=None):
    """Schreibt die Beispielduelle in die angegebene Rangliste-Datei und gibt die Anzahl zurück."""
    jetzt = jetzt or time.time()
    zeit = [jetzt]
    rangliste = Rangliste(datei, uhr=lambda: zeit[0])

    # (vor wie vielen Tagen, Sieger, Verlierer, Punkte Sieger, Punkte Verlierer)
    duelle = [
        (60, "Mia", "Tom", 6, 2), (45, "Mia", "Lena", 5, 3), (40, "Tom", "Lena", 4, 3),
        (20, "Lena", "Tom", 6, 1), (12, "Lena", "Mia", 5, 4), (9, "Tom", "Mia", 6, 0),
        (5, "Mia", "Tom", 6, 3), (3, "Jonas", "Lena", 5, 2), (2, "Jonas", "Tom", 6, 4),
        (0.5, "Jonas", "Mia", 4, 3), (0.2, "Sara", "Jonas", 6, 5), (0.1, "Sara", "Lena", 5, 5),
    ]
    for tage, a, b, pa, pb in sorted(duelle, reverse=True):
        zeit[0] = jetzt - tage * TAG
        rangliste.eintragen(Beispielduell(a, b, pa, pb))
    return len(duelle)


def main():
    if DATEI.exists() and "--ueberschreiben" not in sys.argv:
        print(f"{DATEI} gibt es schon. Deine echten Daten bleiben unberührt.")
        print("Zum Ersetzen: py demo_daten.py --ueberschreiben")
        return
    DATEI.unlink(missing_ok=True)
    anzahl = fuelle(DATEI)
    print(f"{anzahl} Beispielduelle gespeichert in {DATEI}")
    print("Starte jetzt den Server neu (py -m uvicorn server:app) und öffne die Startseite.")


if __name__ == "__main__":
    main()
