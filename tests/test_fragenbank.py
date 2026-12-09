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


def test_frage_loeschen(tmp_path):
    kategorien = {}
    for i in range(2):
        fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", f"F{i}?", ANTWORTEN, 0)
    fragenbank.loesche(kategorien, tmp_path, "rap", "F0?")
    assert [f["frage"] for f in kategorien["rap"]] == ["F1?"]
    assert json.loads((tmp_path / "rap.json").read_text(encoding="utf-8")) == kategorien["rap"]
    with pytest.raises(KeyError):
        fragenbank.loesche(kategorien, tmp_path, "rap", "gibt es nicht")
    with pytest.raises(KeyError):
        fragenbank.loesche(kategorien, tmp_path, "unbekannt", "F1?")


def test_frage_aendern(tmp_path):
    kategorien = {}
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "Alt?", ANTWORTEN, 0)
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "Andere?", ANTWORTEN, 0)
    fragenbank.aendere_frage(kategorien, tmp_path, "rap", "Alt?", "Neu?", ["w", "x", "y", "z"], 3)
    assert kategorien["rap"][0] == {"frage": "Neu?", "antworten": ["w", "x", "y", "z"], "richtig": 3}
    gespeichert = json.loads((tmp_path / "rap.json").read_text(encoding="utf-8"))
    assert gespeichert == kategorien["rap"]


def test_frage_aendern_prueft_die_eingabe(tmp_path):
    kategorien = {}
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "Alt?", ANTWORTEN, 0)
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "Andere?", ANTWORTEN, 0)
    with pytest.raises(ValueError):   # Fragetext gibt es schon
        fragenbank.aendere_frage(kategorien, tmp_path, "rap", "Alt?", "andere?", ANTWORTEN, 0)
    with pytest.raises(ValueError):   # ungültige Antworten
        fragenbank.aendere_frage(kategorien, tmp_path, "rap", "Alt?", "Neu?", ["a"], 0)
    with pytest.raises(KeyError):
        fragenbank.aendere_frage(kategorien, tmp_path, "rap", "Gibt es nicht?", "Neu?", ANTWORTEN, 0)
    fragenbank.aendere_frage(kategorien, tmp_path, "rap", "Alt?", "Alt?", ANTWORTEN, 2)  # nur Lösung ändern
    assert kategorien["rap"][0]["richtig"] == 2


def test_kategorie_anlegen(tmp_path):
    kategorien = {}
    assert fragenbank.lege_kategorie_an(kategorien, tmp_path, " Film & TV ") == "film-tv"
    assert kategorien == {"film-tv": []}
    assert json.loads((tmp_path / "film-tv.json").read_text(encoding="utf-8")) == []
    with pytest.raises(ValueError):
        fragenbank.lege_kategorie_an(kategorien, tmp_path, "Film-TV")


def test_zu_viele_kategorien_werden_abgelehnt(tmp_path):
    kategorien = {f"k{i}": [] for i in range(fragenbank.MAX_KATEGORIEN)}
    with pytest.raises(ValueError):
        fragenbank.lege_kategorie_an(kategorien, tmp_path, "noch-eine")


def test_kategorie_umbenennen(tmp_path):
    kategorien = {}
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "F?", ANTWORTEN, 0)
    fragenbank.lege_kategorie_an(kategorien, tmp_path, "pop")
    assert fragenbank.benenne_kategorie_um(kategorien, tmp_path, "rap", "Hip Hop") == "hip-hop"
    assert "rap" not in kategorien and kategorien["hip-hop"][0]["frage"] == "F?"
    assert not (tmp_path / "rap.json").exists() and (tmp_path / "hip-hop.json").exists()
    with pytest.raises(ValueError):    # Ziel existiert schon
        fragenbank.benenne_kategorie_um(kategorien, tmp_path, "pop", "hip-hop")
    with pytest.raises(KeyError):
        fragenbank.benenne_kategorie_um(kategorien, tmp_path, "gibt-es-nicht", "neu")
    assert fragenbank.benenne_kategorie_um(kategorien, tmp_path, "pop", "pop") == "pop"  # gleicher Name: nichts passiert


def test_kategorie_loeschen(tmp_path):
    kategorien = {}
    fragenbank.fuege_hinzu(kategorien, tmp_path, "rap", "F?", ANTWORTEN, 0)
    fragenbank.loesche_kategorie(kategorien, tmp_path, "rap")
    assert kategorien == {} and not (tmp_path / "rap.json").exists()
    with pytest.raises(KeyError):
        fragenbank.loesche_kategorie(kategorien, tmp_path, "rap")


def test_kategoriename_kann_keinen_pfad_enthalten(tmp_path):
    assert fragenbank.kategorie_name("../../etc/passwd") == "etc-passwd"
    kategorien = {}
    fragenbank.lege_kategorie_an(kategorien, tmp_path / "fragen", "../ausbruch")
    assert [p.name for p in tmp_path.rglob("*.json")] == ["ausbruch.json"]
    assert (tmp_path / "fragen" / "ausbruch.json").exists()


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
