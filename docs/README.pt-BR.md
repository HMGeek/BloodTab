# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

Vários agentes de IA compartilham uma conexão com o Chrome. Cada um controla suas próprias abas.

**[Baixar para Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [Metodologia](../bench/README.md) · [Dados brutos](../results/)

## Comparação com o Chrome DevTools MCP do Google

| Tarefa | Google | BloodTab | Economia |
|---|---:|---:|---:|
| Preencher e confirmar um formulário em 10 etapas | 1,80 s | 0,26 s | **1,54 s (85,5%)** |
| Captura da página de pedidos (tokens) | 11.024 | 5.834 | **5.190 (47,1%)** |
| Pico de memória com 10 clientes | 1.397,3 MB | 34,5 MB | **1.362,8 MB (97,5%)** |

As duas ferramentas concluíram as 30 execuções na mesma página de teste com 250 pedidos. Os tempos são médias. O consumo de memória exclui o Chrome.

## Primeiros passos

Extraia o arquivo em `C:\Tools\BloodTab`. No PowerShell, inicie o Chrome com um perfil separado e registre o BloodTab no Codex. Ajuste os caminhos conforme necessário.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Reinicie o Codex. Os clientes compartilham cookies e sessões. Conecte apenas agentes de confiança.

<details>
<summary>Outros clientes MCP</summary>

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

[MIT](../LICENSE) · [Licenças de terceiros](../THIRD_PARTY.md)
