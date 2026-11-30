"""BrainBusters - Iteration 1: Kategorien wählen und Fragen prüfen."""
import json
import random
from pathlib import Path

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


def waehle_nummer(text, anzahl):
    """Fragt so lange, bis eine gültige Zahl eingegeben wird."""
    gueltig = [str(n) for n in range(1, anzahl + 1)]
    while True:
        eingabe = input(f"{text} (1-{anzahl}): ").strip()
        if eingabe in gueltig:
            return int(eingabe) - 1
        print("Ungültige Eingabe.")


def main():
    kategorien = lade_kategorien()
    namen = list(kategorien)
    for nummer, name in enumerate(namen, start=1):
        print(f"  {nummer}) {name.capitalize()}")
    name = namen[waehle_nummer("Wähle eine Kategorie", len(namen))]

    frage = mische_antworten(random.choice(kategorien[name]))
    print("\n" + frage["frage"])
    for nummer, antwort in enumerate(frage["antworten"], start=1):
        print(f"  {nummer}) {antwort}")
    auswahl = waehle_nummer("Deine Antwort", 4)
    print("Richtig!" if ist_richtig(frage, auswahl) else "Leider falsch.")


if __name__ == "__main__":
    main()
    input("Drücke Enter zum Beenden...")
