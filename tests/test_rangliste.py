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
