# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · **Français** · [Deutsch](README.de.md) · [Русский](README.ru.md)

Plusieurs agents IA partagent une connexion à Chrome. Chacun contrôle ses propres onglets.

**[Télécharger pour Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [Méthode de test](../bench/README.md) · [Données brutes](../results/)

## Comparaison avec Chrome DevTools MCP de Google

| Tâche | Google | BloodTab | Gain |
|---|---:|---:|---:|
| Remplir et valider un formulaire en 10 étapes | 1,80 s | 0,26 s | **1,54 s (85,5%)** |
| Instantané de la page des commandes (tokens) | 11 024 | 5 834 | **5 190 (47,1%)** |
| Pic de mémoire avec 10 clients | 1 397,3 MB | 34,5 MB | **1 362,8 MB (97,5%)** |

Les deux outils ont réussi les 30 essais sur la même page de 250 commandes. Les temps indiqués sont des moyennes. La mémoire utilisée par Chrome est exclue.

## Démarrage rapide

Décompressez le fichier dans `C:\Tools\BloodTab`. Dans PowerShell, lancez Chrome avec un profil distinct et ajoutez BloodTab à Codex. Adaptez les chemins si nécessaire.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Redémarrez Codex. Les clients partagent les cookies et les sessions. Connectez uniquement des agents de confiance.

<details>
<summary>Autres clients MCP</summary>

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

[MIT](../LICENSE) · [Licences tierces](../THIRD_PARTY.md)
