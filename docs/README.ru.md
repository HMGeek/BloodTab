# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Русский**

Несколько ИИ-агентов используют одно подключение к Chrome. Каждый управляет своими вкладками.

**[Скачать для Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [Методика](../bench/README.md) · [Исходные данные](../results/)

## Сравнение с Chrome DevTools MCP от Google

| Задача | Google | BloodTab | Экономия |
|---|---:|---:|---:|
| Заполнение и подтверждение формы за 10 шагов | 1,80 s | 0,26 s | **1,54 s (85,5%)** |
| Снимок страницы заказов (токены) | 11 024 | 5 834 | **5 190 (47,1%)** |
| Пиковая память при 10 клиентах | 1 397,3 MB | 34,5 MB | **1 362,8 MB (97,5%)** |

Оба инструмента успешно прошли все 30 запусков на одной странице с 250 заказами. Время усреднено. Память Chrome не учитывалась.

## Быстрый старт

Распакуйте архив в `C:\Tools\BloodTab`. В PowerShell запустите Chrome с отдельным профилем и добавьте BloodTab в Codex. При необходимости измените пути.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Перезапустите Codex. Клиенты используют общие cookie и сеансы входа. Подключайте только доверенных агентов.

<details>
<summary>Другие клиенты MCP</summary>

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

[MIT](../LICENSE) · [Сторонние лицензии](../THIRD_PARTY.md)
