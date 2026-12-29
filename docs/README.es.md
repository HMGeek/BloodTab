# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
**Español** · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**Acelera las tareas de tu agente de IA en Google Chrome con BloodTab sin cambiar a Blood Browser.**

BloodTab es un servidor MCP para macOS y Windows escrito en [Blood](https://blood.so/) y C++. Una vez que autorizas la conexión, los agentes pueden usar tus sesiones abiertas en sus propias pestañas en segundo plano. No requiere Node.js.

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [Pruebas locales · v0.2.0](../results/compatibility-0.2.0.json)

[![BloodTab · Ver la demo](agents.webp)](agents.mp4?raw=1)

[Ver la demo · 0:20](agents.mp4?raw=1) · [4 tareas a velocidad real · 0:12](tasks.mp4?raw=1) · [8 pruebas en detalle](../bench/README.md#browser-tasks)

## Comparación con Chrome DevTools MCP de Google

BloodTab ahorró al menos un 80 % de tiempo en estas 6 de 8 tareas. Media de 10 ejecuciones por herramienta tras cargar las páginas locales, sin inferencia del modelo.

| Tarea | Chrome DevTools MCP | BloodTab | Ahorro |
|---|---:|---:|---:|
| Buscar un atajo en la documentación | 832,9 ms | 81,8 ms | **751,0 ms (90,2%)** |
| Filtrar y ordenar incidencias por votos | 561,8 ms | 18,1 ms | **543,7 ms (96,8%)** |
| Sumar 12 gastos en 3 páginas | 577,7 ms | 22,2 ms | **555,6 ms (96,2%)** |
| Añadir productos y comprobar el envío | 1202,9 ms | 20,9 ms | **1182,0 ms (98,3%)** |
| Extraer 9 enlaces de 60 entradas | 221,9 ms | 1,6 ms | **220,3 ms (99,3%)** |
| Activar el modo oscuro y guardar una captura PNG | 571,7 ms | 97,4 ms | **474,3 ms (83,0%)** |

<details>
<summary>Más pruebas · formularios, tokens, memoria, concurrencia y TodoMVC</summary>

| Tarea | Chrome DevTools MCP | BloodTab | Ahorro |
|---|---:|---:|---:|
| Rellenar y confirmar un formulario en 10 pasos | 1,86 s | 0,28 s | **1,58 s (85,0%)** |
| Captura de la página de pedidos (tokens) | 11.024 | 5834 | **5190 (47,1%)** |
| Memoria máxima con 10 clientes | 1395,5 MB | 34,3 MB | **1361,2 MB (97,5%)** |
| [1.000 pedidos · 4 llamadas](../bench/README.md#from-25-to-1000-orders) | 1.052,0 ms | 449,7 ms | **602,3 ms (57,3%)** |
| [1.000 pedidos · tokens de la instantánea](../bench/README.md#from-25-to-1000-orders) | 47.965 | 24.798 | **23.167 (48,3%)** |
| [10 clientes en paralelo · tiempo por lote](../bench/README.md#concurrent-clients) | 1.189,7 ms | 39,4 ms | **1.150,3 ms (96,7%)** |

Ambas herramientas completaron las 30 pruebas en la misma página con 250 pedidos. Los tiempos son promedios. La memoria no incluye Chrome.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Ahorro |
|---|---:|---:|---:|
| 12 llamadas tras la carga | 2,34 s | 0,27 s | **2,07 s (88,4%)** |
| Carga + 12 llamadas | 2,65 s | 0,56 s | **2,09 s (78,9%)** |

En la demo de Playwright, cada herramienta añadió tres tareas, completó la tercera y la eliminó. Ambas leyeron correctamente las dos restantes en las 10 rondas. Se muestran los tiempos medios.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Metodología](../bench/README.md) · [Datos originales](../results/)

### Cinco clientes simultáneos · v0.1.0

En esta prueba BloodTab pidió permiso una vez y Google cinco. El tiempo de autorización se excluyó. El proceso termina unos 10 segundos después de la última desconexión y puede volver a pedir permiso.

<a id="macos"></a>

## Primeros pasos · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · Firma ad hoc, sin notarización de Apple.

[macOS 15 & 26 · Chrome + Edge · 32 de 32 tareas correctas](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

Activa la depuración remota en `chrome://inspect/#remote-debugging`. Ejecuta los comandos en Terminal, reinicia Codex y autoriza la conexión en Chrome.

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

## Primeros pasos · Windows x64

Descarga, verifica y descomprime BloodTab en PowerShell. Elige una de las dos conexiones en la misma ventana.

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

### Conectar un Chrome abierto

Activa la depuración remota en `chrome://inspect/#remote-debugging`. Ajusta la ruta si es necesario y acepta la solicitud de Chrome al conectar.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>Usar un perfil de Chrome independiente</summary>

Ejecuta este comando para iniciar Chrome con un perfil separado. Ajusta la ruta si hace falta.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Reinicia Codex. Los clientes comparten cookies y sesiones. Conecta solo agentes de confianza.

**Ejemplo**

> Abre example.com en segundo plano, lee el título, toma una captura WebP y cierra solo esa pestaña.

<details>
<summary>Descarga manual · Otros clientes MCP</summary>

[Descargar para Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## Herramientas

| MCP | Descripción |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | Abre en segundo plano, lista, selecciona y cierra tus pestañas. Las demás son de solo lectura con `all: true`. |
| `navigate_page` · `wait_for` | Espera texto en la página, en marcos del mismo origen o en Shadow DOM abierto. |
| `take_snapshot` · `take_screenshot` | Lee texto e identificadores y captura la zona visible en WebP, JPEG o PNG. |
| `interactiveOnly` · `contains` · `clip` | Filtra controles y texto o captura parte del área visible. |
| `click` · `fill` · `press_key` | Usa el UID más reciente para escribir o hacer clic. Envía teclas o atajos. |
| `evaluate_script` | Ejecuta una función JavaScript sin argumentos y devuelve JSON. |
| `hover` · `scroll` · `batch` | Pasa el cursor, desplázate o ejecuta hasta 32 pasos. El primer error detiene la serie. |

`new_page` y `navigate_page` esperan `DOMContentLoaded` por defecto. Para esperar imágenes, usa `waitUntil: "load"`. El límite de espera es de 15 000 ms por defecto.

## Conexión

| Conexión | Descripción |
|---|---|
| `BLOODTAB_PORT` | Puerto local privado, 9222 de forma predeterminada. |
| `BLOODTAB_ACTIVE_PORT` | La ruta al archivo de Chrome tiene prioridad sobre el puerto. |
| `BLOODTAB_GROUP` | Un grupo y destino comunes comparten conexión. Los grupos distintos comparten las sesiones del perfil. |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. Se usa si no se indica archivo ni puerto. `auto` requiere un único perfil detectado. |

## Compilar

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · Requiere Blood 0.0.25, Visual Studio 2022 C++ Build Tools y Windows SDK. Ejecuta desde la raíz del repositorio.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Licencias de terceros](../THIRD_PARTY.md)
