# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · **Deutsch** · [Русский](README.ru.md)

Mehrere KI-Agenten teilen sich eine Verbindung zu Chrome. Jeder Agent steuert seine eigenen Tabs.

**[Für Windows x64 herunterladen](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [Testverfahren](../bench/README.md) · [Rohdaten](../results/)

## Vergleich mit Chrome DevTools MCP von Google

| Aufgabe | Google | BloodTab | Ersparnis |
|---|---:|---:|---:|
| Formular in 10 Schritten ausfüllen und bestätigen | 1,80 s | 0,26 s | **1,54 s (85,5%)** |
| Momentaufnahme der Bestellseite (Token) | 11.024 | 5.834 | **5.190 (47,1%)** |
| Speicherspitze bei 10 Clients | 1.397,3 MB | 34,5 MB | **1.362,8 MB (97,5%)** |

Beide Werkzeuge haben alle 30 Durchläufe auf derselben Testseite mit 250 Bestellungen abgeschlossen. Die Zeiten sind Mittelwerte. Der Speicherbedarf von Chrome ist ausgenommen.

## Schnellstart

Entpacke die ZIP-Datei nach `C:\Tools\BloodTab`. Starte Chrome in PowerShell mit einem eigenen Profil und registriere BloodTab in Codex. Passe die Pfade bei Bedarf an.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Starte Codex neu. Alle Clients teilen sich Cookies und Anmeldungen. Verbinde nur vertrauenswürdige Agenten.

<details>
<summary>Weitere MCP-Clients</summary>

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

[MIT](../LICENSE) · [Lizenzen von Drittanbietern](../THIRD_PARTY.md)
