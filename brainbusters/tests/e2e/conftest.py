"""Hilfsmittel für die Browser-Tests: startet einen echten Server und echte Browserfenster."""
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # ohne Playwright werden die Browser-Tests einfach übersprungen
    sync_playwright = None

from quiz import lade_kategorien

WURZEL = Path(__file__).resolve().parents[2]
ADMIN_PASSWORT = "testpasswort"


def pytest_collection_modifyitems(items):
    """Alle Tests in diesem Ordner bekommen automatisch die Markierung 'e2e'."""
    for test in items:
        if "e2e" in Path(str(test.fspath)).parts:
            test.add_marker(pytest.mark.e2e)


@pytest.fixture(scope="session")
def browser():
    if sync_playwright is None:
        pytest.skip("Playwright ist nicht installiert (pip install -r requirements-dev.txt)")
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except Exception as fehler:  # Chromium fehlt
            pytest.skip(f"Chromium ist nicht installiert (py -m playwright install chromium): {fehler}")
        yield browser
        browser.close()


class Server:
    def __init__(self, url, fragen, daten, prozess):
        self.url, self.fragen, self.daten, self.prozess = url, fragen, daten, prozess


@pytest.fixture
def starte_server(tmp_path):
    """Gibt eine Funktion zurück, die einen frischen Server mit eigenen Ordnern startet.

    Jeder Test bekommt so einen leeren Zustand und kann deine echten Fragen und die Rangliste nicht verändern.
    """
    prozesse = []

    def starten(vorher=None):
        fragen, daten = tmp_path / "fragen", tmp_path / "daten"
        shutil.copytree(WURZEL / "fragen", fragen)
        if vorher:
            vorher(daten)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        umgebung = {**os.environ, "FRAGEN_ORDNER": str(fragen), "DATEN_ORDNER": str(daten),
                    "ADMIN_PASSWORT": ADMIN_PASSWORT}
        protokoll = open(tmp_path / "server.log", "w")
        prozess = subprocess.Popen([sys.executable, "-B", "-m", "uvicorn", "server:app", "--port", str(port)],
                                   cwd=WURZEL, env=umgebung, stdout=protokoll, stderr=subprocess.STDOUT)
        prozesse.append(prozess)
        url = f"http://127.0.0.1:{port}"
        for _ in range(100):
            try:
                urllib.request.urlopen(url, timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        else:
            raise RuntimeError("Der Server ist nicht gestartet:\n" + (tmp_path / "server.log").read_text())
        return Server(url, fragen, daten, prozess)

    yield starten
    for prozess in prozesse:
        prozess.terminate()
        prozess.wait(timeout=10)


@pytest.fixture
def neue_seite(browser):
    """Öffnet ein eigenes Browserfenster (eigener Speicher, wie ein zweiter Spieler)."""
    kontexte = []

    def oeffnen(url=None):
        kontext = browser.new_context(viewport={"width": 430, "height": 900})
        kontexte.append(kontext)
        seite = kontext.new_page()
        seite.set_default_timeout(10_000)
        if url:
            seite.goto(url)
        return seite

    yield oeffnen
    for kontext in kontexte:
        kontext.close()


@pytest.fixture
def loesungen():
    """Frage -> richtige Antwort, damit der Test gezielt richtig oder falsch antworten kann."""
    return {f["frage"]: f["antworten"][f["richtig"]]
            for fragen in lade_kategorien(WURZEL / "fragen").values() for f in fragen}


def beantworte_runde(seite, loesungen, richtig):
    """Beantwortet alle Fragen einer Runde im Browser, richtig oder bewusst falsch."""
    from spiel import FRAGEN_PRO_RUNDE
    for _ in range(FRAGEN_PRO_RUNDE):
        seite.wait_for_selector(".antwort")
        frage = seite.locator(".frage").inner_text()
        texte = seite.locator(".antwort").all_inner_texts()
        if richtig:
            ziel = texte.index(loesungen[frage])
        else:
            ziel = next(i for i, text in enumerate(texte) if text != loesungen[frage])
        seite.locator(".antwort").nth(ziel).click()
        # warten, bis die nächste Frage (oder das Ende der Runde) angezeigt wird
        seite.wait_for_function("t => { const f = document.querySelector('.frage'); return !f || f.textContent !== t; }",
                                arg=frage)


def wer_waehlt(seite_a, seite_b, timeout_s=10):
    """Findet heraus, welches Fenster gerade die Kategorie wählen darf (dort stehen Kategorie-Knöpfe)."""
    ende = time.time() + timeout_s
    while time.time() < ende:
        for seite in (seite_a, seite_b):
            if seite.locator("#inhalt button").count():
                return seite
        time.sleep(0.2)
    raise AssertionError("Niemand durfte eine Kategorie wählen.")


def starte_freundesduell(url, neue_seite, name1, name2):
    """Spieler 1 lädt ein, Spieler 2 tritt per Code bei. Gibt beide Seiten zurück."""
    s1, s2 = neue_seite(url), neue_seite(url)
    s1.fill("#name", name1)
    s1.click("#btn-freund")
    code = s1.locator(".code").inner_text()
    s2.fill("#name", name2)
    s2.fill("#code", code)
    s2.click("#btn-beitreten")
    return s1, s2
