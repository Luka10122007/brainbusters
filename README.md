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

## Server starten
    pip install -r requirements.txt
    python -m uvicorn server:app
Dann im Browser `http://127.0.0.1:8000/docs` öffnen: Dort kann man die Schnittstelle ausprobieren.

## Neue Fragen hinzufügen
Eine `.json`-Datei im Ordner `fragen` ergänzen oder erweitern. `richtig` zählt ab 0.

## Iterationen
- [x] 0: Eine Frage, erste Tests, Pipeline (nur Testen)
- [x] 1: Kategorien und Prüfung der Fragen
- [x] 2: Runden, Punkte, Sieger
- [x] 3: Duell gegen Freund oder Zufallsgegner
- [x] 4: Weboberfläche und Zeitlimit
- [ ] 5: Auslieferung über die Pipeline
