# BrainBusters (Prototyp)

## Starten
    python quiz.py

## Testen
    pip install -r requirements.txt
    pytest -v

## Anforderungen
1. Fragen aus verschiedenen Kategorien
2. Duell gegen Freunde oder zufällige Gegner
3. Fragendatenbank einfach erweiterbar (JSON-Dateien)

## Testszenarien (Iteration 0)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T1 | Richtige Antwort gewählt | wird als richtig erkannt |
| T2 | Falsche Antwort gewählt | wird als falsch erkannt |
| T3 | Fragendatei prüfen | Fragetext, 4 Antworten, gültige Lösung |

## Testszenarien (Iteration 1)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T4 | Neue JSON-Datei im Ordner `fragen` | erscheint als Kategorie |
| T5 | Frage ohne Text, mit 2 Antworten oder ungültiger Lösung | wird abgelehnt |
| T6 | Antworten werden gemischt | Lösung bleibt korrekt |

## Testszenarien (Iteration 2)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T7 | Ein Spieler hat mehr Punkte | er ist Sieger |
| T8 | Gleiche Punktzahl | Unentschieden |
| T9 | Mehrere Runden | Kategorienwahl wechselt ab |
| T10 | Fragen für eine Runde ziehen | keine doppelt |
| T11 | Komplettes Spiel durchspielen | Sieger wird angezeigt |

## Testszenarien (Iteration 3)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T12 | Freund tritt per Code bei | beide sind im Duell |
| T13 | Zwei Fremde wählen "Zufallsgegner" | werden zusammengebracht, nie mit sich selbst |
| T14 | Falscher Spieler wählt Kategorie, antwortet doppelt, ungültige Antworten | wird abgelehnt |
| T15 | Spieler fragt den Spielstand ab | Lösungen und fremde Antworten bleiben verborgen |
| T16 | Komplettes Duell über die Web-API | Punkte und Sieger stimmen |
| T17 | Unbekannter Code / Regelverstoß | Fehler 404 bzw. 400 |

## Testszenarien (Iteration 4)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T18 | Startseite aufrufen | wird ausgeliefert |
| T19 | Zeit abgelaufen (-1) | zählt als falsche Antwort |
| T20 | Manuell/Browser: zwei Spieler spielen ein Duell über die Webseite | Duell läuft bis zum Ergebnis |
| T21 | Manuell/Browser: Frage 20 s unbeantwortet | springt zur nächsten Frage |

## Spielen
    python -m uvicorn server:app
Dann im Browser `http://127.0.0.1:8000` öffnen (für zwei Spieler zwei Browserfenster nutzen, z. B. ein privates Fenster).

## Pipeline (Continuous Delivery)
Bei jedem Hochladen auf `main` läuft automatisch:
1. **Testen**: Syntax prüfen, alle automatischen Tests
2. **Paket bauen und prüfen**: Docker-Image bauen, Container starten, Startseite abrufen

Schlägt ein Schritt fehl, stoppt die Pipeline (roter Haken). Nur geprüfter Code ist auslieferbar.

| Phase des SDLC | Umsetzung |
|---|---|
| Anforderungen | Abschnitt "Anforderungen" |
| Entwurf | Trennung in Spielregeln (`spiel.py`, `duell.py`), Oberfläche (`static`) und Schnittstelle (`server.py`) |
| Umsetzung | Iterationen 0 bis 5 |
| Test | Szenarien T1 bis T21, automatisiert in `tests/`, Browser-Test manuell |
| Auslieferung | Docker-Paket, optional Hosting auf Render |
| Wartung | Neue Fragen als JSON-Datei, jede Änderung läuft durch die Pipeline |

## Testszenarien (Iteration 6: Fragen über die Webseite)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T22 | Admin-Zugriff ohne oder mit falschem Passwort | 401, nichts wird gespeichert |
| T23 | Frage mit fehlenden/doppelten Antworten, ohne Lösung, zu lang | wird abgelehnt |
| T24 | Gültige Frage speichern | in Datei und sofort im Spiel |
| T25 | Dieselbe Frage nochmals | wird abgelehnt |
| T26 | Löschen unter 2 Fragen pro Kategorie | wird abgelehnt |
| T27 | Kategorie mit nur 1 Frage | wird im Spiel nicht angeboten |
| T28 | Neue Kategorie | erscheint im Duell |
| T29 | Leerer Fragenordner | wird mit Startfragen gefüllt |
| T30 | Manuell/Browser: Frage eintippen, Liste, Löschen, HTML im Text | funktioniert, HTML wird nur als Text angezeigt |

## Rangliste (Iteration 7)
Nach jedem beendeten Duell werden Sieg, Unentschieden oder Niederlage und die richtigen Antworten beider Spieler eingetragen. Die Rangliste steht auf der Startseite und nach jedem Spiel unter dem Ergebnis, dazu die letzten 10 Duelle.
- **Punkte:** 3 pro Sieg, 1 pro Unentschieden, 0 pro Niederlage
- **Reihenfolge:** erst nach Punkten, bei Gleichstand nach richtigen Antworten, dann nach Name
- **Speicherort:** Datei `daten/rangliste.json`. Mit der Umgebungsvariable `DATEN_ORDNER` änderbar, z. B. auf eine dauerhafte Festplatte. Ohne dauerhaften Speicher geht die Rangliste auf Render (Free) bei einem Neustart verloren.
- **Namen:** 1 bis 20 Zeichen. Es gibt keine Anmeldung, wer denselben Namen eingibt, spielt auf demselben Ranglisteneintrag.

### Testszenarien (Iteration 7)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T31 | Duell mit Sieger | Sieg, Niederlage, richtige Antworten und Punkte stimmen |
| T32 | Unentschieden | beide bekommen 1 Punkt |
| T33 | Mehrere Spieler | Reihenfolge nach Punkten, dann richtigen Antworten |
| T34 | Duell läuft noch | wird nicht gezählt |
| T35 | Jedes Duell wird nur einmal gezählt | Spiele = 1 |
| T36 | Mehr als 10 Duelle | nur die letzten 10 werden gezeigt |
| T37 | Server wird neu gestartet | Rangliste bleibt erhalten |
| T38 | Defekte Rangliste-Datei | wird beiseitegelegt, Server startet |
| T39 | Leerer oder zu langer Name | wird abgelehnt (Fehler 400) |
| T40 | Manuell/Browser: Duell mit Sieger spielen | Rangliste und letzte Duelle erscheinen |

## Veröffentlichen mit Render (optional)
1. Konto auf render.com, **New** → **Web Service**, GitHub-Repository `brainbusters` wählen.
2. Language: **Docker**, Instance Type: **Free**.
3. Unter **Auto-Deploy** die Option **After CI Checks Pass** wählen. Dann wird nur veröffentlicht, wenn die Pipeline grün ist.
4. Nach dem ersten Start gibt es einen Link der Form `https://brainbusters-xxxx.onrender.com`.
Hinweis: Der kostenlose Dienst schläft nach Inaktivität ein, der erste Aufruf dauert dann etwa eine Minute.

## Server starten
    pip install -r requirements.txt
    python -m uvicorn server:app
Dann im Browser `http://127.0.0.1:8000/docs` öffnen: Dort kann man die Schnittstelle ausprobieren.

## Neue Fragen hinzufügen
**Über die Webseite (empfohlen):** `/admin` öffnen, mit dem Admin-Passwort anmelden, Kategorie, Frage und vier Antworten eintragen, richtige Antwort markieren, speichern. Die Frage ist sofort im Spiel. Eine neue Kategorie wird angeboten, sobald sie 2 Fragen hat. Gelöscht werden kann, solange mindestens 2 Fragen pro Kategorie bleiben.

**Passwort:** Zum Ausprobieren gilt `admin`. Im Internet unbedingt die Umgebungsvariable `ADMIN_PASSWORT` setzen (auf Render unter *Environment*).

**Speicherort:** Die Fragen liegen als `.json`-Dateien im Ordner `fragen`. Mit der Umgebungsvariable `FRAGEN_ORDNER` kann ein anderer Ordner (z. B. eine dauerhafte Festplatte) genutzt werden. Ohne dauerhaften Speicher gehen auf Render (Free) neu eingegebene Fragen bei einem Neustart verloren. Für den Dauerbetrieb wäre eine Datenbank der nächste Schritt.

**Per Datei:** Eine `.json`-Datei im Ordner `fragen` ergänzen. `richtig` zählt ab 0.

## Bekannte Grenzen des Prototyps
- Zeitlimit wird nur im Browser geprüft
- Duelle liegen im Arbeitsspeicher (nach Neustart weg)
- Keine Anmeldung für Spieler, nur Namen. Daher kann jeder in der Rangliste unter einem fremden Namen spielen. Der Admin-Bereich hat ein einfaches gemeinsames Passwort ohne Sperre bei Fehlversuchen
- Nur wenige Beispielfragen
- Webseiten-Eingaben auf Render (Free) sind ohne dauerhaften Speicher nicht dauerhaft

## Iterationen
- [x] 0: Eine Frage, erste Tests, Pipeline (nur Testen)
- [x] 1: Kategorien und Prüfung der Fragen
- [x] 2: Runden, Punkte, Sieger
- [x] 3: Duell gegen Freund oder Zufallsgegner
- [x] 4: Weboberfläche und Zeitlimit
- [x] 5: Auslieferung über die Pipeline
- [x] 6: Fragen über die Webseite verwalten
- [x] 7: Rangliste
