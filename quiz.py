"""BrainBusters - Iteration 2: Duell zu zweit an einem Computer."""
import json
import random
from pathlib import Path

from spiel import RUNDEN, sieger, waehle_fragen, werfer

FRAGEN_ORDNER = Path(__file__).parent / "fragen"


def pruefe_frage(frage):
    """Meldet einen Fehler, wenn eine Frage unvollständig ist."""
    if not frage.get("frage"):
        raise ValueError("Fragetext fehlt")
    if len(frage.get("antworten", [])) != 4:
        raise ValueError(f"Genau 4 Antworten nötig: {frage['frage']}")
    if frage.get("richtig") not in (0, 1, 2, 3):
        raise ValueError(f"'richtig' muss 0 bis 3 sein: {frage['frage']}")


def lade_kategorien(ordner=FRAGEN_ORDNER):
    """Jede JSON-Datei im Ordner ist eine Kategorie."""
    kategorien = {}
    for datei in sorted(Path(ordner).glob("*.json")):
        fragen = json.loads(datei.read_text(encoding="utf-8"))
        for frage in fragen:
            pruefe_frage(frage)
        kategorien[datei.stem] = fragen
    return kategorien


def mische_antworten(frage):
    """Mischt die Antworten, damit die Lösung nicht immer an Stelle 1 steht."""
    antworten = list(frage["antworten"])
    loesung = antworten[frage["richtig"]]
    random.shuffle(antworten)
    return {"frage": frage["frage"], "antworten": antworten,
            "richtig": antworten.index(loesung)}


def ist_richtig(frage, auswahl):
    """Prüft, ob die gewählte Antwort (0 bis 3) richtig ist."""
    return auswahl == frage["richtig"]


HILFE_TEXT = """
--- Steuerung & Hilfe ---
  1 bis 4 (oder 1 bis 3)  Antwort bzw. Kategorie wählen, danach Enter
  h                       diese Hilfe anzeigen
Spielablauf: 3 Runden mit je 2 Fragen. Abwechselnd wählt ein Spieler die Kategorie.
Richtig = 1 Punkt. Wer am Ende mehr Punkte hat, gewinnt.
-------------------------
"""


def waehle_nummer(text, anzahl):
    """Fragt so lange, bis eine gültige Zahl eingegeben wird. 'h' zeigt die Hilfe."""
    gueltig = [str(n) for n in range(1, anzahl + 1)]
    while True:
        eingabe = input(f"{text} (1-{anzahl}, h = Hilfe): ").strip()
        if eingabe in gueltig:
            return int(eingabe) - 1
        if eingabe.lower() == "h":
            print(HILFE_TEXT)
        else:
            print("Ungültige Eingabe. Mit h bekommst du Hilfe.")


def stelle_frage(frage):
    """Zeigt eine Frage und gibt zurück, ob sie richtig beantwortet wurde."""
    print("\n" + frage["frage"])
    for nummer, antwort in enumerate(frage["antworten"], start=1):
        print(f"  {nummer}) {antwort}")
    richtig = ist_richtig(frage, waehle_nummer("Deine Antwort", 4))
    print("Richtig!" if richtig else "Leider falsch.")
    return richtig


def main():
    kategorien = lade_kategorien()
    offen = list(kategorien)
    erster = input("Name Spieler 1: ").strip() or "Spieler 1"
    zweiter = input("Name Spieler 2: ").strip() or "Spieler 2"
    if zweiter == erster:
        zweiter += " (2)"
    spieler = [erster, zweiter]
    punkte = {name: 0 for name in spieler}

    for runde in range(min(RUNDEN, len(offen))):
        print(f"\n=== Runde {runde + 1} ===")
        for nummer, name in enumerate(offen, start=1):
            print(f"  {nummer}) {name.capitalize()}")
        wahl = waehle_nummer(f"{werfer(runde, spieler)}, wähle eine Kategorie", len(offen))
        fragen = waehle_fragen(kategorien[offen.pop(wahl)])

        for name in spieler:
            input(f"\n{name} ist dran. Enter zum Starten...")
            for frage in fragen:
                punkte[name] += stelle_frage(mische_antworten(frage))

        print("\nStand: " + ", ".join(f"{n}: {p}" for n, p in punkte.items()))

    gewinner = sieger(punkte)
    print(f"\n{gewinner} gewinnt!" if gewinner else "\nUnentschieden!")


if __name__ == "__main__":
    main()
    input("Drücke Enter zum Beenden...")
