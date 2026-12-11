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
| T20 | Browser-Test (automatisiert): zwei Spieler spielen ein Duell über die Webseite | Duell läuft bis zum Ergebnis |
| T21 | Browser-Test (automatisiert): Frage 20 s unbeantwortet | springt zur nächsten Frage |

## Spielen
    python -m uvicorn server:app
Dann im Browser `http://127.0.0.1:8000` öffnen (für zwei Spieler zwei Browserfenster nutzen, z. B. ein privates Fenster).

## Pipeline (Continuous Delivery)
Bei jedem Hochladen auf `main` läuft automatisch:
1. **Testen**: Syntax prüfen, alle Tests (89), Testabdeckung mindestens 90 Prozent
2. **Browser-Tests**: 8 Tests mit echtem Server und echtem Browser (Chromium)
3. **Paket bauen und prüfen**: Docker-Image bauen, Container starten, Startseite abrufen

Schlägt ein Schritt fehl, stoppt die Pipeline (roter Haken). Nur geprüfter Code ist auslieferbar. Das Testkonzept steht in `docs/testkonzept.md`.

## Tests ausführen
| Zweck | Befehl |
|---|---|
| Alle schnellen Tests | `py -m pytest -v` |
| Mit Testabdeckung | `py -m pytest --cov` (vorher `pip install pytest-cov`) |
| Browser-Tests | `py -m pytest -m e2e -v` (vorher `pip install -r requirements-dev.txt` und `py -m playwright install chromium`) |

| Phase des SDLC | Umsetzung |
|---|---|
| Anforderungen | Abschnitt "Anforderungen" |
| Entwurf | Trennung in Spielregeln (`spiel.py`, `duell.py`), Oberfläche (`static`) und Schnittstelle (`server.py`) |
| Umsetzung | Iterationen 0 bis 5 |
| Test | Szenarien T1 bis T61, vollständig automatisiert: Komponenten-, Schnittstellen- und Browser-Tests (100 Tests), siehe `docs/testkonzept.md` |
| Auslieferung | Docker-Paket, optional Hosting auf Render |
| Wartung | Neue Fragen als JSON-Datei, jede Änderung läuft durch die Pipeline |

## Testszenarien (Iteration 6: Fragen über die Webseite)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T22 | Admin-Zugriff ohne oder mit falschem Passwort | 401, nichts wird gespeichert |
| T23 | Frage mit fehlenden/doppelten Antworten, ohne Lösung, zu lang | wird abgelehnt |
| T24 | Gültige Frage speichern | in Datei und sofort im Spiel |
| T25 | Dieselbe Frage nochmals | wird abgelehnt |
| T26 | Alle Fragen einer Kategorie löschen | erlaubt, die Kategorie bleibt, wird aber nicht angeboten (T27) |
| T27 | Kategorie mit nur 1 Frage | wird im Spiel nicht angeboten |
| T28 | Neue Kategorie | erscheint im Duell |
| T29 | Leerer Fragenordner | wird mit Startfragen gefüllt |
| T30 | Browser-Test (automatisiert): Frage eintippen, Liste, Löschen, HTML im Text | funktioniert, HTML wird nur als Text angezeigt |

## Backend: Fragen und Kategorien verwalten (Iteration 8)
Das Backend besteht aus der Admin-Seite `/admin` (für Menschen) und einer Schnittstelle (für Programme). Alle Aufrufe brauchen den Header `X-Admin-Passwort`. Die Schnittstelle ist unter `/docs` dokumentiert.

| Aktion | Aufruf |
|---|---|
| Alle Kategorien mit Fragen lesen | `GET /admin/fragen` |
| Kategorien mit Anzahl und Spielbarkeit lesen | `GET /admin/kategorien` |
| Kategorie anlegen | `POST /admin/kategorien` mit `{"name": "Film"}` |
| Kategorie umbenennen | `POST /admin/kategorien/umbenennen` mit `{"name": "film", "neuer_name": "Kino"}` |
| Kategorie löschen (mit allen Fragen) | `POST /admin/kategorien/loeschen` mit `{"name": "kino"}` |
| Frage anlegen | `POST /admin/fragen` mit `{"kategorie", "frage", "antworten": [4 Texte], "richtig": 0-3}` |
| Frage ändern | `POST /admin/fragen/aendern`, wie oben plus `"alte_frage"` |
| Frage löschen | `POST /admin/fragen/loeschen` mit `{"kategorie", "frage"}` |

Regeln: Eine Kategorie wird im Spiel angeboten, sobald sie mindestens 2 Fragen hat. Kategorienamen werden zu Dateinamen (`Film & TV` wird `film-tv`), höchstens 30 Kategorien. Fragen brauchen 4 verschiedene Antworten und eine markierte Lösung. Läuft gerade ein Duell, während eine Kategorie gelöscht oder umbenannt wird, bekommt der Spieler ein neues Angebot. Löscht man mitten im Spiel alle Kategorien, kann dieses Duell nicht mehr weitergespielt werden.

### Testszenarien (Iteration 8)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T41 | Kategorie anlegen, doppelt anlegen | angelegt, beim zweiten Mal abgelehnt |
| T42 | Kategorie umbenennen | Fragen bleiben, Datei wird umbenannt, Zielname schon vergeben wird abgelehnt |
| T43 | Kategorie löschen | Datei und Kategorie weg, unbekannte Kategorie gibt 404 |
| T44 | Frage ändern | in Datei und im Spiel geändert, doppelter Text und ungültige Eingabe abgelehnt |
| T45 | Neue Kategorie mit weniger als 2 Fragen | als "nicht spielbar" markiert, im Spiel nicht angeboten |
| T46 | Kategorie wird während eines Duells gelöscht oder hat zu wenig Fragen | Spieler bekommt ein neues Angebot, Duell läuft weiter |
| T47 | Neue Schnittstellen ohne Passwort | 401, nichts wird verändert |
| T48 | Kategoriename mit Pfadangaben (`../`) | wird zu einem harmlosen Namen, nichts außerhalb des Fragenordners wird geschrieben |
| T49 | Browser-Test (automatisiert): anlegen, Fragen eintragen, bearbeiten, umbenennen, löschen, spielen | funktioniert |

## Globale Rangliste (Iteration 9)
Die Rangliste gilt für **alle Spieler auf dem Server** und lässt sich nach Zeitraum filtern:

| Reiter | Zeitraum (gleitend) | `zeitraum=` |
|---|---|---|
| Gesamt | seit Beginn | `gesamt` |
| 30 Tage | letzte 30 Tage | `monat` |
| 7 Tage | letzte 7 Tage | `woche` |
| 24 Std | letzte 24 Stunden | `tag` |

- Die Top 20 werden angezeigt, die Plätze 1 bis 3 mit Medaille.
- Wer nicht in den Top 20 steht, sieht seine **eigene Platzierung** unter einer Trennlinie.
- Schnittstelle: `GET /rangliste?zeitraum=woche&name=Anna` liefert Tabelle, eigene Zeile, Spielerzahl und letzte Duelle.
- Für die Zeiträume werden die letzten 5000 beendeten Duelle mit Zeitstempel gemerkt. "Gesamt" zählt immer alle. Ältere Rangliste-Dateien ohne Zeitstempel funktionieren weiter, ihre alten Duelle zählen nur bei "Gesamt".
- **Grenze:** "Global" heißt hier: alle Spieler **dieses** Servers. Ohne Spieler-Konten kann jemand unter einem fremden Namen spielen. Für eine wirklich vertrauenswürdige Rangliste wären Konten mit Passwort der nächste Schritt.

### Testszenarien (Iteration 9)
| Nr. | Szenario | Erwartung |
|-----|----------|-----------|
| T50 | Duelle vor 40 Tagen, 7 Tagen und heute | jeder Zeitraum zählt nur seine Duelle (die Uhr wird im Test gesteuert) |
| T51 | Siege und Niederlagen pro Zeitraum | Zähler stimmen |
| T52 | Unbekannter Zeitraum | wird abgelehnt (Fehler 400) |
| T53 | Spieler außerhalb der Top-Liste | eigener Platz wird mitgeliefert |
| T54 | Neustart des Servers | Verlauf bleibt erhalten |
| T55 | Alte Rangliste-Datei ohne Verlauf | wird weiter gelesen |
| T56 | Mehr als 5000 Duelle | Verlauf bleibt begrenzt, "Gesamt" zählt weiter alle |
| T57 | Browser-Test (automatisiert): Reiter wechseln, Duell spielen | Zeilen filtern richtig, eigener Platz erscheint unter der Trennlinie |
| T58 | Konsole (automatisiert): `h` bzw. `H` bei einer Eingabe | Hilfe wird angezeigt, danach wird erneut gefragt, Hilfe zählt nicht als Antwort |
| T59 | Browser-Test (automatisiert): H, Esc, Hilfe-Knopf, Tippen im Namensfeld | Hilfe öffnet/schließt; im Eingabefeld löst H nichts aus |
| T60 | Browser-Test (automatisiert): Zifferntasten im Duell | Ziffer wählt Kategorie bzw. Antwort; bei offener Hilfe wird sie ignoriert |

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
| T40 | Browser-Test (automatisiert): Duell mit Sieger spielen | Rangliste und letzte Duelle erscheinen |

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
**Über die Webseite (empfohlen):** `/admin` öffnen, mit dem Admin-Passwort anmelden, Kategorie, Frage und vier Antworten eintragen, richtige Antwort markieren, speichern. Die Frage ist sofort im Spiel. Eine neue Kategorie wird angeboten, sobald sie 2 Fragen hat. Kategorien lassen sich anlegen, umbenennen und löschen, Fragen anlegen, bearbeiten und löschen (siehe Abschnitt Backend).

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
- [x] 8: Backend für Kategorien und Fragen (anlegen, ändern, löschen)
- [x] 9: Globale Rangliste mit Zeiträumen und eigener Platzierung
- [x] 10: Browser-Tests, Testabdeckung, Testkonzept

## Steuerung

| Taste | Wirkung |
|---|---|
| `H` | Steuerungshilfe öffnen/schließen (Webseite). In der Konsole: `h` bei jeder Eingabe |
| `Esc` | Hilfe schließen |
| `1` bis `4` | Antwort bzw. Kategorie wählen (die Nummer steht am Knopf) |

Das Aussehen lässt sich unten auf der Startseite mit „Design“ wechseln (Studio, Pop, Bühne). Test T61 prüft das automatisch.
