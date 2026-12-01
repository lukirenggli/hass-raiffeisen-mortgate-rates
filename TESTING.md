# Testplan und Grenzen

## Automatisierte lokale Prüfung

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_repository.py
```

Benötigt `aiohttp` (siehe `requirements-dev.txt`). Keine laufende HA-Instanz für
Parser-/Client-Tests nötig. Fixtures sind reduzierte Nutzerdaten, kein Live-Angebot:
Typen, Laufzeiten und Zinssätze sind erhalten; Textblöcke/Sprachen fehlen und
Zeitstempeldetails sind vereinfacht.

29 lokale Tests decken unter anderem die exakten Headers, alle Varianten,
Zinsskala, SARON, variablen Zins, Null/fehlende/unveröffentlichte Werte,
Nicht-Zahlen, doppelte Identitäten, neue Laufzeiten, Netzwerk/Timeout, HTTP-Fehler,
Rate-Limit und JSON-/Schemafehler ab.

Sechs Tests mit echten HA-Klassen werden ohne installiertes HA **übersprungen**.
Auf GitHub laufen sie nach Installation von Home Assistant, zusätzlich zu Hassfest
und HACS. Sie sind Smoke-Tests für Klassen/Entitäten und ersetzen keinen
vollständigen Einrichtungstest mit echtem HA und Netzwerk.

## Manuelle Abnahme

- [ ] Home Assistant mindestens 2026.11.0.
- [ ] Integration erscheint nach Installation in der Integrationssuche.
- [ ] Einrichtung mit `1196` / 720 Minuten erfolgreich.
- [ ] Ein zweiter Eintrag desselben Bankcodes wird abgelehnt.
- [ ] Drei Geräte: Festhypothek, SARON, Variabel.
- [ ] Bei der gelieferten API-Struktur 9 + 2 + 1 Zinssensoren.
- [ ] Festhypothek verwendet direkt `rate`; Einheit `%`, keine Währung.
- [ ] SARON verwendet `rate`, nicht `dailyRate` oder doppelt addierten Zuschlag.
- [ ] Variabel ohne erfundene Laufzeit oder Mindestkredit.
- [ ] Jeder Aktualisieren-Button aktualisiert alle drei Produkte.
- [ ] Intervalländerung und Neustart erhalten die Einstellung.
- [ ] Publikationszeitpunkt und erfolgreicher Abrufzeitpunkt unterscheidbar.
- [ ] Historie/Langzeitstatistik wird geschrieben.
- [ ] API-Verbindung testweise blockieren: Zinssensoren unavailable, Buttons bedienbar.
- [ ] Nach Wiederherstellen führt Aktualisieren zu verfügbaren Zinsen.
- [ ] Entladen/Entfernen hinterlässt keine laufenden Listener oder Abfragen.
- [ ] Diagnose herunterladen: keine Kundendaten enthalten.
- [ ] Marketplace-Download aus eigenem öffentlichem Repo funktioniert.

Neue/entfernte Varianten und unveröffentlichte Daten mit Mocks testen, nicht
über Änderungen an der Bank-API. Keine Finanztransaktionen auslösen.

## Bei Paket-Erstellung nicht geprüft

Live-GET mit Bankheaders, reale HA-Einrichtung/Entladung, Langzeitstatistiken,
Marketplace-Installation und GitHub-Actions. Vor stabilem Release nachholen.
