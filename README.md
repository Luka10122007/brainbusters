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

## Neue Fragen hinzufügen
Eine `.json`-Datei im Ordner `fragen` ergänzen oder erweitern. `richtig` zählt ab 0.

## Iterationen
- [x] 0: Eine Frage, erste Tests, Pipeline (nur Testen)
- [x] 1: Kategorien und Prüfung der Fragen
- [x] 2: Runden, Punkte, Sieger
- [ ] 3: Duell gegen Freund oder Zufallsgegner
- [ ] 4: Weboberfläche und Zeitlimit
- [ ] 5: Auslieferung über die Pipeline
