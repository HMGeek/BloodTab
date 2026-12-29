# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**Vários agentes de IA compartilham uma conexão com o Chrome. Cada um controla suas próprias abas.**

Servidor MCP para Chrome no Windows, escrito em Blood e C++. Executável de 567 KiB sem Node.js.

![BloodTab · Comparação com o Chrome DevTools MCP do Google](bloodtab.webp)

[Vídeo com áudio · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## Comparação com o Chrome DevTools MCP do Google

| Tarefa | Google | BloodTab | Economia |
|---|---:|---:|---:|
| Preencher e confirmar um formulário em 10 etapas | 1,80 s | 0,26 s | **1,54 s (85,5%)** |
| Captura da página de pedidos (tokens) | 11.024 | 5.834 | **5.190 (47,1%)** |
| Pico de memória com 10 clientes | 1.397,3 MB | 34,5 MB | **1.362,8 MB (97,5%)** |

As duas ferramentas concluíram as 30 execuções na mesma página de teste com 250 pedidos. Os tempos são médias. O consumo de memória exclui o Chrome.

| [Ler 10 páginas de jogos do 4399](../bench/README.md#4399-live-pages) | Chrome DevTools MCP | BloodTab |
|---|---:|---:|
| Leituras concluídas | 100/100 | 98/100 |
| Tempo total | 87,27 s | 95,92 s |

10 rodadas pareadas com perfis separados do Chrome. O tempo total inclui a espera pela rede e as tentativas que falharam. Como o número de leituras bem-sucedidas difere, não calculamos o ganho percentual.

Chrome 159 · BloodTab 0.1.0 · Chrome DevTools MCP 1.15.0 · [Metodologia](../bench/README.md) · [Dados brutos](../results/)

### Cinco clientes simultâneos

Neste teste, o BloodTab pediu autorização uma vez e o Google cinco. O tempo de aprovação foi excluído. O processo termina cerca de 10 segundos após a última desconexão e pode pedir autorização de novo.

## Primeiros passos · Windows x64

Execute o bloco no PowerShell para baixar, verificar e extrair o BloodTab. Cadastre-o uma vez no Codex na mesma janela.

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.1.0"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.1.0.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "42cf081a2c3fe1f99c1af1b76db1eab9f498a6cec972e3ad9ccca6aa2ba0a081") { throw "SHA-256 mismatch" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
    codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
}
```

Use este comando para iniciar o Chrome com um perfil separado. Ajuste o caminho se necessário.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

Reinicie o Codex. Os clientes compartilham cookies e sessões. Conecte apenas agentes de confiança.

**Exemplo**

> Abra example.com em segundo plano, leia o título, tire uma captura em WebP e feche apenas essa aba.

<details>
<summary>Conectar ao Chrome já aberto</summary>

Ative a depuração remota em `chrome://inspect/#remote-debugging`. Em vez do cadastro padrão, use este comando com o caminho real do DevToolsActivePort e autorize no Chrome.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

</details>

<details>
<summary>Download manual · Outros clientes MCP</summary>

[Baixar para Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## Ferramentas

| MCP | Descrição |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | Abra em segundo plano, liste, selecione e feche suas abas. As demais ficam em modo de leitura com `all: true`. |
| `navigate_page` · `wait_for` | Navegue, volte, recarregue ou aguarde um texto no documento principal. |
| `take_snapshot` · `take_screenshot` | Leia textos e IDs e capture a área visível em WebP, JPEG ou PNG. |
| `click` · `fill` · `press_key` | Use o UID mais recente para preencher e clicar. Envie teclas ou atalhos. |
| `evaluate_script` | Execute uma função JavaScript sem argumentos e receba JSON. |

## Conexão

| Conexão | Descrição |
|---|---|
| `BLOODTAB_PORT` | Porta local privada, padrão 9222. |
| `BLOODTAB_ACTIVE_PORT` | O caminho do arquivo do Chrome tem prioridade sobre a porta. |
| `BLOODTAB_GROUP` | Mesmo grupo e destino compartilham a conexão. Grupos distintos compartilham as sessões do perfil. |

## Compilar

Requer Blood 0.0.25, Visual Studio 2022 C++ Build Tools e Windows SDK. Execute na raiz do repositório.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Licenças de terceiros](../THIRD_PARTY.md)
