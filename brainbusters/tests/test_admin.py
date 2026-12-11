from fastapi.testclient import TestClient

import server
from duell import Spielhalle

KOPF = {"X-Admin-Passwort": "admin"}
FRAGE = {"kategorie": "Rap", "frage": "Wer ist Sido?", "antworten": ["Rapper", "Koch", "Pilot", "Maler"], "richtig": 0}


def client(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "FRAGEN_ORDNER", tmp_path)
    monkeypatch.setattr(server, "halle", Spielhalle({}))
    monkeypatch.delenv("ADMIN_PASSWORT", raising=False)
    return TestClient(server.app)


def test_ohne_passwort_kein_zugriff(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert c.get("/admin/fragen").status_code == 401
    assert c.post("/admin/fragen", json=FRAGE).status_code == 401
    assert c.post("/admin/fragen", json=FRAGE, headers={"X-Admin-Passwort": "falsch"}).status_code == 401
    assert not list(tmp_path.glob("*.json"))


def test_passwort_aus_umgebungsvariable(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    monkeypatch.setenv("ADMIN_PASSWORT", "geheim")
    assert c.get("/admin/fragen", headers=KOPF).status_code == 401
    assert c.get("/admin/fragen", headers={"X-Admin-Passwort": "geheim"}).status_code == 200


def test_frage_hinzufuegen_anzeigen_loeschen(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for text in ("Wer ist Sido?", "Wer ist Kollegah?", "Wer ist Bushido?"):
        antwort = c.post("/admin/fragen", json={**FRAGE, "frage": text}, headers=KOPF)
        assert antwort.status_code == 200
    assert antwort.json() == {"ok": True, "kategorie": "rap", "anzahl": 3}
    assert len(c.get("/admin/fragen", headers=KOPF).json()["rap"]) == 3
    assert (tmp_path / "rap.json").exists()
    loeschen = c.post("/admin/fragen/loeschen", json={"kategorie": "rap", "frage": "Wer ist Sido?"}, headers=KOPF)
    assert loeschen.status_code == 200
    assert len(server.halle.kategorien["rap"]) == 2


def test_fehlerhafte_eingabe_gibt_400(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    schlecht = {**FRAGE, "antworten": ["a", "b"]}
    assert c.post("/admin/fragen", json=schlecht, headers=KOPF).status_code == 400
    ohne_loesung = {**FRAGE, "richtig": None}
    assert c.post("/admin/fragen", json=ohne_loesung, headers=KOPF).status_code == 400


def test_neue_frage_kommt_im_duell_vor(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for text in ("Frage A?", "Frage B?"):
        c.post("/admin/fragen", json={**FRAGE, "frage": text}, headers=KOPF)
    code = c.post("/duelle/freund", json={"name": "Anna"}).json()["id"]
    c.post("/duelle/beitreten", json={"code": code, "name": "Ben"})
    status = c.get(f"/duelle/{code}", params={"name": "Anna"}).json()
    assert status["optionen"] == ["rap"]


def test_adminseite_wird_ausgeliefert(tmp_path, monkeypatch):
    assert "Fragen verwalten" in client(tmp_path, monkeypatch).get("/admin").text


def eingeloggt(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    c.headers.update(KOPF)
    return c


def test_neue_endpunkte_brauchen_das_passwort(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for pfad, daten in (("/admin/kategorien", {"name": "x"}), ("/admin/kategorien/umbenennen", {"name": "x", "neuer_name": "y"}),
                        ("/admin/kategorien/loeschen", {"name": "x"}),
                        ("/admin/fragen/aendern", {**FRAGE, "alte_frage": "x"})):
        assert c.post(pfad, json=daten).status_code == 401
    assert c.get("/admin/kategorien").status_code == 401


def test_kategorie_anlegen_umbenennen_loeschen(tmp_path, monkeypatch):
    c = eingeloggt(tmp_path, monkeypatch)
    assert c.post("/admin/kategorien", json={"name": "Film"}).json() == {"ok": True, "kategorie": "film"}
    assert c.post("/admin/kategorien", json={"name": "film"}).status_code == 400          # gibt es schon
    assert c.get("/admin/kategorien").json() == [{"name": "film", "anzahl": 0, "spielbar": False}]
    assert c.post("/admin/kategorien/umbenennen", json={"name": "film", "neuer_name": "Kino"}).json()["kategorie"] == "kino"
    assert c.post("/admin/kategorien/umbenennen", json={"name": "film", "neuer_name": "x1"}).status_code == 404
    assert c.post("/admin/kategorien/loeschen", json={"name": "kino"}).status_code == 200
    assert c.post("/admin/kategorien/loeschen", json={"name": "kino"}).status_code == 404
    assert c.get("/admin/kategorien").json() == []
    assert not list(tmp_path.glob("*.json"))


def test_kategorie_wird_spielbar_mit_zwei_fragen(tmp_path, monkeypatch):
    c = eingeloggt(tmp_path, monkeypatch)
    c.post("/admin/kategorien", json={"name": "Rap"})
    c.post("/admin/fragen", json={**FRAGE, "frage": "A?"})
    assert c.get("/admin/kategorien").json()[0]["spielbar"] is False
    c.post("/admin/fragen", json={**FRAGE, "frage": "B?"})
    assert c.get("/admin/kategorien").json() == [{"name": "rap", "anzahl": 2, "spielbar": True}]


def test_frage_aendern_ueber_die_api(tmp_path, monkeypatch):
    c = eingeloggt(tmp_path, monkeypatch)
    c.post("/admin/fragen", json=FRAGE)
    neu = {**FRAGE, "alte_frage": "Wer ist Sido?", "frage": "Wer ist Sido wirklich?", "richtig": 2}
    assert c.post("/admin/fragen/aendern", json=neu).status_code == 200
    gespeichert = c.get("/admin/fragen").json()["rap"][0]
    assert gespeichert["frage"] == "Wer ist Sido wirklich?" and gespeichert["richtig"] == 2
    assert c.post("/admin/fragen/aendern", json={**neu, "alte_frage": "Gibt es nicht?"}).status_code == 404
    assert c.post("/admin/fragen/aendern", json={**neu, "alte_frage": "Wer ist Sido wirklich?", "antworten": ["a"]}).status_code == 400


def test_alle_fragen_einer_kategorie_loeschen_ist_erlaubt(tmp_path, monkeypatch):
    c = eingeloggt(tmp_path, monkeypatch)
    c.post("/admin/fragen", json=FRAGE)
    assert c.post("/admin/fragen/loeschen", json={"kategorie": "rap", "frage": "Wer ist Sido?"}).status_code == 200
    assert c.get("/admin/fragen").json() == {"rap": []}   # Kategorie bleibt, ist aber nicht spielbar
