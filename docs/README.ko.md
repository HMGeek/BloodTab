# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어**<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

여러 AI 에이전트가 Chrome 연결 하나를 공유하고 각자 자신의 탭을 제어합니다.

**[Windows x64 다운로드](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [측정 방법](../bench/README.md) · [원본 데이터](../results/)

## Google 공식 Chrome DevTools MCP와 비교

| 측정 항목 | Google | BloodTab | 절감량 |
|---|---:|---:|---:|
| 양식 입력부터 결과 확인까지 10단계 | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| 주문 페이지 스냅샷 토큰 수 | 11,024 | 5,834 | **5,190 (47.1%)** |
| 클라이언트 10개 연결 시 최대 메모리 | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

주문 250건이 있는 동일한 테스트 페이지에서 두 도구 모두 30회 전부 성공했습니다. 시간은 평균값이며 메모리 사용량에서 Chrome은 제외했습니다.

## 시작하기

`C:\Tools\BloodTab`에 압축을 풉니다. PowerShell에서 별도 프로필로 Chrome을 실행하고 BloodTab을 Codex에 등록합니다. 설치 위치에 맞게 경로를 수정하세요.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Codex를 다시 시작하세요. 쿠키와 로그인 상태를 공유하므로 신뢰하는 에이전트만 연결하세요.

<details>
<summary>다른 MCP 클라이언트 설정</summary>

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

[MIT](../LICENSE) · [타사 라이선스](../THIRD_PARTY.md)
