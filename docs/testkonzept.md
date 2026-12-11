# BrainBusters: Testkonzept

## 1. Ziel
Jede Änderung am Spiel soll automatisch geprüft werden, bevor sie ausgeliefert wird. Dadurch fallen Fehler sofort auf, und die Software bleibt in jeder Iteration lauffähig. Die Tests laufen lokal mit einem Befehl und bei jedem Hochladen automatisch in der Pipeline.

## 2. Teststrategie (Testpyramide)
Viele schnelle Tests unten, wenige langsame Tests oben.

| Ebene | Was wird geprüft | Dateien | Anzahl | Dauer |
|---|---|---|---|---|
| **Komponententests** | Einzelne Regeln ohne Server: Antwort prüfen, Punkte, Sieger, Duell-Ablauf, Fragenbank, Rangliste | `test_quiz.py`, `test_spiel.py`, `test_duell.py`, `test_fragenbank.py`, `test_rangliste.py` | 70 | unter 1 s |
| **Schnittstellentests (API)** | Server und Admin-Bereich über HTTP, inklusive Passwort und Fehlercodes (400, 401, 404) | `test_server.py`, `test_admin.py` | 19 | unter 1 s |
| **Browser-Tests (Ende zu Ende)** | Echter Server, echte Browserfenster, zwei Spieler spielen wie Menschen | `tests/e2e/test_browser.py` | 11 | ca. 30 s |
| **Gesamt** | | | **100** | |

Zusätzlich prüft die Pipeline die Syntax aller Programmdateien und baut das Docker-Paket, startet es und ruft die Startseite ab.

## 3. Testarten
- **Funktionstests:** Tut das Spiel, was die Anforderung sagt? (z. B. Sieger nach 3 Runden, Kategorie nur für den, der dran ist)
- **Negativtests:** Werden falsche Eingaben abgewiesen? (leerer Name, doppelte Frage, falsches Passwort, ungültige Lösung)
- **Grenzwerttests:** 20 Zeichen Name, 5000 Duelle im Verlauf, 30 Kategorien, Kategorie mit genau 1 oder 2 Fragen
- **Zeitabhängige Tests:** Die Uhr wird im Test vorgestellt (40 Tage alte Duelle, 20-Sekunden-Limit), niemand muss warten
- **Sicherheitstests:** Admin-Zugriff nur mit Passwort, Lösungen und fremde Antworten bleiben verborgen, eingetippter Text wird nie als HTML ausgeführt, Kategorienamen können keinen Dateipfad enthalten
- **Robustheitstests:** Kaputte oder alte Rangliste-Datei, Kategorie wird mitten im Duell gelöscht, doppelte Auswertung eines Duells

## 4. Rückverfolgbarkeit: Anforderung, Test
| Nr. | Anforderung | Automatisierte Tests |
|---|---|---|
| A1 | Fragen in verschiedenen Kategorien, Antworten werden geprüft | `test_quiz.py` (Antworten, Kategorien laden, fehlerhafte Fragen, Mischen), `test_spiel.py` (Runden, Sieger, ganze Partie in der Konsole) |
| A2 | Duell gegen Freund (Code) oder Zufallsgegner | `test_duell.py`, `test_server.py`, Browser: `test_komplettes_duell_mit_freund_code_und_rangliste`, `test_zufallsgegner_werden_zusammengebracht`, `test_zeitlimit_20_sekunden` |
| A3 | Fragendatenbank einfach aufbau- und erweiterbar | `test_quiz.py` (neue Datei wird zur Kategorie), `test_fragenbank.py` |
| A4 | Fragen und Kategorien über ein Backend anlegen | `test_admin.py`, `test_fragenbank.py`, Browser: `test_admin_kategorien_und_fragen_verwalten`, `test_admin_falsches_passwort` |
| A5 | Globale Rangliste | `test_rangliste.py` (Punkte, Reihenfolge, Zeiträume, eigener Platz, Speichern), `test_server.py`, Browser: `test_rangliste_reiter_filtern_nach_zeitraum` |
| A6 | Automatisierte Tests, Pipeline | `.github/workflows/pipeline.yml`, dieses Konzept |

Die einzelnen Szenarien T1 bis T61 stehen in der `README.md`. Alle Szenarien, die früher von Hand im Browser geprüft wurden (T20, T21, T30, T40, T49, T57), sind jetzt automatisiert.

## 5. Testabdeckung
Gemessen wird, welche Programmzeilen die Tests ausführen (Werkzeug `pytest-cov`).
- Aktueller Stand: **97,7 Prozent** der Anweisungen in `quiz.py`, `spiel.py`, `duell.py`, `fragenbank.py`, `rangliste.py` und `server.py`
- **Schwelle:** Fällt die Abdeckung unter **90 Prozent**, wird die Pipeline rot. Eingestellt in `.coveragerc`.
- Den Bericht mit den nicht getesteten Zeilen gibt es bei jedem Pipeline-Lauf als Download (Artefakt `testabdeckung`).
- Nicht abgedeckt sind vor allem Fehlerzweige der Konsolenbedienung in `quiz.py`.
- Hohe Abdeckung beweist nicht, dass die Tests gut sind. Deshalb gibt es Punkt 6.

## 6. Haben die Tests Aussagekraft? (Fehler-Einbau-Prüfung)
Ich habe drei Fehler absichtlich eingebaut und geprüft, ob die Tests sie finden:

| Eingebauter Fehler | Ergebnis |
|---|---|
| Zeitlimit 60 statt 20 Sekunden | Browser-Test `test_zeitlimit_20_sekunden` schlägt fehl |
| Sieg gibt 2 statt 3 Punkte | zwei Komponententests und der Browser-Test des kompletten Duells schlagen fehl |
| Die Lösung wird dem Spieler mitgeschickt | `test_ansicht_verraet_keine_loesung` schlägt fehl |

Danach wurden die Fehler entfernt, alle Tests waren wieder grün.

## 7. Ausführen
| Zweck | Befehl |
|---|---|
| Alle schnellen Tests | `py -m pytest -v` |
| Mit Testabdeckung | `py -m pytest --cov` (braucht `pip install pytest-cov`) |
| Browser-Tests | `py -m pytest -m e2e -v` (einmalig `pip install -r requirements-dev.txt` und `py -m playwright install chromium`) |
| Ein einzelner Test | `py -m pytest -k zeitlimit -v` |

Die Browser-Tests starten für jeden Test einen eigenen Server mit eigenen Ordnern. Deine echten Fragen und die echte Rangliste werden nie verändert. Ohne Playwright werden sie einfach übersprungen.

## 8. Pipeline
| Stufe | Inhalt | Bei Fehler |
|---|---|---|
| 1. Testen | Syntax prüfen, 89 Tests, Testabdeckung mindestens 90 Prozent | Pipeline stoppt, roter Haken |
| 2. Browser-Tests | 8 Tests mit Chromium gegen einen echten Server | Pipeline stoppt |
| 3. Paket bauen und prüfen | Docker-Image bauen, Container starten, Startseite abrufen | roter Haken, nichts wird ausgeliefert |

Das Ergebnis jedes Laufs steht auf GitHub unter **Actions**. Dort lässt sich jeder Schritt aufklappen und das Protokoll lesen.

## 9. Was bewusst nicht getestet wird (Grenzen)
- **Last:** Wie viele Spieler gleichzeitig? Der Prototyp läuft mit einem Prozess und speichert im Arbeitsspeicher.
- **Sicherheit im Netz:** keine Sperre bei vielen Passwort-Versuchen, keine Spieler-Konten, kein HTTPS-Test
- **Browser-Vielfalt:** Die Browser-Tests laufen nur mit Chromium, nicht mit Firefox oder Safari, und nur in einer Fenstergröße (Handy-Format).
- **Zeitlimit:** Wird nur im Browser durchgesetzt, der Server prüft es nicht. Der Test prüft das Verhalten im Browser.
- **Docker-Paket:** Wird nur in der Pipeline gebaut und gestartet, nicht in den lokalen Tests.

## 10. Nächste Schritte
Lasttest mit mehreren hundert gleichzeitigen Duellen, Prüfung des Zeitlimits auf dem Server, weitere Browser, Spieler-Konten mit Tests für Anmeldung und Rechte.
