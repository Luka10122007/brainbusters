import json

import pytest

from duell import Duell, Spielhalle, pruefe_name
from rangliste import Rangliste

FRAGEN = [{"frage": f"F{i}?", "antworten": ["ja", "b", "c", "d"], "richtig": 0} for i in range(2)]
KATEGORIEN = {"a": FRAGEN, "b": FRAGEN, "c": FRAGEN}


def spiele_duell(halle, name1, name2, richtig1, richtig2):
    """Spielt ein ganzes Duell. richtig1/2: True = alles richtig, False = alles falsch."""
    duell = halle.freund_einladen(name1)
    halle.beitreten(duell.id, name2)
    for _ in range(3):
        duell.waehle_kategorie(duell.waehler(), duell.optionen()[0])
        loesung = [f["richtig"] for f in duell.runden[-1]["fragen"]]
        for name, richtig in ((name1, richtig1), (name2, richtig2)):
            duell.antworte(name, loesung if richtig else [(a + 1) % 4 for a in loesung])
    return duell


def zeile(rangliste, name):
    return next(z for z in rangliste.tabelle() if z["name"] == name)


def test_sieg_niederlage_und_punkte():
    halle = Spielhalle(KATEGORIEN)
    spiele_duell(halle, "Anna", "Ben", True, False)
    anna, ben = zeile(halle.rangliste, "Anna"), zeile(halle.rangliste, "Ben")
    assert (anna["siege"], anna["niederlagen"], anna["richtig"], anna["punkte"]) == (1, 0, 6, 3)
    assert (ben["siege"], ben["niederlagen"], ben["richtig"], ben["punkte"]) == (0, 1, 0, 0)


def test_unentschieden_gibt_beiden_einen_punkt():
    halle = Spielhalle(KATEGORIEN)
    spiele_duell(halle, "Anna", "Ben", True, True)
    assert zeile(halle.rangliste, "Anna")["punkte"] == zeile(halle.rangliste, "Ben")["punkte"] == 1
    assert halle.rangliste.letzte[0]["sieger"] is None


def test_platzierung_nach_punkten_dann_richtigen_antworten():
    halle = Spielhalle(KATEGORIEN)
    spiele_duell(halle, "Anna", "Ben", True, False)    # Anna 3 Punkte
    spiele_duell(halle, "Cleo", "Dan", True, False)    # Cleo 3 Punkte, gleiche Richtige
    spiele_duell(halle, "Ben", "Dan", True, True)      # Ben und Dan je +1
    namen = [z["name"] for z in halle.rangliste.tabelle()]
    assert namen == ["Anna", "Cleo", "Ben", "Dan"]
    assert [z["platz"] for z in halle.rangliste.tabelle()] == [1, 2, 3, 4]


def test_duell_wird_nur_einmal_gezaehlt():
    halle = Spielhalle(KATEGORIEN)
    duell = spiele_duell(halle, "Anna", "Ben", True, False)
    with pytest.raises(ValueError):
        duell.antworte("Anna", [0, 0])
    assert zeile(halle.rangliste, "Anna")["spiele"] == 1


def test_laufendes_duell_zaehlt_noch_nicht():
    halle = Spielhalle(KATEGORIEN)
    duell = halle.freund_einladen("Anna")
    halle.beitreten(duell.id, "Ben")
    assert halle.rangliste.tabelle() == []


def test_nur_die_letzten_zehn_duelle_werden_gezeigt():
    halle = Spielhalle(KATEGORIEN)
    for _ in range(12):
        spiele_duell(halle, "Anna", "Ben", True, False)
    assert len(halle.rangliste.letzte) == 10
    assert zeile(halle.rangliste, "Anna")["spiele"] == 12


def test_rangliste_bleibt_nach_neustart_erhalten(tmp_path):
    datei = tmp_path / "daten" / "rangliste.json"
    spiele_duell(Spielhalle(KATEGORIEN, Rangliste(datei)), "Anna", "Ben", True, False)
    neu = Rangliste(datei)  # wie nach einem Neustart des Servers
    assert zeile(neu, "Anna")["siege"] == 1 and len(neu.letzte) == 1


def test_kaputte_datei_wird_beiseitegelegt(tmp_path):
    datei = tmp_path / "rangliste.json"
    datei.write_text("{kaputt", encoding="utf-8")
    assert Rangliste(datei).tabelle() == []
    assert (tmp_path / "rangliste.defekt").exists()


@pytest.mark.parametrize("name", ["", "   ", "x" * 21])
def test_ungueltige_namen_werden_abgelehnt(name):
    halle = Spielhalle(KATEGORIEN)
    with pytest.raises(ValueError):
        pruefe_name(name)
    with pytest.raises(ValueError):
        halle.freund_einladen(name)
    with pytest.raises(ValueError):
        halle.zufallsgegner(name)


def test_name_wird_von_leerzeichen_befreit():
    assert pruefe_name("  Anna ") == "Anna"


# --- Zeiträume und eigene Platzierung (globale Rangliste) -----------------------------

TAG = 86400


class Uhr:
    """Eine Uhr, die wir in Tests selbst vorstellen können."""
    def __init__(self, start=1_000_000):
        self.jetzt = start

    def __call__(self):
        return self.jetzt


def halle_mit_uhr(uhr, datei=None):
    return Spielhalle(KATEGORIEN, Rangliste(datei, uhr=uhr))


def test_zeitraeume_zaehlen_nur_duelle_im_zeitraum():
    uhr = Uhr()
    halle = halle_mit_uhr(uhr)
    spiele_duell(halle, "Alt", "Ben", True, False)          # vor 40 Tagen
    uhr.jetzt += 33 * TAG
    spiele_duell(halle, "Mittel", "Ben", True, False)       # vor 7 Tagen minus eine Stunde
    uhr.jetzt += 7 * TAG - 3600
    spiele_duell(halle, "Neu", "Ben", True, False)          # gerade eben
    r = halle.rangliste
    namen = lambda zeitraum: sorted(z["name"] for z in r.tabelle(zeitraum))
    assert namen("gesamt") == ["Alt", "Ben", "Mittel", "Neu"]
    assert namen("monat") == ["Ben", "Mittel", "Neu"]
    assert namen("woche") == ["Ben", "Mittel", "Neu"]
    uhr.jetzt += 2 * 3600                                   # "Mittel" fällt aus den 7 Tagen
    assert namen("woche") == ["Ben", "Neu"]
    assert namen("tag") == ["Ben", "Neu"]                   # das letzte Duell ist erst 2 Stunden her
    uhr.jetzt += 23 * 3600                                  # jetzt sind es 25 Stunden
    assert namen("tag") == []
    uhr.jetzt += 31 * TAG
    assert namen("monat") == [] and namen("gesamt") == ["Alt", "Ben", "Mittel", "Neu"]


def test_zeitraum_zaehler_stimmen():
    uhr = Uhr()
    halle = halle_mit_uhr(uhr)
    spiele_duell(halle, "Anna", "Ben", True, False)
    uhr.jetzt += 10 * TAG
    spiele_duell(halle, "Ben", "Anna", True, False)
    monat = {z["name"]: z for z in halle.rangliste.tabelle("monat")}
    woche = {z["name"]: z for z in halle.rangliste.tabelle("woche")}
    assert (monat["Anna"]["siege"], monat["Anna"]["niederlagen"], monat["Anna"]["punkte"]) == (1, 1, 3)
    assert (woche["Ben"]["siege"], woche["Ben"]["spiele"], woche["Anna"]["niederlagen"]) == (1, 1, 1)


def test_unbekannter_zeitraum_wird_abgelehnt():
    with pytest.raises(ValueError):
        Rangliste().tabelle("jahr")


def test_eigene_platzierung_auch_ausserhalb_der_top_liste():
    halle = Spielhalle(KATEGORIEN)
    for i in range(4):
        spiele_duell(halle, f"Spieler{i}", "Verlierer", True, False)
    ansicht = halle.rangliste.ansicht(name="Verlierer", limit=3)
    assert len(ansicht["tabelle"]) == 3 and ansicht["anzahl"] == 5
    assert ansicht["ich"]["platz"] == 5 and ansicht["ich"]["niederlagen"] == 4
    assert halle.rangliste.ansicht(name="Unbekannt")["ich"] is None
    assert halle.rangliste.ansicht()["ich"] is None


def test_verlauf_bleibt_nach_neustart_erhalten(tmp_path):
    uhr, datei = Uhr(), tmp_path / "rangliste.json"
    spiele_duell(halle_mit_uhr(uhr, datei), "Anna", "Ben", True, False)
    neu = Rangliste(datei, uhr=uhr)
    assert [z["name"] for z in neu.tabelle("woche")] == ["Anna", "Ben"]


def test_aeltere_datei_ohne_verlauf_wird_weiter_gelesen(tmp_path):
    datei = tmp_path / "rangliste.json"
    alt = {"spieler": {"Anna": {"spiele": 1, "siege": 1, "unentschieden": 0, "niederlagen": 0, "richtig": 4}}, "letzte": []}
    datei.write_text(json.dumps(alt), encoding="utf-8")
    r = Rangliste(datei)
    assert r.tabelle("gesamt")[0]["name"] == "Anna" and r.tabelle("woche") == []


def test_verlauf_ist_begrenzt(monkeypatch):
    import rangliste
    monkeypatch.setattr(rangliste, "MAX_VERLAUF", 3)
    halle = Spielhalle(KATEGORIEN)
    for _ in range(5):
        spiele_duell(halle, "Anna", "Ben", True, False)
    assert len(halle.rangliste.verlauf) == 3
    assert zeile(halle.rangliste, "Anna")["spiele"] == 5       # "gesamt" zählt trotzdem alle
    assert halle.rangliste.tabelle("monat")[0]["spiele"] == 3
