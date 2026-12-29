# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · **Deutsch** · [Русский](README.ru.md)

**Mit BloodTab erledigt deine KI Aufgaben in Google Chrome schneller, ohne Wechsel zu Blood Browser.**

BloodTab ist ein MCP-Server für macOS und Windows, geschrieben in [Blood](https://blood.so/) und C++. Nach deiner Freigabe nutzen mehrere Agenten deine bestehenden Anmeldungen in eigenen Hintergrundtabs. Node.js ist nicht nötig.

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [Lokale Tests · v0.2.0](../results/compatibility-0.2.0.json)

[![BloodTab · Demo ansehen](agents.webp)](agents.mp4?raw=1)

[Demo ansehen · 0:20](agents.mp4?raw=1) · [4 Aufgaben in Echtzeit · 0:12](tasks.mp4?raw=1) · [Alle 8 Tests](../bench/README.md#browser-tasks)

## Vergleich mit Chrome DevTools MCP von Google

Bei diesen 6 von 8 Aufgaben sparte BloodTab mindestens 80 % der Zeit. Mittelwerte aus je 10 Läufen nach dem Laden der lokalen Seiten, ohne Modellinferenz.

| Aufgabe | Chrome DevTools MCP | BloodTab | Ersparnis |
|---|---:|---:|---:|
| Tastenkürzel in der Dokumentation finden | 832,9 ms | 81,8 ms | **751,0 ms (90,2%)** |
| Offene Tickets nach Stimmen sortieren | 561,8 ms | 18,1 ms | **543,7 ms (96,8%)** |
| 12 Belege auf 3 Seiten summieren | 577,7 ms | 22,2 ms | **555,6 ms (96,2%)** |
| Warenkorb und Versandkosten prüfen | 1202,9 ms | 20,9 ms | **1182,0 ms (98,3%)** |
| 9 Links aus 60 Einträgen extrahieren | 221,9 ms | 1,6 ms | **220,3 ms (99,3%)** |
| Dunkelmodus aktivieren und PNG aufnehmen | 571,7 ms | 97,4 ms | **474,3 ms (83,0%)** |

<details>
<summary>Weitere Tests · Formulare, Tokens, Speicher, Parallelbetrieb und TodoMVC</summary>

| Aufgabe | Chrome DevTools MCP | BloodTab | Ersparnis |
|---|---:|---:|---:|
| Formular in 10 Schritten ausfüllen und bestätigen | 1,86 s | 0,28 s | **1,58 s (85,0%)** |
| Momentaufnahme der Bestellseite (Token) | 11.024 | 5.834 | **5.190 (47,1%)** |
| Speicherspitze bei 10 Clients | 1395,5 MB | 34,3 MB | **1361,2 MB (97,5%)** |
| [1.000 Bestellungen · 4 Aufrufe](../bench/README.md#from-25-to-1000-orders) | 1.052,0 ms | 449,7 ms | **602,3 ms (57,3%)** |
| [1.000 Bestellungen · Snapshot in Token](../bench/README.md#from-25-to-1000-orders) | 47.965 | 24.798 | **23.167 (48,3%)** |
| [10 parallele Clients · Zeit pro Durchlauf](../bench/README.md#concurrent-clients) | 1.189,7 ms | 39,4 ms | **1.150,3 ms (96,7%)** |

Beide Werkzeuge haben alle 30 Durchläufe auf derselben Testseite mit 250 Bestellungen abgeschlossen. Die Zeiten sind Mittelwerte. Der Speicherbedarf von Chrome ist ausgenommen.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Ersparnis |
|---|---:|---:|---:|
| 12 Aufrufe nach dem Laden | 2,34 s | 0,27 s | **2,07 s (88,4%)** |
| Laden + 12 Aufrufe | 2,65 s | 0,56 s | **2,09 s (78,9%)** |

In der Playwright-Demo legten beide Tools drei Aufgaben an, markierten die dritte als erledigt und entfernten sie. In allen 10 Durchgängen lasen beide die zwei übrigen Aufgaben korrekt aus. Die Tabelle zeigt Mittelwerte.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Testverfahren](../bench/README.md) · [Rohdaten](../results/)

### Wie oft fragt Chrome bei fünf Agenten nach? · v0.1.0

Im Test fragte Chrome bei BloodTab einmal und bei Google fünfmal nach. Die Reaktionszeit zählt nicht mit. Nach 10 Sekunden ohne Clients endet der Prozess. Danach kann Chrome erneut fragen.

<a id="macos"></a>

## Schnellstart · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · Ad-hoc-Signatur, ohne Apple-Notarisierung.

[macOS 15 & 26 · Chrome + Edge · 32 von 32 Aufgaben erfolgreich](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

Aktiviere das Remote-Debugging unter `chrome://inspect/#remote-debugging`. Führe die Befehle im Terminal aus, starte Codex neu und erlaube die Verbindung in Chrome.

```bash
(
  set -eu
  dir="$HOME/.local/share/bloodtab/0.2.0"
  mkdir -p "$dir"
  cd "$dir"
  curl -fsSL "https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz" -o bloodtab.tar.gz
  echo "a056a2834377bc3d1734b3f19622cc8717aebb829fc911071065d2077c988eac  bloodtab.tar.gz" | shasum -a 256 -c -
  tar -xzf bloodtab.tar.gz
  codesign --verify --strict ./bloodtab
  codex mcp add bloodtab --env BLOODTAB_BROWSER=chrome -- "$dir/bloodtab" mcp
)
```

<a id="windows"></a>

## Schnellstart · Windows x64

Lade BloodTab in PowerShell herunter, prüfe und entpacke es. Wähle im selben Fenster eine der beiden Verbindungsarten.

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.2.0"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.2.0.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "01d6ee1f7ff0c4feb26bbd7874744cbe186c559aa5b7a51d93758f7463cf536a") { throw "SHA-256 mismatch" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
}
```

### Laufendes Chrome verwenden

Aktiviere Remote-Debugging unter `chrome://inspect/#remote-debugging`. Passe bei Bedarf den Pfad an und bestätige die Verbindungsanfrage in Chrome.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>Separates Chrome-Profil verwenden</summary>

Chrome mit eigenem Profil starten. Bei Bedarf den Pfad anpassen.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Starte Codex neu. Alle Clients teilen sich Cookies und Anmeldungen. Verbinde nur vertrauenswürdige Agenten.

**Ausprobieren**

> Öffne example.com im Hintergrund, lies die Überschrift, erstelle einen WebP-Screenshot und schließe nur diesen Tab.

<details>
<summary>Manueller Download · Weitere MCP-Clients</summary>

[Für Windows x64 herunterladen](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

```json
{
  "mcpServers": {
    "bloodtab": {
      "command": "C:\\Tools\\BloodTab\\bloodtab.exe",
      "args": ["mcp"],
      "env": { "BLOODTAB_PORT": "9222" }
    }
  }
}
```

</details>

## Werkzeuge

| MCP | Beschreibung |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | Eigene Tabs im Hintergrund öffnen, auflisten, auswählen und per ID schließen. Andere Tabs sind mit `all: true` nur lesbar. |
| `navigate_page` · `wait_for` | Auf Text in der Seite, in Frames derselben Herkunft oder im offenen Shadow DOM warten. |
| `take_snapshot` · `take_screenshot` | Text und Element-IDs lesen. Sichtbaren Bereich als WebP, JPEG oder PNG aufnehmen. |
| `interactiveOnly` · `contains` · `clip` | Bedienelemente und Text filtern oder einen sichtbaren Ausschnitt aufnehmen. |
| `click` · `fill` · `press_key` | Mit der UID aus dem letzten Snapshot klicken oder Felder ausfüllen. Tasten oder Tastenkürzel senden. |
| `evaluate_script` | Eine JavaScript-Funktion ohne Argumente ausführen und das Ergebnis als JSON lesen. |
| `hover` · `scroll` · `batch` | Mauszeiger bewegen, scrollen oder bis zu 32 Schritte ausführen. Beim ersten Fehler anhalten. |

`new_page` und `navigate_page` warten standardmäßig auf `DOMContentLoaded`. Mit `waitUntil: "load"` auch auf Bilder warten. Das Standardlimit beträgt 15.000 ms.

## Verbindung

| Verbindung | Beschreibung |
|---|---|
| `BLOODTAB_PORT` | Lokaler Port, standardmäßig 9222. Nicht öffentlich freigeben. |
| `BLOODTAB_ACTIVE_PORT` | Pfad zur Portdatei von Chrome. Hat Vorrang vor der Portnummer. |
| `BLOODTAB_GROUP` | Gleiche Gruppe und Adresse teilen eine Verbindung. Auch verschiedene Gruppen teilen Profildaten. |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. Gilt ohne Portdatei und Portnummer. `auto` setzt genau ein erkanntes Profil voraus. |

## Selbst kompilieren

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · Blood 0.0.25, Visual Studio 2022 C++ Build Tools und Windows SDK werden benötigt. Im Stammverzeichnis ausführen.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Lizenzen von Drittanbietern](../THIRD_PARTY.md)
