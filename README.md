# Netzfrequenz für Home Assistant

<img src="custom_components/netzfrequenz/brand/icon@2x.png" alt="Netzfrequenz: Strommast mit Sinuswelle" width="128" height="128">

Eine über die Oberfläche konfigurierbare Integration für die aktuelle Netzfrequenz von [netzfrequenzmessung.de](https://netzfrequenzmessung.de/aktuelles.htm). **Keine YAML-Konfiguration erforderlich.** Die Darstellung gestaltest du mit den vorhandenen Dashboard-Karten.

## Voraussetzungen

- Home Assistant **2025.3 oder neuer**.
- Internetzugriff auf `dat.netzfrequenzmessung.de`, HTTPS-Port **9080**.
- Für die komfortable Installation: [HACS](https://www.hacs.xyz/).

Die Integration wird unabhängig vom Messstellenbetreiber entwickelt. Die Quelle stellt ihre API für den **privaten Gebrauch** bereit. Eine kommerzielle Nutzung muss mit dem Betreiber geklärt werden. Es handelt sich um eine externe Messung im Stromverbundnetz, nicht um eine Messung an deinem Hausanschluss.

## Installation mit HACS

Dieses Repository ist zunächst ein **benutzerdefiniertes Repository**, kein Eintrag im HACS-Standardkatalog.

Das Repository ist öffentlich und kann über die folgende Anleitung in HACS hinzugefügt werden. Die HACS-Validierung läuft bei jedem Push und kann im GitHub-Reiter **Actions** auch manuell gestartet werden.

1. Öffne HACS in Home Assistant.
2. Öffne das Menü oben rechts und wähle **Benutzerdefinierte Repositories**.
3. Trage `https://github.com/Chlorex/Netzfrequenz` ein und wähle den Typ **Integration**.
4. Suche in HACS nach **Netzfrequenz** und lade die Integration herunter.
5. Starte Home Assistant neu.
6. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen** und suche nach **Netzfrequenz**.
7. Wähle das Abrufintervall und bestätige. Die Verbindung wird bei der Einrichtung geprüft.

Alternativ kopierst du `custom_components/netzfrequenz` aus diesem Repository nach `/config/custom_components/netzfrequenz` und führst anschließend die Schritte ab dem Neustart aus.

## Abrufintervall ändern

Unter **Einstellungen → Geräte & Dienste → Netzfrequenz → Konfigurieren** kannst du das Intervall ändern. Standard: **3 Sekunden**, Minimum: **1 Sekunde**, Maximum: **3600 Sekunden**.

Die Integration wird danach automatisch neu geladen. Ein Neustart von Home Assistant ist nicht erforderlich.

Die Quelle veröffentlicht alle **drei Sekunden** einen gleitenden Mittelwert der letzten drei Sekunden. Ein Abruf jede Sekunde liefert deshalb nicht jede Sekunde einen neuen Messwert. Laut Betreiber soll die API nicht häufiger als einmal pro Sekunde abgerufen werden. Kurze Intervalle können viele Datenbankeinträge erzeugen; für langfristige Beobachtung sind beispielsweise 30 oder 60 Sekunden sinnvoll.

## Sensoren

| Sensor | Bedeutung |
| --- | --- |
| Frequenz | Messwert in Hz, Anzeige mit drei Nachkommastellen; unterstützt Langzeitstatistiken |
| Messzeitpunkt | UTC-Zeitstempel aus der Quelle; Diagnoseentität, standardmäßig deaktiviert |

Den optionalen Messzeitpunkt kannst du in den Entitäten des Integrationsgeräts aktivieren. Home Assistant stellt Zeitstempel entsprechend deinen lokalen Einstellungen dar. Die konkreten Entitäts-IDs hängen von Sprache und vorhandenen Entitäten ab.

## Darstellung ohne YAML

1. Öffne dein Dashboard und wähle **Bearbeiten → Karte hinzufügen**.
2. Wähle die Karte **Messanzeige / Gauge** und den Frequenzsensor.
3. Setze zum Beispiel Minimum **49,8** und Maximum **50,2** Hz.
4. Passe Titel und Farben im visuellen Editor an.

Diese Skala ist eine Darstellungswahl, keine Bewertung von Netzstörungen. Für zeitliche Entwicklungen kannst du eine **Verlaufsdiagramm-Karte** hinzufügen. Dafür muss der Recorder aktiv sein und den Sensor erfassen. Eine eigene Frontend-Karte ist nicht erforderlich.

## Fehlerbehandlung

- Verbindungsfehler, HTTP-Fehler, ungültiges XML und fehlende Werte führen zu **nicht verfügbar**.
- HTTP-Timeout: zehn Sekunden; keine parallelen Abrufe.
- Antworten mit Messungen älter als `max(30 Sekunden, zweimal Abrufintervall)` werden verworfen. Zeitstempel mehr als 30 Sekunden in der Zukunft ebenfalls. Die Systemuhr sollte synchronisiert sein.
- Nach einer gültigen Antwort wird der Sensor wieder verfügbar. Beim Start wiederholt Home Assistant eine fehlgeschlagene Einrichtung automatisch.
- Bei langen Intervallen wird ein Ausfall erst beim nächsten Abruf erkannt.
- TLS-Zertifikate werden geprüft; die Firewall muss den ausgehenden Port 9080 erlauben.

Wenn die Integration nicht gefunden wird, prüfe den Installationspfad und starte Home Assistant vollständig neu. Bei Abrufproblemen prüfe die Erreichbarkeit der Quelle und die Home-Assistant-Protokolle.

## Datenquelle und Datenschutz

Direktabruf von [frequenz.xml](https://dat.netzfrequenzmessung.de:9080/frequenz.xml), ohne eigenes Zwischenbackend, Zugangsdaten oder Telemetrie der Integration. Der Anbieter sieht technisch deine öffentliche IP-Adresse. Seine Angaben zur Verarbeitung und Nutzung stehen in der [API-Beschreibung](https://netzfrequenzmessung.de/aktuelles.htm).

Das XML enthält `<f>` (Hertz) und `<z>` (ISO-8601-Messzeitpunkt mit Zeitzone). Home Assistant verwaltet die lokale Historie und Statistiken nach deiner Recorder-Konfiguration.

## Entwicklung

Config Flow und Options Flow ermöglichen die UI-Konfiguration. Ein gemeinsamer DataUpdateCoordinator versorgt alle Sensoren. Optionen laden den Eintrag neu. Nur ein Eintrag für die feste Datenquelle ist zulässig.

Tests benötigen Linux und Python 3.13 (wie in GitHub Actions):

```sh
python -m pip install -r requirements_test.txt
pytest -q
ruff check .
```

Die Tests simulieren Datenquelle und Fehlerfälle. GitHub Actions prüft zusätzlich hassfest und HACS-Kompatibilität. Ein vollständiger Installationstest in einer echten Home-Assistant-Instanz ist vor einer stabilen Veröffentlichung erforderlich.

Fehlerberichte mit Home-Assistant-Version, Integrationsversion und Fehlermeldung unter [Issues](https://github.com/Chlorex/Netzfrequenz/issues) einreichen.

## Lizenz

Der Integrationscode steht unter der MIT-Lizenz. Für die Messdaten gelten die Bedingungen des Quellenbetreibers.
