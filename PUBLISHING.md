# Veröffentlichung mit GitHub Desktop

## 1. Metadaten vor dem Publish prüfen

Vorgeschlagener Repo-Name: **hass-raiffeisen-mortgage-rates**.
Die vorbereitete Adresse ist
`https://github.com/lukirenggli/hass-raiffeisen-mortgage-rates`.
**`lukirenggli` wurde aus dem Referenzlink abgeleitet und ist kein bestätigter
Account des Nutzers. Prüfe, ob dies wirklich dein GitHub-Account ist.**

Bei abweichendem Account das Skript `scripts/configure_repository.py` mit deinem
echten GitHub-Nutzernamen als erstem Argument aufrufen. Syntax/Hilfe:

```bash
python3 scripts/configure_repository.py --help
```

Auf Windows kann `py` statt `python3` verwendet werden. Das Skript braucht nur
Python, keine Zusatzpakete und keinen Netzwerkzugriff. Es akzeptiert zusätzlich
`--repo` und `--codeowner` und aktualisiert Manifest, README und diese Anleitung.
Bei einem Organisations-Repo mit `--codeowner` einen verantwortlichen Nutzer
oder ein Team im Format `organisation/team` setzen.

Ohne Python: In `custom_components/raiffeisen_mortgage_rates/manifest.json`
`documentation`, `issue_tracker` und `codeowners` auf den echten Account/Repo-Namen
ändern; Repo-URLs in README und hier entsprechend ersetzen. Die technische
Integrations-Domain und Sensor-IDs nicht ändern.

## 2. ZIP entpacken und Repository erstellen

1. ZIP entpacken. Der enthaltene Projektordner ist das **vollständige Repository**.
2. GitHub Desktop öffnen und mit deinem GitHub-Account anmelden.
3. **File → Add Local Repository… → Choose…**: entpackten Projektordner wählen.
4. Weil noch kein `.git` existiert, **create a repository here** wählen.
   Name und übergeordneten Pfad so setzen, dass **derselbe entpackte Ordner**
   verwendet wird, kein gleichnamiger Unterordner.
5. Keine neue README/Lizenz generieren; vorhandene Dateien behalten.
6. Prüfen: `README.md`, `hacs.json`, `.github/`, `custom_components/`, `scripts/`
   und `tests/` liegen direkt im Repo-Hauptverzeichnis.
7. Änderungen prüfen und mit **Initial integration** committen, sofern Desktop
   nicht bereits einen Initial-Commit mit allen Dateien erstellt hat.
8. **Publish repository** anklicken. Beschreibung:
   **Raiffeisen-Hypothekarzinsen für Home Assistant: Festhypothek, SARON und Variabel.**
9. **Keep this code private** deaktivieren. HACS benötigt ein öffentliches Repository.
   [Quelle](https://www.hacs.xyz/docs/publish/start/)
10. **Publish repository** bestätigen.

Alternative: Erst ein neues Repo in Desktop erstellen, dann den **Inhalt** des
entpackten Ordners hineinkopieren. Versteckte Dateien `.github`, `.gitignore` und
`.gitattributes` mitnehmen. Den äusseren ZIP-Ordner nicht verschachteln.

## 3. GitHub vervollständigen

- **Repository → View on GitHub** öffnen.
- **About → Zahnrad**: Beschreibung prüfen und Topics setzen:
  `home-assistant`, `homeassistant`, `hacs`, `marketplace`, `raiffeisen`,
  `mortgage`, `switzerland`, `interest-rates`.
- Issues aktivieren; Hauptbranch vorzugsweise `main`.
- Unter **Actions → Validate integration** die vier Jobs abwarten:
  Offline-Tests/Struktur, Hassfest, HACS und HA-Smoke-Tests.
- Keine HACS-Prüfung ist im Workflow deaktiviert. Alle Jobs müssen grün sein;
  lokale Tests ersetzen die Online-Prüfung nicht.
- `brand/icon.png` und `brand/dark_icon.png` liegen in der Integration. Falls
  die externe Brands-Prüfung zusätzliche Katalog-/Release-Schritte verlangt,
  nach aktuellem Publisher-Prozess vorgehen, nicht einen Fehler als bestanden deklarieren.
- Actions können bei Forks/Organisationen zunächst freigeschaltet werden müssen.

Die Workflows laden Abhängigkeiten auf GitHub; sie wurden bei der ZIP-Erstellung
nicht bereits auf GitHub ausgeführt. Der erste Publish kann wegen noch fehlender
Topics/Metadaten fehlschlagen; nach deren Ergänzung **Re-run all jobs** ausführen.

## 4. Installation in deiner HA-Instanz testen

Manuelle Installation ist schon vor GitHub-Publish möglich. Nach Publish das
eigene Repository über **Marketplace → Aus Link hinzufügen** installieren.
Bankcode `1196` verwenden und [TESTING.md](TESTING.md) abarbeiten: drei Geräte,
zwölf Zinssensoren (bei unveränderter API-Struktur), Einheit `%` und Fehlerverhalten.

## 5. Release erstellen

1. GitHub **Releases → Draft a new release** öffnen.
2. Tag **1.0.0** anlegen, Ziel ist der Hauptbranch.
3. Titel **1.0.0 – Raiffeisen Hypothekarzinsen**.
4. Release Notes aus [CHANGELOG.md](CHANGELOG.md) übernehmen.
5. Nach bestandenen Checks und realem HA-Test den Release veröffentlichen.

`manifest.json` hat Version `1.0.0`; Tag und Version müssen zusammenpassen.
Ein Tag allein ist kein veröffentlichter Release. Kein zusätzliches ZIP-Asset nötig:
`zip_release` ist nicht gesetzt; HACS installiert direkt aus Repository/Tag.
Das mitgelieferte Repository-ZIP ist kein speziell strukturiertes Release-Asset.
[Quelle: HACS](https://www.hacs.xyz/docs/publish/start/)

## 6. Globale Katalogaufnahme (optional, separat)

Das Custom Repository ist nach Veröffentlichung benutzbar. Für globale Suchbarkeit
den aktuellen Prozess zur Aufnahme in `hacs/default` befolgen: vollständige
Metadaten, Brand-Assets, Release, grüne Validierungen und Katalogeinreichung.
Eine Aufnahme ist nicht automatisch und wird nicht garantiert.
[Quelle](https://www.hacs.xyz/docs/publish/include/)

## Spätere Updates

Code ändern, lokal testen, committen, **Push origin** in Desktop, GitHub-Checks,
Manifest-Version erhöhen und passenden neuen Release-Tag veröffentlichen.
Nach Updates den von HA angeforderten Neustart durchführen. Eindeutige IDs nicht
willkürlich ändern.

Weiterführend:
https://contributors.home-assistant.io/marketplace/guides/integrations/
