"""Spielregeln: Runden, Punkte und Sieger."""
import random

RUNDEN = 3
FRAGEN_PRO_RUNDE = 2


def waehle_fragen(fragen, anzahl=FRAGEN_PRO_RUNDE):
    """Zieht zufällige Fragen ohne Wiederholung."""
    return random.sample(fragen, min(anzahl, len(fragen)))


def werfer(runde, spieler):
    """Wer in dieser Runde (ab 0) die Kategorie wählt: immer abwechselnd."""
    return spieler[runde % len(spieler)]


def sieger(punkte):
    """Gibt den Namen des Siegers zurück, bei Gleichstand None."""
    beste = max(punkte.values())
    vorne = [name for name, wert in punkte.items() if wert == beste]
    return vorne[0] if len(vorne) == 1 else None
