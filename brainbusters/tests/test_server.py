from fastapi.testclient import TestClient

import server
from duell import Spielhalle

FRAGEN = [{"frage": f"F{i}?", "antworten": ["ja", "b", "c", "d"], "richtig": 0} for i in range(4)]


def neuer_client():
    server.halle = Spielhalle({"a": FRAGEN, "b": FRAGEN, "c": FRAGEN})
    return TestClient(server.app)


def test_freund_duell_von_anfang_bis_ende():
    client = neuer_client()
    code = client.post("/duelle/freund", json={"name": "Anna"}).json()["id"]
    assert client.post("/duelle/beitreten", json={"code": code, "name": "Ben"}).status_code == 200

    for _ in range(3):
        status = client.get(f"/duelle/{code}", params={"name": "Anna"}).json()
        am_zug = status["am_zug"]
        auswahl = client.get(f"/duelle/{code}", params={"name": am_zug}).json()["optionen"][0]
        client.post(f"/duelle/{code}/kategorie", json={"name": am_zug, "kategorie": auswahl})
        for name in ("Anna", "Ben"):
            antworten = client.post(f"/duelle/{code}/antworten", json={"name": name, "antworten": [0, 0]})
            assert antworten.status_code == 200

    ende = client.get(f"/duelle/{code}", params={"name": "Anna"}).json()
    # Beide haben dieselben Antworten auf dieselben Fragen gegeben: Gleichstand.
    assert ende["phase"] == "beendet"
    assert ende["punkte"]["Anna"] == ende["punkte"]["Ben"]
    assert ende["sieger"] is None


def test_zufallsgegner_ueber_die_api():
    client = neuer_client()
    erster = client.post("/duelle/zufall", json={"name": "Anna"}).json()
    assert erster["phase"] == "wartet_auf_gegner"
    zweiter = client.post("/duelle/zufall", json={"name": "Ben"}).json()
    assert zweiter["id"] == erster["id"] and zweiter["phase"] == "kategorie_waehlen"


def test_unbekannter_code_gibt_404():
    client = neuer_client()
    assert client.post("/duelle/beitreten", json={"code": "ZZZZZ", "name": "Ben"}).status_code == 404


def test_regelverstoss_gibt_400():
    client = neuer_client()
    code = client.post("/duelle/freund", json={"name": "Anna"}).json()["id"]
    antwort = client.post(f"/duelle/{code}/antworten", json={"name": "Anna", "antworten": [0, 0]})
    assert antwort.status_code == 400


def test_startseite_wird_ausgeliefert():
    antwort = neuer_client().get("/")
    assert antwort.status_code == 200
    assert "BRAIN" in antwort.text and "BUSTERS" in antwort.text


def test_rangliste_ueber_die_api():
    client = neuer_client()
    leer = client.get("/rangliste").json()
    assert leer == {"zeitraum": "gesamt", "tabelle": [], "anzahl": 0, "letzte": [], "ich": None}
    code = client.post("/duelle/freund", json={"name": "Anna"}).json()["id"]
    client.post("/duelle/beitreten", json={"code": code, "name": "Ben"})
    for _ in range(3):
        am_zug = client.get(f"/duelle/{code}", params={"name": "Anna"}).json()["am_zug"]
        auswahl = client.get(f"/duelle/{code}", params={"name": am_zug}).json()["optionen"][0]
        client.post(f"/duelle/{code}/kategorie", json={"name": am_zug, "kategorie": auswahl})
        for name in ("Anna", "Ben"):
            client.post(f"/duelle/{code}/antworten", json={"name": name, "antworten": [0, 0]})
    daten = client.get("/rangliste").json()
    assert [z["name"] for z in daten["tabelle"]] == ["Anna", "Ben"]   # gleicher Stand, nach Namen sortiert
    assert daten["tabelle"][0]["spiele"] == 1 and daten["letzte"][0]["spieler"] == ["Anna", "Ben"]


def test_ungueltiger_name_gibt_400():
    client = neuer_client()
    assert client.post("/duelle/freund", json={"name": ""}).status_code == 400
    assert client.post("/duelle/zufall", json={"name": "x" * 50}).status_code == 400


def test_rangliste_zeitraum_und_eigene_platzierung_ueber_die_api():
    client = neuer_client()
    code = client.post("/duelle/freund", json={"name": "Anna"}).json()["id"]
    client.post("/duelle/beitreten", json={"code": code, "name": "Ben"})
    for _ in range(3):
        am_zug = client.get(f"/duelle/{code}", params={"name": "Anna"}).json()["am_zug"]
        auswahl = client.get(f"/duelle/{code}", params={"name": am_zug}).json()["optionen"][0]
        client.post(f"/duelle/{code}/kategorie", json={"name": am_zug, "kategorie": auswahl})
        for name in ("Anna", "Ben"):
            client.post(f"/duelle/{code}/antworten", json={"name": name, "antworten": [0, 0]})
    woche = client.get("/rangliste", params={"zeitraum": "woche", "name": "Ben"}).json()
    assert woche["zeitraum"] == "woche" and woche["anzahl"] == 2 and woche["ich"]["name"] == "Ben"
    assert client.get("/rangliste", params={"zeitraum": "tag", "name": "Niemand"}).json()["ich"] is None
    assert client.get("/rangliste", params={"zeitraum": "jahr"}).status_code == 400
