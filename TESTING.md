# Testnachweise

## Testumgebung und Einordnung

Die dokumentierte manuelle Prüfung der bisherigen Version 1.0.0 erfolgte in der realen Home-Assistant-Instanz des Betreibers
(Home Assistant mindestens 2026.11.0), mit Bankcode `1196`, eingerichtetem
720-Minuten-Intervall und Installation über den Repository-Link im Marketplace.
Die angekreuzten Ergebnisse wurden vom Betreiber ausdrücklich bestätigt.
Eine genaue HA-Unterversion wurde nicht dokumentiert.

**Stand: 13 von 18 manuellen Punkten bestanden; fünf noch nicht bestätigt.**
Ein offener Haken bedeutet nicht getestet oder nicht nachgewiesen, nicht automatisch fehlgeschlagen.
Automatisierte Tests ersetzen diese fünf manuellen Prüfungen nicht.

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

Sechs Tests mit echten HA-Klassen werden lokal ohne installiertes HA übersprungen.
Auf GitHub wurden sie mit installiertem Home Assistant erfolgreich ausgeführt,
zusätzlich zu erfolgreichen HACS- und Hassfest-Prüfungen. Die 29 Parser-/Client-Tests
sind ebenfalls bestanden. Diese Smoke-Tests ersetzen keine manuelle Abnahme.
Nach jeder Änderung sind die GitHub-Prüfungen für den neuen Commit erneut auszuführen.

## Manuelle Abnahme

- [x] Home Assistant mindestens 2026.11.0.
- [ ] Integration erscheint nach Installation in der Integrationssuche.
- [x] Einrichtung mit `1196` / 720 Minuten erfolgreich.
- [ ] Ein zweiter Eintrag desselben Bankcodes wird abgelehnt.
- [x] Drei Geräte: Festhypothek, SARON, Variabel.
- [x] Bei der gelieferten API-Struktur 9 + 2 + 1 Zinssensoren.
- [x] Festhypothek verwendet direkt `rate`; Einheit `%`, keine Währung.
- [x] SARON verwendet `rate`, nicht `dailyRate` oder doppelt addierten Zuschlag.
- [x] Variabel ohne erfundene Laufzeit oder Mindestkredit.
- [x] Jeder Aktualisieren-Button aktualisiert alle drei Produkte.
- [x] Intervalländerung und Neustart erhalten die Einstellung.
- [ ] Publikationszeitpunkt und erfolgreicher Abrufzeitpunkt unterscheidbar.
- [x] Historie/Langzeitstatistik wird geschrieben.
- [ ] API-Verbindung testweise blockieren: Zinssensoren unavailable, Buttons bedienbar.
- [x] Nach Wiederherstellen führt Aktualisieren zu verfügbaren Zinsen.
- [ ] Entladen/Entfernen hinterlässt keine laufenden Listener oder Abfragen.
- [x] Diagnose herunterladen: keine Kundendaten enthalten.
- [x] Marketplace-Download aus eigenem öffentlichem Repo funktioniert.

Neue/entfernte Varianten und unveröffentlichte Daten mit Mocks testen, nicht
über Änderungen an der Bank-API. Keine Finanztransaktionen auslösen.


## Noch manuell zu prüfen

1. **Integrationssuche:** Unter Einstellungen > Geräte & Dienste > Integration
   hinzufügen nach Raiffeisen Hypothekarzinsen suchen; prüfen, ob der Eintrag erscheint.
2. **Doppelter Bankcode:** Die Einrichtung mit `1196` nochmals starten. Sie muss
   mit einer Bereits-eingerichtet-Meldung abbrechen; kein zweiter Eintrag darf entstehen.
3. **Zeitstempel:** An einem Zinssensor `rate_fixation_datetime` und
   `last_successful_update` ansehen. Nach manuellem Aktualisieren muss der
   Abrufzeitpunkt aktuell sein; der API-Publikationszeitpunkt muss als eigenes Feld erhalten bleiben.
4. **API-Ausfall:** Nur die Verbindung dieser HA-Instanz zu `api.raiffeisen.ch`
   gezielt blockieren (z. B. per Firewall), einen Aktualisieren-Button drücken und
   den 30-Sekunden-Timeout abwarten. Zinsen müssen unavailable werden; Buttons
   bleiben bedienbar. Blockierung danach entfernen und Wiederherstellung prüfen.
5. **Entladen:** Den Integrationseintrag testweise deaktivieren/entladen.
   Mit Protokoll- oder Netzwerkkontrolle prüfen, dass keine geplanten Abrufe
   weiterlaufen; danach wieder aktivieren. Keine Testdaten durch vorschnelles
   Löschen des Eintrags oder der Historie verlieren.

Erst nach tatsächlich erfolgreichen Ergebnissen die fünf Haken setzen, den
Status und den README-Testumfang aktualisieren. Bei einem Fehler dessen Ursache
beheben und erneut testen. Keine pauschale Bestätigung der gesamten Liste.

## Zusätzliche Abnahme für Version 1.0.1: stündliches Polling

Die oben bestätigten Tests mit 720 Minuten beschreiben Version 1.0.0. Sie werden
nicht nachträglich als erfolgreiche 60-Minuten-Tests ausgegeben.
Für die neue Version sind zusätzlich folgende Tests in echtem HA offen:

- [ ] Ein bisheriger 720-Minuten-Eintrag zeigt nach Update/Neustart 60 Minuten;
      vorhandene Sensor-IDs und Historie bleiben erhalten.
- [ ] Ein neu eingerichteter Eintrag bietet standardmässig 60 Minuten an.
- [ ] Im normalen Betrieb erfolgen erfolgreiche automatische Abrufe im
      60-Minuten-Intervall, ohne zwischendurch manuell zu aktualisieren.
- [ ] Ein individuell abweichendes Intervall bleibt nach Migration erhalten.

Die neuen Unit-Tests prüfen Standardwert, Optionsmigration, Erhaltung individueller
Einstellungen und einmaliges Verhalten. Ein lokaler Unit-Test ist kein Nachweis
für realen Timerbetrieb in Home Assistant. Automatische Fehlerbehandlung kann
bei API-Ausfällen vom normalen Stundenrhythmus abweichen.
