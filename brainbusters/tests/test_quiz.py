import json

import pytest

from quiz import ist_richtig, lade_kategorien, mische_antworten, pruefe_frage

GUT = {"frage": "Test?", "antworten": ["a", "b", "c", "d"], "richtig": 2}


def test_richtige_antwort_wird_erkannt():
    assert ist_richtig(GUT, 2)


def test_falsche_antwort_wird_erkannt():
    assert not ist_richtig(GUT, 0)


def test_alle_fragendateien_sind_gueltig():
    kategorien = lade_kategorien()
    assert len(kategorien) >= 3
    assert all(kategorien.values())


def test_neue_datei_wird_zur_kategorie(tmp_path):
    (tmp_path / "kino.json").write_text(json.dumps([GUT]), encoding="utf-8")
    assert list(lade_kategorien(tmp_path)) == ["kino"]


@pytest.mark.parametrize("aenderung", [
    {"frage": ""}, {"antworten": ["a", "b"]}, {"richtig": 4},
])
def test_fehlerhafte_frage_wird_abgelehnt(aenderung):
    with pytest.raises(ValueError):
        pruefe_frage({**GUT, **aenderung})


def test_mischen_behaelt_die_loesung():
    neu = mische_antworten(GUT)
    assert neu["antworten"][neu["richtig"]] == "c"


def test_hilfe_in_der_konsole(monkeypatch, capsys):
    """T58: 'h' (auch groß) zeigt die Hilfe an und fragt danach erneut; die Hilfe zählt nicht als Antwort."""
    import quiz
    eingaben = iter(["h", "H", "x", "2"])
    monkeypatch.setattr("builtins.input", lambda _="": next(eingaben))
    assert quiz.waehle_nummer("Antwort", 4) == 1
    ausgabe = capsys.readouterr().out
    assert ausgabe.count("Steuerung & Hilfe") == 2
    assert "Ungültige Eingabe" in ausgabe
