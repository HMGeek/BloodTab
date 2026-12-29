# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어**<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**Blood Browser로 바꿀 필요 없이 Google Chrome에서 BloodTab으로 AI 작업 속도를 높이세요.**

BloodTab은 [Blood](https://blood.so/)와 C++로 만든 macOS 및 Windows용 MCP 서버입니다. 연결을 허용하면 여러 AI가 기존 로그인 상태를 공유하며 각자의 백그라운드 탭에서 작업합니다. Node.js는 필요 없습니다.

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [실행 결과 · v0.2.0](../results/compatibility-0.2.0.json)

[![BloodTab · 소개 영상](agents.webp)](agents.mp4?raw=1)

[소개 영상 · 0:20](agents.mp4?raw=1) · [4가지 작업 실시간 비교 · 0:12](tasks.mp4?raw=1) · [8개 작업 측정 결과](../bench/README.md#browser-tasks)

## Google 공식 Chrome DevTools MCP와 비교

8개 작업 중 BloodTab으로 평균 시간이 80% 이상 줄어든 6개 작업입니다. 로컬 페이지를 불러온 후 도구별로 10회 측정했으며 AI 추론 시간은 제외했습니다.

| 측정 항목 | Chrome DevTools MCP | BloodTab | 절감량 |
|---|---:|---:|---:|
| 문서에서 단축키 검색 | 832.9 ms | 81.8 ms | **751.0 ms (90.2%)** |
| 미해결 이슈를 투표순으로 정렬 | 561.8 ms | 18.1 ms | **543.7 ms (96.8%)** |
| 3페이지의 비용 12건 합산 | 577.7 ms | 22.2 ms | **555.6 ms (96.2%)** |
| 상품을 담고 배송비와 총액 확인 | 1202.9 ms | 20.9 ms | **1182.0 ms (98.3%)** |
| 60개 항목에서 링크 9개 추출 | 221.9 ms | 1.6 ms | **220.3 ms (99.3%)** |
| 다크 모드로 전환하고 PNG 캡처 | 571.7 ms | 97.4 ms | **474.3 ms (83.0%)** |

<details>
<summary>추가 테스트 · 양식, 토큰, 메모리, 동시 실행, TodoMVC</summary>

| 측정 항목 | Chrome DevTools MCP | BloodTab | 절감량 |
|---|---:|---:|---:|
| 양식 입력부터 결과 확인까지 10단계 | 1.86 s | 0.28 s | **1.58 s (85.0%)** |
| 주문 페이지 스냅샷 토큰 수 | 11,024 | 5,834 | **5,190 (47.1%)** |
| 클라이언트 10개 연결 시 최대 메모리 | 1395.5 MB | 34.3 MB | **1361.2 MB (97.5%)** |
| [주문 1,000건 · 도구 호출 4회 합계](../bench/README.md#from-25-to-1000-orders) | 1,052.0 ms | 449.7 ms | **602.3 ms (57.3%)** |
| [주문 1,000건 · 스냅샷 토큰 수](../bench/README.md#from-25-to-1000-orders) | 47,965 | 24,798 | **23,167 (48.3%)** |
| [클라이언트 10개 동시 실행 · 배치당 시간](../bench/README.md#concurrent-clients) | 1,189.7 ms | 39.4 ms | **1,150.3 ms (96.7%)** |

주문 250건이 있는 동일한 테스트 페이지에서 두 도구 모두 30회 전부 성공했습니다. 시간은 평균값이며 메모리 사용량에서 Chrome은 제외했습니다.

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | 절감량 |
|---|---:|---:|---:|
| 로드 후 12단계 | 2.34 s | 0.27 s | **2.07 s (88.4%)** |
| 로드 포함 12단계 | 2.65 s | 0.56 s | **2.09 s (78.9%)** |

Playwright 데모에서 할 일 3개를 추가한 뒤 세 번째를 완료하고 삭제했습니다. 두 도구 모두 10회 내내 남은 2개를 정확히 읽었습니다. 표는 평균 시간입니다.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [측정 방법](../bench/README.md) · [원본 데이터](../results/)

### 클라이언트 5개 동시 연결 · v0.1.0

이번 테스트에서 승인 요청은 BloodTab 1회, Google 5회였습니다. 승인 시간은 측정에서 제외했습니다. 마지막 연결이 끊긴 뒤 약 10초 후 프로세스가 종료되며 재연결 시 승인이 다시 필요할 수 있습니다.

<a id="macos"></a>

## 시작하기 · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · 임시 서명을 사용하며 Apple 공증을 받지 않았습니다.

[macOS 15 & 26 · Chrome + Edge · 32건 모두 성공](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

Chrome에서 `chrome://inspect/#remote-debugging`을 열고 원격 디버깅을 켜세요. 터미널에서 아래 명령을 실행하고 Codex를 다시 시작한 뒤 Chrome에서 연결을 허용하세요.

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

## 시작하기 · Windows x64

PowerShell에서 BloodTab을 다운로드하고 검증한 뒤 압축을 풉니다. 같은 창에서 아래 연결 방법 중 하나를 선택하세요.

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

### 실행 중인 Chrome 연결

Chrome에서 `chrome://inspect/#remote-debugging`을 열고 원격 디버깅을 켜세요. 필요하면 사용자 데이터 경로를 바꾸고 연결 시 Chrome의 요청을 승인하세요.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>별도의 Chrome 프로필 사용</summary>

전용 Chrome을 시작할 때 실행하세요. 필요한 경우 경로를 변경하세요.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Codex를 다시 시작하세요. 쿠키와 로그인 상태를 공유하므로 신뢰하는 에이전트만 연결하세요.

**사용 예시**

> 백그라운드에서 example.com을 열고 제목을 읽은 뒤 WebP 스크린샷을 찍고 방금 연 탭만 닫아 줘.

<details>
<summary>직접 다운로드 · 다른 MCP 클라이언트 설정</summary>

[Windows x64 다운로드](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## 도구

| MCP | 설명 |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | 백그라운드에서 탭을 열고 내 탭을 조회, 선택, 종료합니다. `all: true`로 보이는 다른 탭은 읽기 전용입니다. |
| `navigate_page` · `wait_for` | 페이지, 동일 출처 프레임, 열린 Shadow DOM에서 텍스트를 기다립니다. |
| `take_snapshot` · `take_screenshot` | 텍스트와 요소 ID를 읽고 표시 영역을 WebP, JPEG, PNG로 캡처합니다. |
| `interactiveOnly` · `contains` · `clip` | 조작 가능한 요소와 텍스트를 필터링하거나 화면 일부를 캡처합니다. |
| `click` · `fill` · `press_key` | 최신 UID로 입력하고 클릭하거나 단축키를 보냅니다. |
| `evaluate_script` | 인자 없는 JavaScript 함수를 실행해 JSON을 반환합니다. |
| `hover` · `scroll` · `batch` | 마우스를 올리거나 스크롤하고 최대 32단계를 실행합니다. 실패하면 중단합니다. |

`new_page`와 `navigate_page`는 기본적으로 `DOMContentLoaded`까지 기다립니다. 이미지까지 기다리려면 `waitUntil: "load"`를 사용하세요. 기본 대기 시간은 15,000ms입니다.

## 연결 설정

| 연결 설정 | 설명 |
|---|---|
| `BLOODTAB_PORT` | 기본값 9222인 로컬 전용 포트입니다. |
| `BLOODTAB_ACTIVE_PORT` | Chrome 포트 파일 경로가 포트 번호보다 우선합니다. |
| `BLOODTAB_GROUP` | 그룹과 주소가 같으면 연결을 공유합니다. 그룹이 달라도 로그인 상태는 공유합니다. |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. 포트 파일과 포트 번호가 없을 때 사용합니다. `auto`는 프로필이 하나일 때만 연결합니다. |

## 소스 빌드

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · Blood 0.0.25, Visual Studio 2022 C++ Build Tools, Windows SDK가 필요합니다. 저장소 루트에서 실행하세요.

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [타사 라이선스](../THIRD_PARTY.md)
