"""Duell-Logik: zwei Spieler, abwechselnde Kategorienwahl, gleiche Fragen."""
import random
import string

from quiz import ist_richtig, mische_antworten
from rangliste import Rangliste
from spiel import FRAGEN_PRO_RUNDE, RUNDEN, sieger, waehle_fragen


MAX_NAME = 20


def pruefe_name(name):
    """Namen müssen 1 bis 20 Zeichen lang sein (Leerzeichen am Rand zählen nicht)."""
    name = str(name).strip()
    if not name or len(name) > MAX_NAME:
        raise ValueError(f"Der Name muss 1 bis {MAX_NAME} Zeichen lang sein.")
    return name


class Duell:
    def __init__(self, duell_id, spieler1, kategorien, bei_ende=None):
        self.bei_ende = bei_ende  # wird einmal aufgerufen, wenn das Duell beendet ist
        self._gemeldet = False
        self.id = duell_id
        self.spieler = [spieler1]
        self.kategorien = kategorien
        # nur Kategorien mit genug Fragen für eine Runde werden angeboten
        self.offen = [k for k, fragen in kategorien.items() if len(fragen) >= FRAGEN_PRO_RUNDE]
        self.max_runden = min(RUNDEN, len(self.offen))
        self.runden = []  # pro Runde: {"kategorie", "fragen", "antworten"}
        self.angebot = None

    # --- Zustand -----------------------------------------------------
    def beitreten(self, name):
        if len(self.spieler) >= 2:
            raise ValueError("Das Duell ist schon voll.")
        if name in self.spieler:
            raise ValueError("Dieser Name ist im Duell schon vergeben.")
        self.spieler.append(name)

    def _runde_fertig(self, runde):
        return len(runde["antworten"]) == 2

    def phase(self):
        if len(self.spieler) < 2:
            return "wartet_auf_gegner"
        if self.runden and not self._runde_fertig(self.runden[-1]):
            return "antworten"
        if len(self.runden) == self.max_runden:
            return "beendet"
        return "kategorie_waehlen"

    def waehler(self):
        return self.spieler[len(self.runden) % 2]

    def optionen(self):
        """Bis zu 3 Kategorien zur Auswahl, pro Runde fest."""
        if self.angebot is None:
            verfuegbar = [k for k in self.offen if self._spielbar(k)]
            self.angebot = random.sample(verfuegbar, min(3, len(verfuegbar)))
        return self.angebot

    def _spielbar(self, kategorie):
        """Eine Kategorie braucht genug Fragen. Sie kann inzwischen gelöscht oder umbenannt sein."""
        return len(self.kategorien.get(kategorie, [])) >= FRAGEN_PRO_RUNDE

    # --- Aktionen ----------------------------------------------------
    def waehle_kategorie(self, name, kategorie):
        if self.phase() != "kategorie_waehlen":
            raise ValueError("Gerade kann keine Kategorie gewählt werden.")
        if name != self.waehler():
            raise ValueError("Du bist nicht an der Reihe.")
        if kategorie not in self.optionen():
            raise ValueError("Diese Kategorie steht nicht zur Auswahl.")
        if not self._spielbar(kategorie):
            self.angebot = None  # neues Angebot, sobald der Spieler es erneut abruft
            raise ValueError("Diese Kategorie ist gerade nicht verfügbar. Bitte wähle neu.")
        self.offen.remove(kategorie)
        fragen = [mische_antworten(f) for f in waehle_fragen(self.kategorien[kategorie])]
        self.runden.append({"kategorie": kategorie, "fragen": fragen, "antworten": {}})
        self.angebot = None

    def antworte(self, name, antworten):
        if self.phase() != "antworten":
            raise ValueError("Gerade kann nicht geantwortet werden.")
        if name not in self.spieler:
            raise ValueError("Du spielst in diesem Duell nicht mit.")
        runde = self.runden[-1]
        if name in runde["antworten"]:
            raise ValueError("Du hast diese Runde schon geantwortet.")
        if len(antworten) != len(runde["fragen"]) or any(a not in range(-1, 4) for a in antworten):
            raise ValueError("Ungültige Antworten.")
        # -1 bedeutet: Zeit abgelaufen, keine Antwort
        runde["antworten"][name] = antworten
        if self.phase() == "beendet" and self.bei_ende and not self._gemeldet:
            self._gemeldet = True
            self.bei_ende(self)

    # --- Auswertung --------------------------------------------------
    def punkte(self):
        summe = {name: 0 for name in self.spieler}
        for runde in self.runden:
            for name, antworten in runde["antworten"].items():
                summe[name] += sum(ist_richtig(f, a) for f, a in zip(runde["fragen"], antworten))
        return summe

    def ansicht(self, name):
        """Was ein Spieler sehen darf: keine Lösungen, keine fremden Antworten."""
        if name not in self.spieler:
            raise ValueError("Du spielst in diesem Duell nicht mit.")
        phase = self.phase()
        daten = {"id": self.id, "phase": phase, "spieler": self.spieler,
                 "runde": len(self.runden), "runden_gesamt": self.max_runden,
                 "punkte": self.punkte()}
        if phase == "kategorie_waehlen":
            daten["am_zug"] = self.waehler()
            if name == self.waehler():
                daten["optionen"] = self.optionen()
        if phase == "antworten":
            runde = self.runden[-1]
            daten["kategorie"] = runde["kategorie"]
            daten["schon_geantwortet"] = name in runde["antworten"]
            if not daten["schon_geantwortet"]:
                daten["fragen"] = [{"frage": f["frage"], "antworten": f["antworten"]}
                                   for f in runde["fragen"]]
        if phase == "beendet":
            daten["sieger"] = sieger(self.punkte())
        return daten


class Spielhalle:
    """Verwaltet alle Duelle: Freunde über Code, Fremde über Warteschlange."""

    def __init__(self, kategorien, rangliste=None):
        self.kategorien = kategorien
        self.rangliste = rangliste or Rangliste()
        self.duelle = {}
        self.wartend = None

    def _neues_duell(self, name):
        while True:
            code = "".join(random.choices(string.ascii_uppercase, k=5))
            if code not in self.duelle:
                break
        self.duelle[code] = Duell(code, name, self.kategorien, self.rangliste.eintragen)
        return self.duelle[code]

    def hole(self, duell_id):
        if duell_id not in self.duelle:
            raise KeyError("Duell nicht gefunden.")
        return self.duelle[duell_id]

    def freund_einladen(self, name):
        return self._neues_duell(pruefe_name(name))

    def beitreten(self, code, name):
        duell = self.hole(code.upper())
        duell.beitreten(pruefe_name(name))
        return duell

    def zufallsgegner(self, name):
        name = pruefe_name(name)
        if self.wartend and self.wartend.spieler[0] != name:
            duell, self.wartend = self.wartend, None
            duell.beitreten(name)
            return duell
        if self.wartend is None:
            self.wartend = self._neues_duell(name)
        return self.wartend
