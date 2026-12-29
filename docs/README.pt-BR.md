# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**Com o BloodTab, sua IA trabalha mais rápido no Google Chrome sem precisar trocar para o Blood Browser.**

BloodTab é um servidor MCP para macOS e Windows, escrito em [Blood](https://blood.so/) e C++. Com sua autorização, cada agente usa as sessões já abertas em suas próprias abas em segundo plano. Não exige Node.js.

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [Testes locais · v0.2.0](../results/compatibility-0.2.0.json)

[![BloodTab · Ver demonstração](agents.webp)](agents.mp4?raw=1)

[Ver demonstração · 0:20](agents.mp4?raw=1) · [4 tarefas em tempo real · 0:12](tasks.mp4?raw=1) · [8 testes detalhados](../bench/README.md#browser-tasks)

## Comparação com o Chrome DevTools MCP do Google

Nestas 6 das 8 tarefas, o BloodTab reduziu o tempo em pelo menos 80%. Médias de 10 rodadas por ferramenta após o carregamento das páginas locais, sem inferência do modelo.

| Tarefa | Chrome DevTools MCP | BloodTab | Economia |
|---|---:|---:|---:|
| Buscar um atalho na documentação | 832,9 ms | 81,8 ms | **751,0 ms (90,2%)** |
| Filtrar e ordenar chamados por votos | 561,8 ms | 18,1 ms | **543,7 ms (96,8%)** |
| Somar 12 despesas em 3 páginas | 577,7 ms | 22,2 ms | **555,6 ms (96,2%)** |
| Adicionar produtos e conferir o frete | 1202,9 ms | 20,9 ms | **1182,0 ms (98,3%)** |
| Extrair 9 links de 60 registros | 221,9 ms | 1,6 ms | **220,3 ms (99,3%)** |
| Ativar o modo escuro e capturar um PNG | 571,7 ms | 97,4 ms | **474,3 ms (83,0%)** |

<details>
<summary>Mais testes · formulários, tokens, memória, concorrência e TodoMVC</summary>

| Tarefa | Chrome DevTools MCP | BloodTab | Economia |
|---|---:|---:|---:|
| Preencher e confirmar um formulário em 10 etapas | 1,86 s | 0,28 s | **1,58 s (85,0%)** |
| Captura da página de pedidos (tokens) | 11.024 | 5.834 | **5.190 (47,1%)** |
| Pico de memória com 10 clientes | 1395,5 MB | 34,3 MB | **1361,2 MB (97,5%)** |
| [1.000 pedidos · 4 chamadas](../bench/README.md#from-25-to-1000-orders) | 1.052,0 ms | 449,7 ms | **602,3 ms (57,3%)** |
| [1.000 pedidos · tokens do snapshot](../bench/README.md#from-25-to-1000-orders) | 47.965 | 24.798 | **23.167 (48,3%)** |
| [10 clientes em paralelo · tempo por lote](../bench/README.md#concurrent-clients) | 1.189,7 ms | 39,4 ms | **1.150,3 ms (96,7%)** |

As duas ferramentas concluíram as 30 execuções na mesma página de teste com 250 pedidos. Os tempos são médias. O consumo de memória exclui o Chrome.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Economia |
|---|---:|---:|---:|
| 12 chamadas após a carga | 2,34 s | 0,27 s | **2,07 s (88,4%)** |
| Carga + 12 chamadas | 2,65 s | 0,56 s | **2,09 s (78,9%)** |

Na demonstração do Playwright, cada ferramenta adicionou três tarefas, concluiu a terceira e a removeu. Ambas leram corretamente as duas restantes nas 10 rodadas. A tabela mostra os tempos médios.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Metodologia](../bench/README.md) · [Dados brutos](../results/)

### Cinco clientes simultâneos · v0.1.0

Neste teste, o BloodTab pediu autorização uma vez e o Google cinco. O tempo de aprovação foi excluído. O processo termina cerca de 10 segundos após a última desconexão e pode pedir autorização de novo.

<a id="macos"></a>

## Primeiros passos · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · Assinatura ad hoc, sem notarização da Apple.

[macOS 15 & 26 · Chrome + Edge · 32 de 32 tarefas concluídas](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

Ative a depuração remota em `chrome://inspect/#remote-debugging`. Execute os comandos no Terminal, reinicie o Codex e autorize a conexão no Chrome.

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

## Primeiros passos · Windows x64

Baixe, verifique e extraia o BloodTab no PowerShell. Na mesma janela, escolha uma das conexões abaixo.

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

### Conectar ao Chrome já aberto

Ative a depuração remota em `chrome://inspect/#remote-debugging`. Ajuste o caminho se necessário e autorize a conexão no Chrome.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>Usar um perfil separado do Chrome</summary>

Use este comando para iniciar o Chrome com um perfil separado. Ajuste o caminho se necessário.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Reinicie o Codex. Os clientes compartilham cookies e sessões. Conecte apenas agentes de confiança.

**Exemplo**

> Abra example.com em segundo plano, leia o título, tire uma captura em WebP e feche apenas essa aba.

<details>
<summary>Download manual · Outros clientes MCP</summary>

[Baixar para Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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
| `navigate_page` · `wait_for` | Aguarde texto na página, em frames de mesma origem ou no Shadow DOM aberto. |
| `take_snapshot` · `take_screenshot` | Leia textos e IDs e capture a área visível em WebP, JPEG ou PNG. |
| `interactiveOnly` · `contains` · `clip` | Filtre controles e texto ou capture uma parte da área visível. |
| `click` · `fill` · `press_key` | Use o UID mais recente para preencher e clicar. Envie teclas ou atalhos. |
| `evaluate_script` | Execute uma função JavaScript sem argumentos e receba JSON. |
| `hover` · `scroll` · `batch` | Passe o mouse, role ou execute até 32 etapas. O primeiro erro interrompe o lote. |

`new_page` e `navigate_page` aguardam `DOMContentLoaded` por padrão. Para esperar as imagens, use `waitUntil: "load"`. O tempo limite padrão é de 15.000 ms.

## Conexão

| Conexão | Descrição |
|---|---|
| `BLOODTAB_PORT` | Porta local privada, padrão 9222. |
| `BLOODTAB_ACTIVE_PORT` | O caminho do arquivo do Chrome tem prioridade sobre a porta. |
| `BLOODTAB_GROUP` | Mesmo grupo e destino compartilham a conexão. Grupos distintos compartilham as sessões do perfil. |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. Usado quando não há arquivo de porta nem porta definida. `auto` exige um único perfil detectado. |

## Compilar

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · Requer Blood 0.0.25, Visual Studio 2022 C++ Build Tools e Windows SDK. Execute na raiz do repositório.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Licenças de terceiros](../THIRD_PARTY.md)
