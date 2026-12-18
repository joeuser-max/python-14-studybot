# ClassPulse｜第 14 組 — 主動式學習回饋與規劃助手

> **Final 3.1：支援離線展示及已設定的 macOS 內部 LINE 服務；固定 ngrok 入口已於本機恢復啟動，通用固定網域支援仍待整合。**

**期末評分資料**　[AI 協作歷程與實際分工](docs/ai-collaboration/README.md) · [開發期間的 AI 紀錄](docs/ai-collaboration/04-history.md) · [分支整合核對表](docs/ai-collaboration/05-branches.md)

## Problem｜為什麼需要 ClassPulse？

> *“And you write that idea down so you won’t forget it.”*
>
> — David Lynch, [On Where Ideas Come From](https://www.williamlanday.com/2014/05/09/david-lynch-on-where-ideas-come-from/)

靈感、疑問與學習心得往往在當下最清楚，卻也最容易在下一個行程開始後流失。即使已經記下筆記，從「知道自己不懂什麼」到「安排時間真正弄懂」仍需要另外整理、規劃與追蹤。傳統筆記、待辦清單與行事曆各自解決一部分問題，使用者卻必須自己維持三者的關聯。

ClassPulse 的出發點是降低這些摩擦：**在想法出現時立即捕捉，在需要行動時提供明確安排，在執行後留下可回顧的資料。** 以學生學習為第一個應用場景，而不是將產品限制為一個課堂筆記工具。

## 核心設計與產品價值

| 設計 | 對使用者的價值 |
| --- | --- |
| LINE 即時筆記與主動回饋 | 使用熟悉的聊天工具記下靈感、疑問或課後心得；支援文字、TXT、DOCX 及文字型 PDF，不必等到有空再整理。 |
| AI 建議任務（紫色） | 經本次同意，由 AI 整理筆記與疑問，使用者逐題決定是否採用。接受後形成可安排的複習任務，不由模型直接覆寫日曆。 |
| Block-based Calendar｜直覺操作 | 任務以可操作的方塊呈現，拖曳位置代表改變時間，拉動把手代表調整所需時長；支援 30 分鐘步進，減少逐欄填表。 |
| Rolling 7-day Planning｜滾動七日規劃 | 從今天 T+0 至 T+6，每天面向當下與未來；已過時段不可再排入。參考中央大學節次標籤，保留午間節次並延伸晚間規劃格；仍可切換日／週／月檢視。 |
| 手動安排與自動安排並存 | 使用者先掌控重要任務，再畫綠色偏好並確認一鍵安排；綠色是優先而非唯一允許時段。 |
| 行事曆互通 | 支援 Google、Outlook、Apple 等行事曆的標準 ICS 檔案匯入及七日計畫匯出，可將計畫帶到支援 ICS 的手機行事曆，並納入外部行程的衝突檢查。 |
| 進度追蹤與自我理解 | 持續保存筆記、課後自評、安排及實際回報，提供任務完成率、LINE 回報指標與 Focus XP；讓使用者回顧自身學習節奏，而非僅看待辦清單。 |
| 同儕學習與 AI 教練 | 自願交換匿名訓練節奏 JSON，或將 2–12 份模板彙整；AI 可將參考節奏適配至自己的課表與期限，建議仍需驗證及確認。 |
| 一站式服務管理 | 已設定的 macOS 環境透過 `classpulse.sh` 管理 Web、LINE 路由及常駐 Worker，統一狀態檢查、日誌與停止；原始 Flask 與外部固定 Tunnel 目前仍需獨立啟動。 |

## 使用閉環

```mermaid
flowchart LR
    A["課後 LINE 回饋"] --> B["筆記與 AI 疑問"]
    B --> C["逐題確認"]
    C --> D["AI 建議任務（紫色）"]
    D --> E["七日規劃"]
    E --> F["LINE 讀書提醒"]
    F --> G["完成／剩餘進度"]
    G -->|未完成：局部重排| E
    G -->|完成：持續學習| A
    classDef task fill:#f2e8ff,stroke:#8250df,color:#372064
    class D task
```

- [圖解使用手冊：完整閉環、LINE 指令表、狀態流程與架構圖](docs/user-guide.md)
- [跨平台 Demo：不用金鑰即可逐步操作](docs/demo-quickstart.md)

**常用 LINE 指令：** `開啟網頁`、`開啟提醒`、`補筆記`、`AI補筆記`、`查看筆記`、`搜尋 關鍵字`。任務確認及進度回報的指令需在對應狀態下使用，請參閱完整指令表。

## Generalization｜不只學習，也不只單人

核心架構是 **Capture → Interpret → Plan → Act → Feedback → Adapt**。學習是目前完整實作的情境；同一模式可延伸到研究靈感、專案工作、技能訓練等反覆執行與回顧的活動。

```mermaid
flowchart LR
    A["捕捉想法與事件"] --> B["整理與確認行動"]
    B --> C["依個人限制安排"]
    C --> D["執行與回報"]
    D --> E["累積行為資料"]
    E --> F["自我調整"]
    E --> G["自願分享匿名節奏"]
    G --> H["同儕模板／小組彙整"]
    H --> I["AI 個人化適配"]
    I --> C
    F --> C
    classDef peer fill:#e8f5e9,stroke:#39834b,color:#153d22
    class G,H,I peer
```

目前已支援個人身份映射與匿名模板交換、離線小組節奏彙整；完整共享專案、多人即時協作及其他事件類型仍是延伸方向，而非現成部署能力。參考他人的安排方法，不等於證明對方效率或學力較高；自填指標不是客觀排行榜。ICS 為標準檔案交換，非與外部帳號持續雙向同步。

## 團隊與版本

第 14 組原以 A、B 模組分工，後續兩人都參與 LINE 與排程開發。詳見[分工與驗收依據](docs/ai-collaboration/README.md)。

- **蕭博軒（Onlynotonly）** 負責資料管理、Streamlit 與 AI 分析，主導七日拖排、筆記逐題轉任務和個人版 LINE 整合。與 AI 協作開發 Gemini、提醒及局部重排，並負責實機驗收、主線整合、跨平台測試與維運文件。
- **莊育哲（joeuser-max）** 建立團隊庫，開發早期讀書排程、提醒與 LINE Webhook，擴充日週月行事曆、課後自評、筆記 AI 整理、附件及未完成進度重排。

## 主要程式檔案

| 檔案 | 用途 |
| --- | --- |
| `app.py`、`week_board.py` | 網頁控制台、行事曆、任務拖排 |
| `storage.py` | JSON 資料讀寫、驗證與保存 |
| `scheduler.py`、`week_planner.py` | 讀書排程、時間及衝突限制 |
| `line_bot.py`、`line_official_bridge.py` | LINE 訊息接收、筆記與進度回報 |
| `line_web_auth.py` | LINE 登入與個人身份驗證 |
| `ai_assistant.py`、`note_tasks.py` | 筆記分析、疑問及複習任務候選 |
| `reminder_worker.py`、`line_personal_auto_worker.py` | 定期提醒與進度確認 |
| `exporter.py`、`tracker.py` | Markdown 匯出及學習回饋統計 |
| `classpulse.sh`、`deploy/local_service_manager.py` | 本機服務管理 |

## 安裝與離線展示（不需 API 金鑰）

Python 3.11 以上，在專案根目錄執行：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

開啟 Streamlit 網頁，啟用「展示模式」即可操作虛構課表、任務拖排與 LINE Mock。展示模式不發送真實 LINE 或呼叫外部 AI。

### Windows（PowerShell）

建議使用全新 clone，避免覆寫既有資料。安裝 Python 3.11 及 Git 後，在專案根目錄執行：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

開啟 http://localhost:8501，啟用展示模式，再按「重設展示資料」（只還原虛構展示資料）。不需要啟用 PowerShell script execution policy、LINE Token、Gemini API Key、Caddy 或 Tunnel。按 Ctrl+C 停止本機網頁。

- [跨平台 Demo 操作手冊](docs/demo-quickstart.md)
- Windows CI 執行離線測試、Chromium UI 測試及本機 HTTP health check；POSIX 權限相關的 macOS launcher 測試在 Windows 明確略過。完整真實 LINE 服務管理仍為 macOS 內部環境，不宣稱 Windows 原生支援。

## AI 使用說明

開發過程使用 AI 協助規格、程式、除錯與文件，實際採用內容經人工判斷及測試；過程見 [AI 協作紀錄](docs/ai-log.md)。產品內建 AI 用於筆記整理與疑問候選，須使用者同意才連外；任務與排程由使用者確認，合法性由程式規則檢查。

- [本機啟動與維運](docs/local-launcher.md)
- [主線整合與驗收規則](docs/main-integration-plan.md)

### 啟動已設定好的 macOS 內部展示服務

先閱讀 [本機啟動與故障恢復手冊](docs/local-launcher.md)。離線展示不需要下列服務。

- Terminal A：啟動原始 Legacy Flask（127.0.0.1:5000），清除繼承的 LINE 憑證及資料路徑變數，使用原始專案的私有設定。
- Terminal B：啟動既有外部 HTTPS Tunnel，轉發至 Caddy（127.0.0.1:18080）。
- Terminal C：在 staging worktree 先驗證 Legacy 的 signed empty probe，再啟動：

```bash
bash classpulse.sh start
```

三個前景程序都需保持運行。另開 Terminal 使用 `bash classpulse.sh status`、`bash classpulse.sh logs`、`bash classpulse.sh stop`（只停止 Launcher 管理的程序）。

2026-11-30 本機已以 ngrok 固定開發網域恢復啟動；**目前 GitHub 的 Launcher 仍只接受 Quick Tunnel 格式**，固定 ngrok 需本機專屬 allowlist 修正及私有 Origin 設定，不能直接以全新 clone 使用。詳見維運手冊與 [Issue #26](https://github.com/joeuser-max/python-14-studybot/issues/26)。Quick Tunnel 過期時才考慮 `start --new-tunnel`；若 429，不要連續重試。

固定網域可避免每次重啟修改 LINE Console，但仍需確認實際 LINE Login、Webhook Verify、提醒及重啟持久化。不要提交 Token、環境檔、私人資料或備份。公開部署與雙帳號實機驗收仍未完成。

---

## 專案文件

- [專題規格書](spec_第14組.md)
- [圖解使用手冊](docs/user-guide.md)
- [AI 協作紀錄](docs/ai-log.md)
- [系統架構](docs/architecture-v2.md)
- [服務管理](docs/local-launcher.md)

## 自動化測試

    python -m pytest -q

測試使用隔離資料與外部服務替身，不需要真實 API 金鑰。
