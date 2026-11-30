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

## Iterationen
- [x] 0: Eine Frage, erste Tests, Pipeline (nur Testen)
- [ ] 1: Kategorien und Prüfung der Fragen
- [ ] 2: Runden, Punkte, Sieger
- [ ] 3: Duell gegen Freund oder Zufallsgegner
- [ ] 4: Weboberfläche und Zeitlimit
- [ ] 5: Auslieferung über die Pipeline
