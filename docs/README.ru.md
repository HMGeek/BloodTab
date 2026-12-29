# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Русский**

**Оставайтесь в привычном Chrome. Небольшой инструмент ускорит работу ИИ в браузере.**

BloodTab — MCP-сервер для Windows размером 568,5 КиБ, написанный на [Blood](https://blood.so/) и C++. С вашего разрешения агенты используют текущие сеансы входа и работают каждый в своих фоновых вкладках. Node.js не нужен.

[![BloodTab · 5 задач на видео](agents.webp)](agents.mp4?raw=1)

[5 задач на видео · 0:28](agents.mp4?raw=1) · [Все 8 тестов](../bench/README.md#browser-tasks) · [Видео со звуком · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## Сравнение с Chrome DevTools MCP от Google

Оба инструмента верно выполнили все 80 заданий. Среднее за 10 запусков после загрузки локальной страницы, без учёта времени работы модели.

| Задача | Chrome DevTools MCP | BloodTab | Экономия |
|---|---:|---:|---:|
| Найти сочетание клавиш в документации | 832,9 мс | 81,8 мс | **751,0 мс (90,2%)** |
| Отсортировать открытые задачи по голосам | 561,8 мс | 18,1 мс | **543,7 мс (96,8%)** |
| Сложить 12 сумм на 3 страницах | 577,7 мс | 22,2 мс | **555,6 мс (96,2%)** |
| Сравнить цены с комиссией в 3 вкладках | 34,4 мс | 23,9 мс | **10,6 мс (30,7%)** |
| Дождаться отчёта (задержка 600 мс) | 679,0 мс | 629,0 мс | **50,0 мс (7,4%)** |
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

В каждом из 12 запусков инструменты получали снимок страницы и PNG, нажимали кнопку в последней строке и считывали номер заказа. При одинаковых пикселях PNG оказался **на 29,8% меньше**, а снимок занял **на 16,4 мс больше**. В 10 сериях каждый инструмент верно считал все 100 значений. У Google 3 серии заняли более 2 с.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Экономия |
|---|---:|---:|---:|
| 12 вызовов после загрузки | 2,34 s | 0,27 s | **2,07 s (88,4%)** |
| Загрузка + 12 вызовов | 2,65 s | 0,56 s | **2,09 s (78,9%)** |

На демостранице Playwright каждый инструмент добавил три задачи, отметил третью как выполненную и удалил её. Оба верно прочитали две оставшиеся задачи во всех 10 раундах. В таблице указано среднее время.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Методика](../bench/README.md) · [Исходные данные](../results/)

### Сколько запросов покажет Chrome для пяти агентов? · v0.1.0

В тесте Chrome запросил разрешение один раз с BloodTab и пять раз с Google. Время ответа пользователя не учитывалось. Через 10 секунд без клиентов процесс завершается. Chrome может снова запросить доступ.

## Быстрый старт · Windows x64

Скачайте, проверьте и распакуйте BloodTab в PowerShell. В том же окне выберите один из двух способов подключения.

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.1.1"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.1.1.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "eae85d263aea33f86e5034b6ad32814fe74f56cfdacc550a1c65992e21bccb49") { throw "SHA-256 mismatch" }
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

[Скачать для Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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
| `navigate_page` · `wait_for` | Перейти по адресу, вернуться назад, обновить страницу или дождаться текста в основном документе. |
| `take_snapshot` · `take_screenshot` | Получить текст и ID элементов. Снять видимую область в WebP, JPEG или PNG. |
| `click` · `fill` · `press_key` | Нажать на элемент или заполнить поле по UID из последнего снимка. Отправить клавишу или сочетание клавиш. |
| `evaluate_script` | Выполнить функцию JavaScript без аргументов и получить результат в JSON. |

`new_page` и `navigate_page` по умолчанию ждут `DOMContentLoaded`. Для загрузки изображений укажите `waitUntil: "load"`. Время ожидания по умолчанию — 15 000 мс.

## Подключение

| Подключение | Описание |
|---|---|
| `BLOODTAB_PORT` | Локальный порт, по умолчанию 9222. Не открывайте доступ извне. |
| `BLOODTAB_ACTIVE_PORT` | Путь к файлу порта Chrome. Имеет приоритет над номером порта. |
| `BLOODTAB_GROUP` | Для общей связи нужны одинаковые группа и адрес. Данные профиля общие и для разных групп. |

## Сборка из исходников

Нужны Blood 0.0.25, Visual Studio 2022 C++ Build Tools и Windows SDK. Выполните в корне репозитория.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Сторонние лицензии](../THIRD_PARTY.md)
