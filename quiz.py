"""BrainBusters - Iteration 0: eine Frage stellen und die Antwort prüfen."""
import json
from pathlib import Path

FRAGEN_DATEI = Path(__file__).parent / "fragen" / "allgemein.json"


def lade_fragen(datei=FRAGEN_DATEI):
    """Liest die Fragen aus einer JSON-Datei."""
    return json.loads(Path(datei).read_text(encoding="utf-8"))


def ist_richtig(frage, auswahl):
    """Prüft, ob die gewählte Antwort (0 bis 3) richtig ist."""
    return auswahl == frage["richtig"]


def main():
    frage = lade_fragen()[0]
    print(frage["frage"])
    for nummer, antwort in enumerate(frage["antworten"], start=1):
        print(f"  {nummer}) {antwort}")
    eingabe = input("Deine Antwort (1-4): ").strip()
    if eingabe not in ("1", "2", "3", "4"):
        print("Bitte gib eine Zahl von 1 bis 4 ein.")
        return
    print("Richtig!" if ist_richtig(frage, int(eingabe) - 1) else "Leider falsch.")


if __name__ == "__main__":
    main()
    input("Drücke Enter zum Beenden...")