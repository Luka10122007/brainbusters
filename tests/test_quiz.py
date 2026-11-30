from quiz import ist_richtig, lade_fragen


def test_richtige_antwort_wird_erkannt():
    assert ist_richtig({"richtig": 2}, 2)


def test_falsche_antwort_wird_erkannt():
    assert not ist_richtig({"richtig": 2}, 0)


def test_jede_frage_ist_vollstaendig():
    for frage in lade_fragen():
        assert frage["frage"]
        assert len(frage["antworten"]) == 4
        assert frage["richtig"] in range(4)
