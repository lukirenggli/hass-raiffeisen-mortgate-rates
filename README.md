# Raiffeisen Hypothekarzinsen für Home Assistant

![Raiffeisen Hypothekarzinsen: Festhypothek, SARON und variable Hypothek](assets/banner.png)

Unabhängige Community-Integration für veröffentlichte Raiffeisen-Hypothekarzinsen.
**Home Assistant 2026.11.0 oder neuer.** Installation über Marketplace (früher HACS)
oder manuell. Kein Login, keine API-Schlüssel, keine Finanztransaktionen.

[![Integration in Home Assistant einrichten](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=raiffeisen_mortgage_rates)

**Direkt einrichten:** Der Button öffnet den Einrichtungsdialog in deiner Home-Assistant-Instanz.
Die Integration muss vorher über Marketplace oder manuell installiert sein.
Er installiert keine Dateien und hinterlegt keine private Instanz-Adresse im Repository.

## Funktionen

- Eine gemeinsame, lesende API-Abfrage für alle Produkte.
- Drei Gerätegruppen: **Festhypothek**, **SARON**, **Variabel**.
- Ein numerischer Zinssensor pro tatsächlich gelieferter Variante/Laufzeit.
- Automatische Erkennung neuer Laufzeiten ohne Neustart.
- Standardintervall: **60 Minuten (1 Stunde)**; in den Optionen zwischen
  **60 und 10080 Minuten** einstellbar. Es gibt keine zugesicherte API-Quote.
- Ein Aktualisieren-Button pro Gruppe; jeder aktualisiert sämtliche Produkte.
- Einheit **%**, State-Class `measurement`, Historie und Langzeitstatistik.
- Deutsche, englische, französische und italienische Bedienoberfläche.
- Begrenzte Diagnose ohne Zugangsdaten oder vollständige API-Antwort.

## Die drei Gruppen und ihre Sensoren

Anhand der vom Nutzer gelieferten Antwort vom **1. Dezember 2026** entstehen
**12 Zinssensoren und 3 Aktualisieren-Buttons** auf **genau drei Geräten pro Bankcode**.
Die Geräte dienen zur Gruppierung im HA-Geräteregister; es werden keine zusätzlichen
Group-Helper angelegt. Andere Bankcodes/spätere Antworten können andere Varianten liefern.

Die folgenden Werte sind **bereitgestellte Beispiel-/Referenzdaten, nicht live
geprüfte aktuelle Angebote**:

| Gerätegruppe | API-Typ | Laufzeit | API-Zins in % |
|---|---|---|---:|
| Festhypothek | `FIXED` | 24 Monate / 2 Jahre | 1.69 |
| Festhypothek | `FIXED` | 36 Monate / 3 Jahre | 1.76 |
| Festhypothek | `FIXED` | 48 Monate / 4 Jahre | 1.83 |
| Festhypothek | `FIXED` | 60 Monate / 5 Jahre | 1.88 |
| Festhypothek | `FIXED` | 72 Monate / 6 Jahre | 1.91 |
| Festhypothek | `FIXED` | 84 Monate / 7 Jahre | 1.95 |
| Festhypothek | `FIXED` | 96 Monate / 8 Jahre | 1.99 |
| Festhypothek | `FIXED` | 108 Monate / 9 Jahre | 2.01 |
| Festhypothek | `FIXED` | 120 Monate / 10 Jahre | 2.05 |
| SARON | `SARONFLEX` | 36 Monate / 3 Jahre | 1.10 |
| SARON | `SARONFLEX` | 60 Monate / 5 Jahre | 1.00 |
| Variabel | `VARIABLE` | Keine feste Laufzeit angegeben | 3.00 |

Der API-Typ `SARON` wird ebenfalls der SARON-Gruppe zugeordnet. `SARONFLEX` bleibt
in Attributen und eindeutigen IDs erhalten, damit verschiedene API-Typen nicht kollidieren.

**Zinsskala:** API-`rate: 1.69` wird als 1,69 % dargestellt, ohne Multiplikation
oder Division durch 100. Jeder Sensor verwendet ausschliesslich `variants[].rate`.
SARON-`dailyRate` und `surcharge` werden als Attribute bereitgestellt, nicht nochmals
auf den Zins addiert. Es gibt keine Rundung der gespeicherten API-Zinsen.

**SARON-Hinweis:** Gemäss den mitgelieferten API-Bedingungen sind SARON-Flex-Zinsen
indikativ; der effektive Vertragszins kann erst am Zinstermin feststehen. Die
Integration berechnet keinen zukünftigen Zins und gibt keine Finanzberatung.

## Installation über Marketplace

Ab HA 2026.11 ist HACS als Marketplace integriert; eine zusätzliche HACS-Installation
ist nicht nötig. [Quelle: HACS](https://www.hacs.xyz/docs/publish/).

1. **Einstellungen → Marketplace → Aus Link hinzufügen / Add from link** öffnen.
2. Diese Repository-Adresse eingeben:
   `https://github.com/lukirenggli/hass-raiffeisen-mortgate-rates`.
3. Falls gefragt, **Integration** als Typ auswählen und GitHub verbinden.
4. **Raiffeisen Hypothekarzinsen** installieren; einen angeforderten Neustart ausführen.
5. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach
   **Raiffeisen Hypothekarzinsen** suchen.
6. Bankcode **1196** bestätigen und das Abrufintervall wählen.

Für ältere HA-/HACS-Versionen ist dieses Release wegen der Mindestversion nicht vorgesehen.

### Manuelle Installation

Nur `custom_components/raiffeisen_mortgage_rates` nach
`config/custom_components/raiffeisen_mortgage_rates` kopieren, HA neu starten und
die Integration hinzufügen. Nicht den ganzen Repository-Ordner in `custom_components`
kopieren. Das Repo-ZIP ist **kein Add-on/App-Archiv** und wird nicht direkt in HA hochgeladen.

## Konfiguration und Subskription

| Einstellung | Standard | Bedeutung |
|---|---|---|
| Bankcode | `1196` | Vier Ziffern für den Bankkontext; führende Nullen bleiben erhalten |
| Abrufintervall | 60 Minuten | Gemeinsames GET für alle Sensoren; 60 bis 10080 Minuten |
| Kanal | `INFORMATION` | Fest im Client gesetzt |

**Stündliches Polling ab Version 1.0.1:** Neue Einträge verwenden 60 Minuten.
Vorhandene Einträge mit dem bisherigen Standard von 720 Minuten werden beim
Versionswechsel einmalig auf 60 Minuten umgestellt. Einträge ohne gespeichertes
Intervall erhalten ebenfalls 60 Minuten. Andere individuell gewählte Intervalle
und sämtliche weiteren Optionen bleiben unverändert. Der Bankcode, die Sensor-IDs
und die Historie werden durch diese Migration nicht geändert.

Das Intervall bleibt über die Optionen konfigurierbar (60 bis 10080 Minuten).
Nach erfolgreichem Update und dem angeforderten HA-Neustart das Intervall in
Einstellungen > Geräte & Dienste > Raiffeisen Hypothekarzinsen > Optionen prüfen.
Ein initialer oder manueller Abruf ist weiterhin zusätzlich zum Polling möglich.

**Subskription** bedeutet hier eine Home-Assistant-Konfiguration mit regelmässigem
Polling. Aus dem vorliegenden GET-Endpunkt ist kein Push-/Webhook-Abonnementdienst
belegt. Es wird kein Bank-Abonnement abgeschlossen und keine Hypothek beantragt.

Ein Abruf prüft die API beim Einrichten, ein weiterer erfolgt beim Laden der
Integration (auch nach Neustart), danach gemeinsame Abrufe im gewählten Intervall
und auf Tastendruck. Der Coordinator kann schnelle Aktualisierungsanfragen bündeln.
Eine Intervalländerung lädt den Eintrag neu und löst einen initialen Abruf aus.

Der Bankcode ist zur Erhaltung stabiler Identitäten nach Einrichtung unveränderlich.
Für eine andere Bank einen zusätzlichen Eintrag anlegen. Derselbe Bankcode kann nicht
zweimal eingerichtet werden.

Anfrage: `GET https://api.raiffeisen.ch/loan-product-service/v1/products`

```json
{
  "Accept": "application/json",
  "Content-Type": "application/json",
  "x-rai-bankcode": "1196",
  "x-rai-channel": "INFORMATION"
}
```

HTTPS-Zertifikate werden standardmässig geprüft, Redirects nicht verfolgt;
Timeout: 30 Sekunden. Die Integration sendet nur den Bankcode, den Kanal und die
HTTP-Header, keine Kundennummer oder Hypothekenkonten. Die API sieht technisch
deine öffentliche IP-Adresse. Keine eigene Telemetrie.

## Attribute und Datenqualität

Attribute: `product_name`, `product_type`, `duration_in_months`, `duration_in_years`
(sofern eine Laufzeit vorhanden ist), `rate_published`, `rate_fixation_datetime`,
`product_rate_fixation_datetime`, `bankcode`, `last_successful_update`, `indicative`.
Weitere Felder wie `minimumLoan`, `rateScale`, `roundingPolicy`, `saronValueDateTime`,
`saronDailyRate`, `saronRefinancingRate`, `dailyRate`, `surcharge` werden übernommen,
sofern die API sie liefert. Zeitstempel-Attribute bleiben unveränderte API-Texte;
`last_successful_update` ist der erfolgreiche Abrufzeitpunkt in UTC.

- Netzwerk-, HTTP-, JSON- oder Schemafehler machen Zinssensoren **unavailable**.
  Ein alter Zins wird nicht als frisch verfügbar ausgegeben.
- Fehlende, `null` oder nicht veröffentlichte Zinsen sind unavailable, nie künstlich
  null Prozent. Ein echtes `rate: 0` bleibt dagegen ein gültiger Wert.
- Erfolgreiche Antworten ersetzen den kompletten Snapshot. Entfernte Varianten
  bleiben im Register und Verlauf, sind aber unavailable.
- Neue Laufzeiten werden automatisch ergänzt. IDs beruhen auf Bankcode, API-Typ
  und Laufzeit, nicht Reihenfolge oder Zinswert.
- Varianten mit identischem Typ und identischer Laufzeit sind im bekannten
  Schema nicht unterscheidbar und werden als Datenfehler abgelehnt.
- Unbekannte Produkttypen werden ignoriert. Beim Einrichten muss mindestens ein
  unterstützter, veröffentlichter Zins vorhanden sein.
- Buttons bleiben nach einem API-Fehler bedienbar. Bei HTTP 429 gibt es keinen
  unmittelbaren Retry-Loop; weitere Abrufe folgen dem Coordinator-Plan.
- Ein alter Publikationszeitpunkt ist nicht automatisch ein Fehler: variable
  Zinsen können lange unverändert bleiben. Keine erfundene Gültigkeitsdauer.

HA vergibt die tatsächlichen Entity-IDs anhand der Anzeigenamen und vorhandener
Entitäten. Für ein Dashboard drei **Entitäten-Karten** erstellen und pro Gerät
seine Zinssensoren über den Editor auswählen. Eine Verlaufskarte zeigt die
historischen Zinssätze ohne zusätzliche Frontend-Abhängigkeiten.

## Tests und Betrieb

Die bisherige Version 1.0.0 wurde in einer realen Home-Assistant-Instanz ab Version 2026.11
über den Repository-Link im Marketplace installiert und mit Bankcode `1196`
sowie einem Abrufintervall von 720 Minuten eingerichtet.

Der Betreiber hat folgende Ergebnisse bestätigt:

- Drei Geräte mit neun Festhypothek-, zwei SARON- und einem variablen Zinssensor.
- Festhypothek und SARON verwenden den API-Wert `rate` direkt; SARON-Zuschläge
  werden nicht nochmals addiert. Variabel hat keine erfundene Laufzeit oder Mindestkreditsumme.
- Alle drei Aktualisieren-Buttons aktualisieren die Produkte.
- Eine Intervalländerung bleibt nach Home-Assistant-Neustart erhalten.
- Historie und Langzeitstatistik werden geschrieben; die Diagnose enthält keine Kundendaten.
- Nach Wiederherstellen der API-Verbindung liefert eine Aktualisierung wieder verfügbare Zinsen.

Die automatisierten GitHub-Prüfungen für HACS, Hassfest, Parser/Client und
HA-Klassen-Smoke-Tests sind für den bisherigen Code erfolgreich gelaufen.
Manuelle und automatisierte Ergebnisse werden getrennt in [TESTING.md](TESTING.md)
dokumentiert. Dies ist keine Zusicherung einer fehlerfreien Funktion in jeder Umgebung;
dort sind auch die noch nicht manuell bestätigten Testfälle aufgeführt.

## Lizenz und Unabhängigkeit

MIT-Lizenz für Code, nicht für Bankdaten oder Marken. Das neutrale Haus-/Prozent-
Icon ist selbst erstellt und kein Raiffeisen-Logo. Keine offizielle Unterstützung
durch Raiffeisen oder Home Assistant.

## Quellen und Referenz

API-Vertrag: vom Nutzer bereitgestellte JSON-Antwort und Headerkonfiguration.
Endpunkt: https://api.raiffeisen.ch/loan-product-service/v1/products

- [Custom integrations veröffentlichen](https://contributors.home-assistant.io/marketplace/guides/integrations/)
- [HACS-Anforderungen](https://www.hacs.xyz/docs/publish/integration/)
- [DataUpdateCoordinator](https://developers.home-assistant.io/docs/integration_fetching_data/)

### English summary

Read-only Raiffeisen mortgage rates integration for Home Assistant 2026.11+.
One polling subscription per bank code (default 1196), three service devices,
one percent sensor per API variant, and three shared refresh buttons. The supplied
response produces nine fixed, two SARON Flex and one variable rate sensors.
SARON rates are indicative, not forecasts. Use the setup button after installing the integration through the Marketplace or manually.
