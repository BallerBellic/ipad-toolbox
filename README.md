# iPad 16 • Toolbox

Unabhängige JSON-Quelle für TrollApps und Feather. Die URLs verweisen auf die Downloads der Projekte. In diesem Repository liegen weder Apps noch Zertifikate. Die Bildsymbole zeigen Projektkonten, bei Filza ein Platzhalterbild.

## Medien

| Anwendung | Installation | Einsatz auf dem iPad |
| --- | --- | --- |
| **TrollSpeed** | [TrollApps-Quelle](https://raw.githubusercontent.com/BallerBellic/ipad-toolbox/main/source.json) · [Releases](https://github.com/Lessica/TrollSpeed/releases) | Im Katalog nach TrollSpeed suchen. Die Standardversion zeigt den Netzwerkdurchsatz an. |
| **Jellyfin Mobile** | [App Store](https://apps.apple.com/de/app/jellyfin-mobile/id1480192618) · [Server](https://jellyfin.org/downloads/) | Ab iPadOS 12.4. Nach der Installation mit der Adresse des eigenen Jellyfin-Servers verbinden. |
| **VidHub** | [App Store](https://apps.apple.com/de/app/vidhub/id6761185000) | Ab iPadOS 16.0. Lokale Dateien oder NAS-Freigaben wiedergeben. Einige Funktionen erfordern Pro. |
| **Dispatcharr** | [Server einrichten](https://github.com/Dispatcharr/Dispatcharr#readme) | Auf PC oder NAS betreiben. Im iPad-Browser verwalten und die Senderliste im IPTV-Player öffnen. |

Die drei externen Ziele stehen auch unter `news` in der JSON-Datei. Wenn dein Client nur installierbare Apps zeigt, öffne die Links in dieser Tabelle. Die Mindestversionen beziehen sich auf die App-Store-Angaben vom 27.12.2026.

## Als Quelle verwenden

Nach dem ersten erfolgreichen Actions-Lauf die Datei **source.json** auf GitHub öffnen, **Raw** wählen und die HTTPS-Adresse in TrollApps oder Feather unter **Sources → +** einfügen. Die Vorschauseite von GitHub ist keine JSON-Quelle. Vor jeder Installation Herkunft und benötigte Rechte prüfen. Updates im Katalog installieren sich nicht automatisch auf dem Gerät.

## Veröffentlichen und aktualisieren

Alle Dateien inklusive .github/workflows/update.yml im Hauptverzeichnis eines öffentlichen GitHub-Repositories auf main ablegen. Dann unter Actions die erste Ausführung prüfen. Falls nötig „Katalog aktualisieren → Run workflow“ starten. Für den Bot ist Schreibrecht auf die Inhalte erforderlich. Der Zeitplan ist täglich 04:21 UTC. Bei öffentlichen Repositories kann GitHub Zeitpläne nach längerer Inaktivität deaktivieren.

Der mitgelieferte Startstand enthält vorläufige Kennungen, gerundete Größen und bei Filza 0 als unbekannte Größe. Erst nach einem erfolgreichen Online-Lauf die Raw-URL abonnieren. Der erste Lauf liest die tatsächlichen Kennungen, Mindestversionen (sofern angegeben), Größen und SHA-256-Werte aus den Downloads. Pakete werden temporär geladen und nicht ausgeführt. Die Prüfsumme allein bestätigt keine Sicherheit. Bei fehlenden Angaben zur Mindestversion bleibt die Kompatibilität offen. Keine Garantie für Gerätefunktion, .tipa-Unterstützung oder Update-Erkennung im jeweiligen Client.

## Pflege

- Nightjar berücksichtigt nur iOS arm64 und sucht bei fehlenden Paketen in älteren Releases. YTKACE berücksichtigt nur den ausdrücklich für iOS 16 angebotenen Build. Bei gleicher App-ID vorab Daten der bestehenden App sichern.
- Nuvio + IPTV berücksichtigt auch Vorabversionen des iOS-Forks. TrollSpeed nutzt die Standardvariante. Filza ist auf die offizielle Beta 5.0.1-b8 von [TIGI](https://www.tigisoftware.com/default/?p=439) festgelegt und wird manuell aktualisiert.
- [TrollPad 1.3](https://github.com/khanhduytran0/TrollPad/releases/tag/1.3) bietet nur DEB-Dateien für Jailbreaks und fehlt bewusst. Keine DEB-Datei in IPA umbenennen.
- Bei Abruffehlern bleibt die letzte geprüfte Version erhalten. Noch ungeprüfte Einträge werden ausgelassen. Warnungen im Actions-Protokoll prüfen. Die Suche umfasst die 50 jüngsten GitHub-Releases pro Projekt.
- Lokaler Test im Projektordner mit Python ab 3.9 und Internetzugang per `python3 -m unittest -v` und `python3 build.py`. Der erste Online-Lauf lädt mehrere hundert MB. `apps.psv` enthält pro Zeile Name, Projekt, Dateimuster, Start-Tag, Datei, Datum, ungefähre MiB, vorläufige Bundle-ID und Beschreibung, durch | getrennt.
