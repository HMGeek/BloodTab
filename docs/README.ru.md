# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Русский**

**Ускорьте работу ИИ в Google Chrome с помощью BloodTab без перехода на Blood Browser.**

BloodTab — MCP-сервер для macOS и Windows, написанный на [Blood](https://blood.so/) и C++. С вашего разрешения агенты используют текущие сеансы входа и работают каждый в своих фоновых вкладках. Node.js не нужен.

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [Локальные тесты · v0.2.0](../results/compatibility-0.2.0.json)

[![BloodTab · Смотреть демо](agents.webp)](agents.mp4?raw=1)

[Смотреть демо · 0:20](agents.mp4?raw=1) · [4 задачи в реальном времени · 0:12](tasks.mp4?raw=1) · [Все 8 тестов](../bench/README.md#browser-tasks)

## Сравнение с Chrome DevTools MCP от Google

В этих 6 из 8 задач BloodTab сократил время минимум на 80%. Указано среднее за 10 запусков каждого инструмента после загрузки локальных страниц, без учёта времени работы модели.

| Задача | Chrome DevTools MCP | BloodTab | Экономия |
|---|---:|---:|---:|
| Найти сочетание клавиш в документации | 832,9 мс | 81,8 мс | **751,0 мс (90,2%)** |
| Отсортировать открытые задачи по голосам | 561,8 мс | 18,1 мс | **543,7 мс (96,8%)** |
| Сложить 12 сумм на 3 страницах | 577,7 мс | 22,2 мс | **555,6 мс (96,2%)** |
| Добавить товары и проверить доставку | 1202,9 мс | 20,9 мс | **1182,0 мс (98,3%)** |
| Извлечь 9 ссылок из 60 записей | 221,9 мс | 1,6 мс | **220,3 мс (99,3%)** |
| Включить тёмную тему и сделать снимок PNG | 571,7 мс | 97,4 мс | **474,3 мс (83,0%)** |

<details>
<summary>Другие тесты · формы, токены, память, параллельные задачи и TodoMVC</summary>

| Задача | Chrome DevTools MCP | BloodTab | Экономия |
|---|---:|---:|---:|
| Заполнение и подтверждение формы за 10 шагов | 1,86 s | 0,28 s | **1,58 s (85,0%)** |
| Снимок страницы заказов (токены) | 11 024 | 5 834 | **5 190 (47,1%)** |
| Пиковая память при 10 клиентах | 1395,5 MB | 34,3 MB | **1361,2 MB (97,5%)** |
| [1 000 заказов · 4 вызова](../bench/README.md#from-25-to-1000-orders) | 1 052,0 мс | 449,7 мс | **602,3 мс (57,3%)** |
| [1 000 заказов · токены снимка](../bench/README.md#from-25-to-1000-orders) | 47 965 | 24 798 | **23 167 (48,3%)** |
| [10 клиентов одновременно · время на группу](../bench/README.md#concurrent-clients) | 1 189,7 мс | 39,4 мс | **1 150,3 мс (96,7%)** |

Оба инструмента успешно прошли все 30 запусков на одной странице с 250 заказами. Время усреднено. Память Chrome не учитывалась.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Экономия |
|---|---:|---:|---:|
| 12 вызовов после загрузки | 2,34 s | 0,27 s | **2,07 s (88,4%)** |
| Загрузка + 12 вызовов | 2,65 s | 0,56 s | **2,09 s (78,9%)** |

На демостранице Playwright каждый инструмент добавил три задачи, отметил третью как выполненную и удалил её. Оба верно прочитали две оставшиеся задачи во всех 10 раундах. В таблице указано среднее время.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Методика](../bench/README.md) · [Исходные данные](../results/)

### Сколько запросов покажет Chrome для пяти агентов? · v0.1.0

В тесте Chrome запросил разрешение один раз с BloodTab и пять раз с Google. Время ответа пользователя не учитывалось. Через 10 секунд без клиентов процесс завершается. Chrome может снова запросить доступ.

<a id="macos"></a>

## Быстрый старт · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · Локальная подпись без нотариального заверения Apple.

[macOS 15 & 26 · Chrome + Edge · 32 из 32 заданий выполнены](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

Включите удалённую отладку на `chrome://inspect/#remote-debugging`. Выполните команды в Терминале, перезапустите Codex и разрешите подключение в Chrome.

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

## Быстрый старт · Windows x64

Скачайте, проверьте и распакуйте BloodTab в PowerShell. В том же окне выберите один из двух способов подключения.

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

### Подключиться к открытому Chrome

Включите удалённую отладку на странице `chrome://inspect/#remote-debugging`. При необходимости измените путь и разрешите подключение в Chrome.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>Использовать отдельный профиль Chrome</summary>

Запустите Chrome с отдельным профилем. При необходимости измените путь.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Перезапустите Codex. Клиенты используют общие cookie и сеансы входа. Подключайте только доверенных агентов.

**Попробуйте**

> Открой example.com в фоновой вкладке, прочитай заголовок, сделай снимок в WebP и закрой только эту вкладку.

<details>
<summary>Скачать вручную · Другие клиенты MCP</summary>

[Скачать для Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## Инструменты

| MCP | Описание |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | Открыть вкладку в фоне, вывести список своих вкладок, выбрать или закрыть по ID. Чужие вкладки с `all: true` доступны только для чтения. |
| `navigate_page` · `wait_for` | Ждать текст на странице, во фреймах того же источника или в открытом Shadow DOM. |
| `take_snapshot` · `take_screenshot` | Получить текст и ID элементов. Снять видимую область в WebP, JPEG или PNG. |
| `interactiveOnly` · `contains` · `clip` | Отфильтровать элементы и текст или снять часть видимой области. |
| `click` · `fill` · `press_key` | Нажать на элемент или заполнить поле по UID из последнего снимка. Отправить клавишу или сочетание клавиш. |
| `evaluate_script` | Выполнить функцию JavaScript без аргументов и получить результат в JSON. |
| `hover` · `scroll` · `batch` | Навести курсор, прокрутить страницу или выполнить до 32 шагов. При ошибке выполнение останавливается. |

`new_page` и `navigate_page` по умолчанию ждут `DOMContentLoaded`. Для загрузки изображений укажите `waitUntil: "load"`. Время ожидания по умолчанию — 15 000 мс.

## Подключение

| Подключение | Описание |
|---|---|
| `BLOODTAB_PORT` | Локальный порт, по умолчанию 9222. Не открывайте доступ извне. |
| `BLOODTAB_ACTIVE_PORT` | Путь к файлу порта Chrome. Имеет приоритет над номером порта. |
| `BLOODTAB_GROUP` | Для общей связи нужны одинаковые группа и адрес. Данные профиля общие и для разных групп. |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. Применяется, если не заданы файл порта и номер порта. `auto` требует ровно один обнаруженный профиль. |

## Сборка из исходников

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · Нужны Blood 0.0.25, Visual Studio 2022 C++ Build Tools и Windows SDK. Выполните в корне репозитория.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Сторонние лицензии](../THIRD_PARTY.md)
