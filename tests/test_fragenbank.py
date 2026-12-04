import json

import pytest

import fragenbank
from duell import Duell

ANTWORTEN = ["Elbe", "Weser", "Rhein", "Donau"]


def test_kategoriename_wird_zum_dateinamen():
    assert fragenbank.kategorie_name("  Film & Fernsehen ") == "film-fernsehen"
    assert fragenbank.kategorie_name("Länder und Städte") == "laender-und-staedte"


@pytest.mark.parametrize("text", ["", " ", "x", "!!"])
def test_ungueltiger_kategoriename(text):
    with pytest.raises(ValueError):
        fragenbank.kategorie_name(text)


@pytest.mark.parametrize("frage, antworten, richtig", [
    ("", ANTWORTEN, 0),                       # kein Fragetext
    ("F?", ["a", "b", "c"], 0),               # nur 3 Antworten
    ("F?", ["a", "b", "c", ""], 0),           # leere Antwort
    ("F?", ["a", "A", "c", "d"], 0),          # doppelte Antwort
    ("F?", ANTWORTEN, None),                  # keine richtige Antwort markiert
    ("F?", ANTWORTEN, 4),                     # Lösung außerhalb
    ("x" * 201, ANTWORTEN, 0),                # zu langer Fragetext
])
def test_ungueltige_frage_wird_abgelehnt(frage, antworten, richtig):
    with pytest.raises(ValueError):
        fragenbank.bereinige_frage(frage, antworten, richtig)


def test_frage_wird_gespeichert_und_sofort_genutzt(tmp_path):
    kategorien = {}
    name = fragenbank.fuege_hinzu(kategorien, tmp_path, "Rap", " Wer ist Sido? ", ANTWORTEN, 1)
    assert name == "rap"
    assert kategorien["rap"][0]["frage"] == "Wer ist Sido?"
    gespeichert = json.loads((tmp_path / "rap.json").read_text(encoding="utf-8"))
    assert gespeichert == kategorien["rap"]


def test_doppelte_frage_wird_abgelehnt(tmp_path):
    kategorien = {}
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "Wer?", ANTWORTEN, 0)
    with pytest.raises(ValueError):
        fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "WER?", ANTWORTEN, 0)


def test_loeschen_laesst_mindestens_zwei_fragen(tmp_path):
    kategorien = {}
    for i in range(3):
        fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", f"F{i}?", ANTWORTEN, 0)
    fragenbank.loesche(kategorien, tmp_path, "rap", "F0?")
    assert len(kategorien["rap"]) == 2
    with pytest.raises(ValueError):
        fragenbank.loesche(kategorien, tmp_path, "rap", "F1?")
    with pytest.raises(KeyError):
        fragenbank.loesche(kategorien, tmp_path, "rap", "gibt es nicht")


def test_leerer_ordner_bekommt_die_startfragen(tmp_path):
    vorlage = tmp_path / "vorlage"
    vorlage.mkdir()
    (vorlage / "a.json").write_text("[]", encoding="utf-8")
    ziel = tmp_path / "ziel"
    fragenbank.vorbereiten(ziel, vorlage)
    assert (ziel / "a.json").exists()


def test_kategorie_mit_zu_wenig_fragen_wird_nicht_angeboten():
    frage = {"frage": "F?", "antworten": ["a", "b", "c", "d"], "richtig": 0}
    duell = Duell("X", "Anna", {"voll": [frage, frage], "halb": [frage]})
    assert duell.offen == ["voll"] and duell.max_runden == 1
