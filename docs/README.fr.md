# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · **Français** · [Deutsch](README.de.md) · [Русский](README.ru.md)

**Gardez votre Chrome. Un petit outil accélère le travail de vos agents IA.**

BloodTab est un serveur MCP pour Windows de 568,5 Kio écrit en [Blood](https://blood.so/) et C++. Une fois la connexion autorisée, chaque agent utilise vos sessions ouvertes dans ses propres onglets en arrière-plan. Aucun besoin de Node.js.

[![BloodTab · 5 tâches en vidéo](agents.webp)](agents.mp4?raw=1)

[5 tâches en vidéo · 0:28](agents.mp4?raw=1) · [8 tests détaillés](../bench/README.md#browser-tasks) · [Vidéo avec son · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## Comparaison avec Chrome DevTools MCP de Google

Chaque outil a réussi les 80 essais. Moyennes de 10 essais par tâche après le chargement initial des pages locales, hors inférence du modèle.

| Tâche | Chrome DevTools MCP | BloodTab | Gain |
|---|---:|---:|---:|
| Chercher un raccourci dans la documentation | 832,9 ms | 81,8 ms | **751,0 ms (90,2%)** |
| Filtrer et classer les tickets ouverts | 561,8 ms | 18,1 ms | **543,7 ms (96,8%)** |
| Additionner 12 dépenses sur 3 pages | 577,7 ms | 22,2 ms | **555,6 ms (96,2%)** |
| Comparer les tarifs de 3 onglets, frais inclus | 34,4 ms | 23,9 ms | **10,6 ms (30,7%)** |
| Attendre un rapport (délai de 600 ms) | 679,0 ms | 629,0 ms | **50,0 ms (7,4%)** |
| Vérifier le panier et les frais de port | 1202,9 ms | 20,9 ms | **1182,0 ms (98,3%)** |
| Extraire 9 liens parmi 60 entrées | 221,9 ms | 1,6 ms | **220,3 ms (99,3%)** |
| Activer le mode sombre et capturer un PNG | 571,7 ms | 97,4 ms | **474,3 ms (83,0%)** |

<details>
<summary>Autres tests · formulaires, tokens, mémoire, accès simultanés et TodoMVC</summary>

| Tâche | Chrome DevTools MCP | BloodTab | Gain |
|---|---:|---:|---:|
| Remplir et valider un formulaire en 10 étapes | 1,86 s | 0,28 s | **1,58 s (85,0%)** |
| Instantané de la page des commandes (tokens) | 11 024 | 5 834 | **5 190 (47,1%)** |
| Pic de mémoire avec 10 clients | 1395,5 MB | 34,3 MB | **1361,2 MB (97,5%)** |
| [1 000 commandes · 4 appels](../bench/README.md#from-25-to-1000-orders) | 1 052,0 ms | 449,7 ms | **602,3 ms (57,3%)** |
| [1 000 commandes · jetons de l’instantané](../bench/README.md#from-25-to-1000-orders) | 47 965 | 24 798 | **23 167 (48,3%)** |
| [10 clients simultanés · durée du lot](../bench/README.md#concurrent-clients) | 1 189,7 ms | 39,4 ms | **1 150,3 ms (96,7%)** |

Les deux outils ont réussi les 30 essais sur la même page de 250 commandes. Les temps indiqués sont des moyennes. La mémoire utilisée par Chrome est exclue.

Chaque outil a effectué 12 essais avec lecture de la page, capture PNG, clic sur la dernière ligne et lecture du numéro de commande. À pixels identiques, le PNG pesait **29,8 % de moins** et prenait **16,4 ms de plus** à produire. Sur 10 lots en parallèle, les 100 lectures par outil étaient correctes. Chez Google, 3 lots ont dépassé 2 s.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Gain |
|---|---:|---:|---:|
| 12 appels après chargement | 2,34 s | 0,27 s | **2,07 s (88,4%)** |
| Chargement + 12 appels | 2,65 s | 0,56 s | **2,09 s (78,9%)** |

Sur la démo Playwright, chaque outil a ajouté trois tâches, coché la troisième puis supprimé les tâches terminées. Les deux ont retrouvé les deux tâches restantes lors des 10 essais. Durées moyennes.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Méthode de test](../bench/README.md) · [Données brutes](../results/)

### Combien de confirmations pour cinq agents ? · v0.1.0

Lors du test, Chrome a demandé une confirmation avec BloodTab et cinq avec Google. Le délai de réponse est exclu. Le processus s’arrête après 10 s sans client. Chrome peut alors redemander l’accès.

## Démarrage rapide · Windows x64

Téléchargez, vérifiez et décompressez BloodTab dans PowerShell. Choisissez ensuite un mode de connexion dans la même fenêtre.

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

### Utiliser une session Chrome ouverte

Activez le débogage à distance dans `chrome://inspect/#remote-debugging`. Adaptez le chemin si nécessaire et autorisez la connexion dans Chrome.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>Utiliser un profil Chrome séparé</summary>

Lancez Chrome avec un profil dédié. Adaptez le chemin si nécessaire.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Redémarrez Codex. Les clients partagent les cookies et les sessions. Connectez uniquement des agents de confiance.

**Premier essai**

> Ouvre example.com en arrière-plan, lis le titre, fais une capture WebP et ferme uniquement cet onglet.

<details>
<summary>Téléchargement manuel · Autres clients MCP</summary>

[Télécharger pour Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## Outils

| MCP | Description |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | Ouvrir en arrière-plan, lister, sélectionner et fermer ses onglets par identifiant. Les autres onglets affichés avec `all: true` sont en lecture seule. |
| `navigate_page` · `wait_for` | Naviguer, revenir en arrière, actualiser ou attendre un texte dans le document principal. |
| `take_snapshot` · `take_screenshot` | Lire le texte et les identifiants. Capturer la zone visible en WebP, JPEG ou PNG. |
| `click` · `fill` · `press_key` | Cliquer ou remplir un champ avec l’UID du dernier instantané. Envoyer une touche ou un raccourci. |
| `evaluate_script` | Exécuter une fonction JavaScript sans argument et récupérer le résultat JSON. |

`new_page` et `navigate_page` attendent `DOMContentLoaded` par défaut. Pour attendre les images, utilisez `waitUntil: "load"`. Délai par défaut de 15 000 ms.

## Connexion

| Connexion | Description |
|---|---|
| `BLOODTAB_PORT` | Port local, 9222 par défaut. Gardez-le privé. |
| `BLOODTAB_ACTIVE_PORT` | Chemin du fichier de port de Chrome, prioritaire sur le numéro de port. |
| `BLOODTAB_GROUP` | Même groupe et même adresse pour partager la connexion. Les groupes partagent les données du profil. |

## Compilation

Blood 0.0.25, Visual Studio 2022 C++ Build Tools et Windows SDK sont requis. Depuis la racine du dépôt, exécutez la commande suivante.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [Licences tierces](../THIRD_PARTY.md)
