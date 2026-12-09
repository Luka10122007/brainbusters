import pytest

from duell import Duell, Spielhalle

FRAGEN = [{"frage": f"F{i}?", "antworten": ["ja", "b", "c", "d"], "richtig": 0} for i in range(4)]
KATEGORIEN = {"a": FRAGEN, "b": FRAGEN, "c": FRAGEN}


def neues_duell():
    duell = Duell("X", "Anna", KATEGORIEN)
    duell.beitreten("Ben")
    return duell


def runde_spielen(duell, anna_richtig=True, ben_richtig=True):
    """Wählt eine Kategorie und lässt beide antworten (richtig oder falsch)."""
    duell.waehle_kategorie(duell.waehler(), duell.optionen()[0])
    for name, richtig in (("Anna", anna_richtig), ("Ben", ben_richtig)):
        loesung = [f["richtig"] for f in duell.runden[-1]["fragen"]]
        duell.antworte(name, loesung if richtig else [(l + 1) % 4 for l in loesung])


def test_duell_wartet_auf_zweiten_spieler():
    assert Duell("X", "Anna", KATEGORIEN).phase() == "wartet_auf_gegner"


def test_gleicher_name_oder_dritter_spieler_wird_abgelehnt():
    duell = neues_duell()
    with pytest.raises(ValueError):
        duell.beitreten("Carl")
    with pytest.raises(ValueError):
        Duell("Y", "Anna", KATEGORIEN).beitreten("Anna")


def test_kategorie_waehlt_nur_wer_dran_ist():
    duell = neues_duell()
    with pytest.raises(ValueError):
        duell.waehle_kategorie("Ben", duell.optionen()[0])
    duell.waehle_kategorie("Anna", duell.optionen()[0])
    assert duell.phase() == "antworten"


def test_kategorienwahl_wechselt_zwischen_den_spielern():
    duell = neues_duell()
    assert duell.waehler() == "Anna"
    runde_spielen(duell)
    assert duell.waehler() == "Ben"


def test_ansicht_verraet_keine_loesung():
    duell = neues_duell()
    duell.waehle_kategorie("Anna", duell.optionen()[0])
    assert "richtig" not in duell.ansicht("Ben")["fragen"][0]


def test_doppelt_antworten_wird_abgelehnt():
    duell = neues_duell()
    duell.waehle_kategorie("Anna", duell.optionen()[0])
    duell.antworte("Anna", [0, 0])
    with pytest.raises(ValueError):
        duell.antworte("Anna", [0, 0])


def test_ungueltige_antworten_werden_abgelehnt():
    duell = neues_duell()
    duell.waehle_kategorie("Anna", duell.optionen()[0])
    for falsch in ([0], [0, 9], [0, 0, 0]):
        with pytest.raises(ValueError):
            duell.antworte("Anna", falsch)


def test_komplettes_duell_mit_sieger():
    duell = neues_duell()
    for _ in range(3):
        runde_spielen(duell, anna_richtig=True, ben_richtig=False)
    assert duell.phase() == "beendet"
    assert duell.punkte() == {"Anna": 6, "Ben": 0}
    assert duell.ansicht("Ben")["sieger"] == "Anna"


def test_freund_tritt_per_code_bei():
    halle = Spielhalle(KATEGORIEN)
    duell = halle.freund_einladen("Anna")
    halle.beitreten(duell.id.lower(), "Ben")
    assert duell.spieler == ["Anna", "Ben"]


def test_zufallsgegner_werden_zusammengebracht():
    halle = Spielhalle(KATEGORIEN)
    erstes = halle.zufallsgegner("Anna")
    assert erstes.phase() == "wartet_auf_gegner"
    assert halle.zufallsgegner("Anna") is erstes  # nicht gegen sich selbst
    zweites = halle.zufallsgegner("Ben")
    assert zweites is erstes and zweites.phase() == "kategorie_waehlen"
    assert halle.zufallsgegner("Carl") is not erstes


def test_zeit_abgelaufen_zaehlt_als_falsch():
    duell = neues_duell()
    duell.waehle_kategorie("Anna", duell.optionen()[0])
    duell.antworte("Anna", [-1, -1])
    assert duell.punkte()["Anna"] == 0


def test_kategorie_waehrend_des_spiels_geloescht_oder_umbenannt():
    kategorien = {"a": list(FRAGEN), "b": list(FRAGEN), "c": list(FRAGEN)}
    duell = Duell("X", "Anna", kategorien)
    duell.beitreten("Ben")
    angebot = list(duell.optionen())
    del kategorien[angebot[0]]                        # Admin löscht eine angebotene Kategorie
    with pytest.raises(ValueError):
        duell.waehle_kategorie("Anna", angebot[0])
    neu = duell.optionen()                            # neues Angebot ohne die gelöschte Kategorie
    assert angebot[0] not in neu and neu
    duell.waehle_kategorie("Anna", neu[0])            # Spiel läuft normal weiter
    assert duell.phase() == "antworten"


def test_kategorie_mit_zu_wenigen_fragen_wird_nachtraeglich_nicht_gespielt():
    kategorien = {"a": list(FRAGEN), "b": list(FRAGEN), "c": list(FRAGEN)}
    duell = Duell("X", "Anna", kategorien)
    duell.beitreten("Ben")
    waehlbar = duell.optionen()[0]
    kategorien[waehlbar] = kategorien[waehlbar][:1]   # nur noch 1 Frage
    with pytest.raises(ValueError):
        duell.waehle_kategorie("Anna", waehlbar)
    assert waehlbar not in duell.optionen()
