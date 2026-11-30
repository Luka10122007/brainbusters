import quiz
from spiel import sieger, waehle_fragen, werfer


def test_mehr_punkte_gewinnt():
    assert sieger({"A": 4, "B": 2}) == "A"


def test_gleichstand_ist_unentschieden():
    assert sieger({"A": 3, "B": 3}) is None


def test_kategorienwahl_wechselt_ab():
    assert [werfer(r, ["A", "B"]) for r in range(3)] == ["A", "B", "A"]


def test_keine_frage_doppelt():
    assert sorted(waehle_fragen([1, 2, 3], 3)) == [1, 2, 3]


def test_komplettes_spiel(monkeypatch, capsys):
    """Anna antwortet immer richtig, Ben immer falsch."""
    fragen = [{"frage": f"F{i}?", "antworten": ["ja", "b", "c", "d"], "richtig": 0}
              for i in range(2)]
    monkeypatch.setattr(quiz, "lade_kategorien", lambda: {"x": fragen, "y": fragen, "z": fragen})
    monkeypatch.setattr(quiz, "mische_antworten", lambda frage: frage)
    dran = []

    def eingabe(text):
        if text.startswith("Name Spieler 1"):
            return "Anna"
        if text.startswith("Name Spieler 2"):
            return "Ben"
        if "ist dran" in text:
            dran.append(text.split()[0])
            return ""
        if "Kategorie" in text:
            return "1"
        return "1" if dran[-1] == "Anna" else "2"

    monkeypatch.setattr("builtins.input", eingabe)
    quiz.main()
    ausgabe = capsys.readouterr().out
    assert "Anna: 6, Ben: 0" in ausgabe
    assert "Anna gewinnt!" in ausgabe
