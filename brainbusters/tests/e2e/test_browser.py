"""Browser-Tests (Ende-zu-Ende): Ein echter Server und echte Browserfenster spielen wie Menschen.

Sie automatisieren die Szenarien, die früher von Hand geprüft wurden (T20, T21, T30, T40, T49, T57).
Start:  py -m pytest -m e2e -v
"""
import json
import re

import pytest

import demo_daten
from tests.e2e.conftest import ADMIN_PASSWORT, beantworte_runde, starte_freundesduell, wer_waehlt

playwright_api = pytest.importorskip("playwright.sync_api", reason="Playwright ist nicht installiert")
expect = playwright_api.expect


# --- Spielen -------------------------------------------------------------------------------

def test_komplettes_duell_mit_freund_code_und_rangliste(starte_server, neue_seite, loesungen):
    """T20/T40: Anna lädt Ben per Code ein, Anna antwortet immer richtig, Ben immer falsch."""
    server = starte_server()
    anna, ben = starte_freundesduell(server.url, neue_seite, "Anna", "Ben")

    for _ in range(3):
        wer_waehlt(anna, ben).locator("#inhalt button").first.click()
        beantworte_runde(anna, loesungen, richtig=True)
        beantworte_runde(ben, loesungen, richtig=False)

    expect(anna.locator(".ergebnis")).to_have_text("Du hast gewonnen! 🎉", timeout=15_000)
    expect(ben.locator(".ergebnis")).to_have_text("Anna gewinnt.", timeout=15_000)
    expect(anna.locator("#inhalt")).to_contain_text("Endstand: Anna 6 : 0 Ben")
    # Globale Rangliste unter dem Ergebnis: Anna auf Platz 1 mit 3 Punkten, eigene Zeile hervorgehoben
    zeilen = anna.locator("#inhalt table tr")
    expect(zeilen).to_have_count(3)                                  # Kopfzeile, Anna, Ben
    expect(zeilen.nth(1)).to_contain_text("Anna")
    expect(zeilen.nth(1)).to_have_class(re.compile(r"\bich\b"))
    expect(anna.locator("#inhalt tr.ich td").last).to_have_text("3")
    expect(anna.locator("#inhalt .letzte li").first).to_contain_text("Anna 6 : 0 Ben, Anna gewinnt")


def test_zufallsgegner_werden_zusammengebracht(starte_server, neue_seite):
    """Zwei Fremde ohne Code landen im selben Duell, einer darf eine von 3 Kategorien wählen."""
    server = starte_server()
    s1, s2 = neue_seite(server.url), neue_seite(server.url)
    s1.fill("#name", "Cleo")
    s1.click("#btn-zufall")
    expect(s1.locator("#inhalt")).to_contain_text("Warte auf Gegner")
    s2.fill("#name", "Dan")
    s2.click("#btn-zufall")

    waehler = wer_waehlt(s1, s2)
    andere = s2 if waehler is s1 else s1
    expect(waehler.locator("#inhalt button")).to_have_count(3)
    expect(andere.locator("#inhalt")).to_contain_text("wählt eine Kategorie")


def test_leerer_name_wird_abgewiesen(starte_server, neue_seite):
    server = starte_server()
    seite = neue_seite(server.url)
    seite.click("#btn-zufall")
    expect(seite.locator("#fehler")).to_contain_text("Namen")
    expect(seite.locator("#spiel")).to_be_hidden()


def test_zeitlimit_20_sekunden(starte_server, neue_seite, loesungen):
    """T21: Anna lässt beide Fragen ablaufen (die Uhr wird vorgestellt), Ben antwortet richtig."""
    server = starte_server()
    anna = neue_seite()
    anna.clock.install()                      # steuerbare Uhr, damit der Test nicht 40 Sekunden wartet
    anna.goto(server.url)
    anna.fill("#name", "Anna")
    anna.click("#btn-freund")
    ben = neue_seite(server.url)
    ben.fill("#name", "Ben")
    ben.fill("#code", anna.locator(".code").inner_text())
    ben.click("#btn-beitreten")

    wer_waehlt(anna, ben).locator("#inhalt button").first.click()
    anna.wait_for_selector(".antwort")
    expect(anna.locator("#inhalt")).to_contain_text("Frage 1/2")
    anna.clock.fast_forward(21_000)           # 21 Sekunden vergehen, Frage 1 läuft ab
    expect(anna.locator("#inhalt")).to_contain_text("Frage 2/2")
    anna.clock.fast_forward(21_000)           # auch Frage 2 läuft ab, die Antworten (leer) werden gesendet
    expect(anna.locator("#inhalt")).to_contain_text("Warte auf Ben")

    beantworte_runde(ben, loesungen, richtig=True)
    expect(ben.locator("#p1")).to_have_text("2", timeout=15_000)    # Ben hat 2 Punkte
    expect(ben.locator("#p2")).to_have_text("0")                    # Anna 0, Zeit abgelaufen zählt als falsch


# --- Rangliste -----------------------------------------------------------------------------

def test_rangliste_reiter_filtern_nach_zeitraum(starte_server, neue_seite):
    """T57: Mit Beispieldaten ändern sich Reihenfolge und Anzahl, wenn man den Zeitraum wechselt."""
    server = starte_server(vorher=lambda daten: demo_daten.fuelle(daten / "rangliste.json"))
    seite = neue_seite(server.url)
    zeilen = seite.locator("#rang table tr")

    erwartet = [("Gesamt", "Mia", 5), ("30 Tage", "Jonas", 5), ("7 Tage", "Jonas", 5), ("24 Std", "Sara", 4)]
    for reiter, erster, spieler in erwartet:
        seite.locator("#rang .tab", has_text=reiter).click()
        expect(seite.locator("#rang .tab.aktiv")).to_have_text(reiter)
        expect(zeilen.nth(1)).to_contain_text(erster)
        expect(zeilen).to_have_count(spieler + 1)                    # plus Kopfzeile
    expect(seite.locator("#rang")).to_contain_text("4 Spieler in dieser Wertung")


def test_rangliste_ist_am_anfang_leer(starte_server, neue_seite):
    seite = neue_seite(starte_server().url)
    expect(seite.locator("#rang")).to_contain_text("Noch keine Spiele")


# --- Backend (Admin-Seite) -----------------------------------------------------------------

def test_admin_falsches_passwort(starte_server, neue_seite):
    seite = neue_seite(starte_server().url + "/admin")
    seite.fill("#pw", "falsch")
    seite.click("#login")
    expect(seite.locator("#meldung")).to_have_text("Falsches Passwort.")
    expect(seite.locator("#bereich")).to_be_hidden()


def test_admin_kategorien_und_fragen_verwalten(starte_server, neue_seite):
    """T30/T49: Kategorie anlegen, Fragen eintragen, bearbeiten, umbenennen, löschen. Die Dateien werden mitgeprüft."""
    server = starte_server()
    seite = neue_seite(server.url + "/admin")
    eingabe = {"text": ""}
    seite.on("dialog", lambda d: d.accept(eingabe["text"]) if d.type == "prompt" else d.accept())
    meldung = seite.locator("#meldung")

    def datei(name):
        return server.fragen / f"{name}.json"

    def frage_eintragen(text, antworten, richtig):
        seite.fill("#frage", text)
        for i, antwort in enumerate(antworten):
            seite.locator("#antworten input[type=text]").nth(i).fill(antwort)
        seite.locator("#antworten input[type=radio]").nth(richtig).check()
        seite.click("#speichern")

    seite.fill("#pw", ADMIN_PASSWORT)
    seite.click("#login")
    expect(seite.locator("#bereich")).to_be_visible()

    # Kategorie anlegen (Doppelte wird abgelehnt)
    seite.fill("#neuekat", "Film & TV")
    seite.click("#katanlegen")
    expect(meldung).to_have_text("Kategorie angelegt.")
    assert json.loads(datei("film-tv").read_text(encoding="utf-8")) == []
    seite.fill("#neuekat", "film-tv")
    seite.click("#katanlegen")
    expect(meldung).to_have_text("Diese Kategorie gibt es schon.")
    expect(seite.locator("summary", has_text="film-tv")).to_contain_text("nicht spielbar")

    # Zwei Fragen eintragen: danach ist die Kategorie spielbar
    frage_eintragen("Wer spielt Iron Man?", ["Robert Downey Jr.", "Chris Evans", "Tom Holland", "Matt Damon"], 0)
    expect(meldung).to_contain_text("jetzt 1 Frage")
    frage_eintragen("Welcher Film gewann 1998 elf Oscars?", ["Titanic", "Gladiator", "Matrix", "Avatar"], 0)
    expect(meldung).to_contain_text("jetzt 2 Fragen")
    expect(seite.locator("summary", has_text="film-tv")).not_to_contain_text("nicht spielbar")
    assert len(json.loads(datei("film-tv").read_text(encoding="utf-8"))) == 2

    # Fehlerhafte Eingabe: keine richtige Antwort markiert
    seite.fill("#frage", "Ohne Lösung?")
    for i, antwort in enumerate("abcd"):
        seite.locator("#antworten input[type=text]").nth(i).fill(antwort)
    seite.click("#speichern")
    expect(meldung).to_have_text("Bitte markiere die richtige Antwort.")

    # Frage bearbeiten (HTML im Text wird nur als Text angezeigt)
    seite.locator("details[open] li", has_text="Iron Man").get_by_role("button", name="Bearbeiten").click()
    expect(seite.locator("#formtitel")).to_have_text("Frage bearbeiten")
    seite.fill("#frage", "Wer spielte <b>Iron Man</b> im MCU?")
    seite.locator("#antworten input[type=radio]").nth(1).check()
    seite.click("#speichern")
    expect(meldung).to_have_text("Änderung gespeichert.")
    gespeichert = json.loads(datei("film-tv").read_text(encoding="utf-8"))[0]
    assert gespeichert["frage"] == "Wer spielte <b>Iron Man</b> im MCU?" and gespeichert["richtig"] == 1
    expect(seite.locator("details[open] li").first).to_contain_text("<b>Iron Man</b>")
    assert seite.locator("details[open] li b").count() == 0           # kein echtes HTML-Element entstanden

    # Kategorie umbenennen: Datei wird umbenannt
    eingabe["text"] = "Kino & Serien"
    seite.locator("summary", has_text="film-tv").get_by_role("button", name="Umbenennen").click()
    expect(meldung).to_have_text("Kategorie umbenannt.")
    assert datei("kino-serien").exists() and not datei("film-tv").exists()

    # Eine Frage löschen, dann die ganze Kategorie
    seite.locator("details[open] li", has_text="Oscars").get_by_role("button", name="Löschen").click()
    expect(meldung).to_have_text("Frage gelöscht.")
    assert len(json.loads(datei("kino-serien").read_text(encoding="utf-8"))) == 1
    seite.locator("summary", has_text="kino-serien").get_by_role("button", name="Löschen").click()
    expect(meldung).to_have_text("Kategorie gelöscht.")
    assert not datei("kino-serien").exists()
    assert datei("allgemein").exists()                                 # die anderen Kategorien sind unberührt


def test_hilfe_mit_taste_h(starte_server, neue_seite):
    """T59: H öffnet und schließt die Hilfe, Esc schließt, in Eingabefeldern passiert nichts."""
    seite = neue_seite(starte_server().url)
    assert seite.locator("#hilfe").is_hidden()
    seite.keyboard.press("h")
    assert seite.locator("#hilfe").is_visible()
    assert "Steuerung" in seite.locator("#hilfe-titel").inner_text()
    seite.keyboard.press("H")
    assert seite.locator("#hilfe").is_hidden()
    seite.keyboard.press("h")
    seite.keyboard.press("Escape")
    assert seite.locator("#hilfe").is_hidden()
    seite.click("#name")
    seite.keyboard.type("Hanna")                       # enthält h, darf nichts öffnen
    assert seite.locator("#hilfe").is_hidden()
    assert seite.input_value("#name") == "Hanna"
    seite.click("#hilfe-knopf")
    assert seite.locator("#hilfe").is_visible()
    seite.click("#hilfe-zu")
    assert seite.locator("#hilfe").is_hidden()


def test_tastatursteuerung_im_spiel(starte_server, neue_seite):
    """T60: Zifferntasten wählen Kategorie und Antwort; bei offener Hilfe wird nichts ausgelöst."""
    s1, s2 = starte_freundesduell(starte_server().url, neue_seite, "Tina", "Tom")
    waehler = wer_waehlt(s1, s2)
    assert waehler.evaluate("() => getComputedStyle(document.querySelector('#inhalt .kategorie'), '::before').content") == "counter(nr)"   # Nummern-Marke am Knopf
    waehler.keyboard.press("h")
    waehler.keyboard.press("1")
    assert waehler.locator("#inhalt .kategorie").count() > 0     # Hilfe offen: Ziffer ignoriert
    waehler.keyboard.press("Escape")
    waehler.keyboard.press("1")
    waehler.wait_for_selector(".antwort")
    assert waehler.locator("#inhalt .kategorie").count() == 0
    assert waehler.locator(".antwort").count() == 4
    frage1 = waehler.locator(".frage").inner_text()
    waehler.keyboard.press("2")                                  # zweite Antwort per Taste
    waehler.wait_for_function("t => document.querySelector('.frage')?.innerText !== t", arg=frage1)   # nächste Frage erscheint


def test_design_wechseln_und_merken(starte_server, neue_seite):
    """T61: Der Design-Knopf wechselt Studio, Pop, Bühne; die Wahl bleibt nach dem Neuladen erhalten."""
    seite = neue_seite(starte_server().url)
    wurzel = seite.locator("html")
    expect(wurzel).to_have_attribute("data-theme", "studio")
    seite.click("#design-knopf")
    expect(wurzel).to_have_attribute("data-theme", "pop")
    expect(seite.locator("#design-knopf")).to_have_text("Design: Pop")
    seite.reload()
    expect(wurzel).to_have_attribute("data-theme", "pop")
    seite.click("#design-knopf")
    seite.click("#design-knopf")
    expect(wurzel).to_have_attribute("data-theme", "studio")
