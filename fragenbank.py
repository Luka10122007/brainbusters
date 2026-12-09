"""Fragendatenbank verwalten: Fragen hinzufügen, löschen, speichern."""
import json
import re
import shutil
import threading
from pathlib import Path

from quiz import pruefe_frage

MAX_KATEGORIEN = 30
MAX_FRAGETEXT = 200
MAX_ANTWORTTEXT = 80
_sperre = threading.Lock()


def kategorie_name(text):
    """Macht aus 'Film & Fernsehen' einen Dateinamen wie 'film-fernsehen'."""
    name = text.strip().lower()
    for alt, neu in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        name = name.replace(alt, neu)
    name = re.sub(r"[^a-z0-9]+", "-", name).strip("-")[:30]
    if len(name) < 2:
        raise ValueError("Bitte gib einen Kategorienamen mit mindestens 2 Buchstaben ein.")
    return name


def bereinige_frage(frage, antworten, richtig):
    """Prüft die Eingabe streng und gibt eine saubere Frage zurück."""
    frage = str(frage).strip()
    if not frage or len(frage) > MAX_FRAGETEXT:
        raise ValueError(f"Der Fragetext muss 1 bis {MAX_FRAGETEXT} Zeichen lang sein.")
    if not isinstance(antworten, list) or len(antworten) != 4:
        raise ValueError("Es werden genau 4 Antworten benötigt.")
    antworten = [str(a).strip() for a in antworten]
    if any(not a or len(a) > MAX_ANTWORTTEXT for a in antworten):
        raise ValueError(f"Jede Antwort muss 1 bis {MAX_ANTWORTTEXT} Zeichen lang sein.")
    if len({a.lower() for a in antworten}) != 4:
        raise ValueError("Die vier Antworten müssen verschieden sein.")
    if isinstance(richtig, bool) or richtig not in (0, 1, 2, 3):
        raise ValueError("Bitte markiere die richtige Antwort.")
    neu = {"frage": frage, "antworten": antworten, "richtig": richtig}
    pruefe_frage(neu)
    return neu


def _schreibe(ordner, name, fragen):
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    datei = ordner / f"{name}.json"
    zwischen = datei.with_suffix(".tmp")
    zwischen.write_text(json.dumps(fragen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    zwischen.replace(datei)  # ersetzt die Datei in einem Schritt, nie halb geschrieben


def fuege_hinzu(kategorien, ordner, kategorie, frage, antworten, richtig):
    """Speichert eine neue Frage in der Datei und im laufenden Spiel."""
    name = kategorie_name(kategorie)
    neu = bereinige_frage(frage, antworten, richtig)
    with _sperre:
        bisher = kategorien.get(name, [])
        if any(f["frage"].lower() == neu["frage"].lower() for f in bisher):
            raise ValueError("Diese Frage gibt es in dieser Kategorie schon.")
        if name not in kategorien and len(kategorien) >= MAX_KATEGORIEN:
            raise ValueError(f"Es sind höchstens {MAX_KATEGORIEN} Kategorien möglich.")
        _schreibe(ordner, name, bisher + [neu])
        kategorien.setdefault(name, []).append(neu)
    return name


def loesche(kategorien, ordner, kategorie, frage_text):
    """Entfernt eine Frage. Kategorien mit weniger als 2 Fragen werden im Spiel nicht angeboten."""
    with _sperre:
        if kategorie not in kategorien:
            raise KeyError("Kategorie nicht gefunden.")
        liste = kategorien[kategorie]
        treffer = [f for f in liste if f["frage"] == frage_text]
        if not treffer:
            raise KeyError("Frage nicht gefunden.")
        _schreibe(ordner, kategorie, [f for f in liste if f is not treffer[0]])
        liste.remove(treffer[0])


def aendere_frage(kategorien, ordner, kategorie, alte_frage, frage, antworten, richtig):
    """Ändert Text, Antworten und Lösung einer vorhandenen Frage."""
    neu = bereinige_frage(frage, antworten, richtig)
    with _sperre:
        if kategorie not in kategorien:  # auch die Schreibweise "Rap" statt "rap" verstehen
            try:
                kategorie = kategorie_name(kategorie)
            except ValueError:
                pass
        if kategorie not in kategorien:
            raise KeyError("Kategorie nicht gefunden.")
        liste = kategorien[kategorie]
        stelle = next((i for i, f in enumerate(liste) if f["frage"] == alte_frage), None)
        if stelle is None:
            raise KeyError("Frage nicht gefunden.")
        if any(i != stelle and f["frage"].lower() == neu["frage"].lower() for i, f in enumerate(liste)):
            raise ValueError("Diese Frage gibt es in dieser Kategorie schon.")
        geaendert = list(liste)
        geaendert[stelle] = neu
        _schreibe(ordner, kategorie, geaendert)
        liste[stelle] = neu


def lege_kategorie_an(kategorien, ordner, name):
    """Legt eine leere Kategorie an. Sie wird im Spiel angeboten, sobald sie 2 Fragen hat."""
    slug = kategorie_name(name)
    with _sperre:
        if slug in kategorien:
            raise ValueError("Diese Kategorie gibt es schon.")
        if len(kategorien) >= MAX_KATEGORIEN:
            raise ValueError(f"Es sind höchstens {MAX_KATEGORIEN} Kategorien möglich.")
        _schreibe(ordner, slug, [])
        kategorien[slug] = []
    return slug


def benenne_kategorie_um(kategorien, ordner, alt, neu):
    """Benennt eine Kategorie um. Die Fragen bleiben erhalten."""
    slug = kategorie_name(neu)
    with _sperre:
        if alt not in kategorien:
            raise KeyError("Kategorie nicht gefunden.")
        if slug == alt:
            return slug
        if slug in kategorien:
            raise ValueError("Diese Kategorie gibt es schon.")
        _schreibe(ordner, slug, kategorien[alt])
        (Path(ordner) / f"{alt}.json").unlink(missing_ok=True)
        kategorien[slug] = kategorien.pop(alt)
    return slug


def loesche_kategorie(kategorien, ordner, name):
    """Löscht eine Kategorie samt allen ihren Fragen."""
    with _sperre:
        if name not in kategorien:
            raise KeyError("Kategorie nicht gefunden.")
        (Path(ordner) / f"{name}.json").unlink(missing_ok=True)
        del kategorien[name]


def vorbereiten(ordner, vorlage):
    """Ist der Fragenordner leer (z. B. neue Festplatte), werden die Startfragen kopiert."""
    ordner, vorlage = Path(ordner), Path(vorlage)
    if ordner.resolve() != vorlage.resolve() and not list(ordner.glob("*.json")):
        ordner.mkdir(parents=True, exist_ok=True)
        for datei in vorlage.glob("*.json"):
            shutil.copy(datei, ordner / datei.name)
