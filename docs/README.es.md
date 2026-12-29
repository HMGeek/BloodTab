# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
**Español** · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

Varios agentes de IA comparten una conexión a Chrome. Cada uno controla sus propias pestañas.

**[Descargar para Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [Metodología](../bench/README.md) · [Datos originales](../results/)

## Comparación con Chrome DevTools MCP de Google

| Tarea | Google | BloodTab | Ahorro |
|---|---:|---:|---:|
| Rellenar y confirmar un formulario en 10 pasos | 1,80 s | 0,26 s | **1,54 s (85,5%)** |
| Captura de la página de pedidos (tokens) | 11.024 | 5834 | **5190 (47,1%)** |
| Memoria máxima con 10 clientes | 1397,3 MB | 34,5 MB | **1362,8 MB (97,5%)** |

Ambas herramientas completaron las 30 pruebas en la misma página con 250 pedidos. Los tiempos son promedios. La memoria no incluye Chrome.

## Primeros pasos

Descomprime el archivo en `C:\Tools\BloodTab`. En PowerShell, inicia Chrome con un perfil separado y registra BloodTab en Codex. Ajusta las rutas si es necesario.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Reinicia Codex. Los clientes comparten cookies y sesiones. Conecta solo agentes de confianza.

<details>
<summary>Otros clientes MCP</summary>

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

[MIT](../LICENSE) · [Licencias de terceros](../THIRD_PARTY.md)
