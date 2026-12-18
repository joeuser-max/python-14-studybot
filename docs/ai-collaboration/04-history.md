# 開發期間留在分支的 AI 協作紀錄

[回到協作索引](README.md) · [分支核對](05-branches.md)

以下兩份紀錄保留當時的用語、限制與驗證狀態，可用來核對後續版本的變化。只調整標題層級、相對連結與 Markdown 顯示。後續實機結果見 [Final 3.0 驗收](../final-3-0-contribution-and-acceptance.md)。

## 11 月 23 至 27 日｜A/B 整合、展示及視覺化排程

[原始版本 9b53e71](https://github.com/joeuser-max/python-14-studybot/blob/9b53e71cbf45ef8ab00639ca12aa3983e338d84f/docs/ai-log.md) · [當時的測試落差審查](https://github.com/joeuser-max/python-14-studybot/blob/9b53e71cbf45ef8ab00639ca12aa3983e338d84f/docs/feature-test-gap-audit.md)

### AI 功能從構想到實作

原始 MVP 定位為 JSON 轉 Markdown 的 AI-ready 資料匯出。助教指出 AI 應用比例不足後，A 組員新增可選的 AI Feedback-to-Action：透過 OpenAI Responses API 的 Structured Outputs，將學習筆記轉成具原始 source_feedback_id 的建議，並由使用者確認才能加入任務。規則式 Greedy 排程器不是 AI。

### AI 協助工程整合

- 檢視並比對 Streamlit、Scheduler、LINE Worker、Webhook 與 JSON storage 的介面。
- 修正讀書提醒 retry 分支在 start 賦值前使用的錯誤。
- LINE Webhook 依正式 source.userId 讀取 ID，增加一次性綁定碼、星期與時段選擇、同時段課名消歧及補筆記狀態。
- 透過 storage.save_feedback 做筆記驗證及去重，避免重送增加重複筆記。
- 增加離線回歸測試；模擬的 LINE Push 不標記為成功。

### 人為判斷與風險

- LLM 僅負責學習筆記語意分析，不直接改動排程，學生自行核准任務。
- 真實 LINE Webhook、外部 AI 憑證、HTTPS 與 Worker 持續運行需要部署驗收。
- JSON 的檔案鎖不保證跨多檔案交易；Worker 仍有讀改寫併發風險。

以上記錄實際的工程修正與選擇理由，不虛構逐字 AI 對話。

### 2026-11-26：A/B 分支整合與貢獻歸屬

- **莊育哲（B）原始貢獻**：`btesting` 三筆 Commit 新增週／月／日行事曆、LINE 課後 1–5 自評與筆記、直接呼叫 AI 後整理摘要／建議，以及使用者在 LINE 確認後新增任務並重新排程。這些 Commit 透過雙親合併保留原作者資訊。
- **蕭博軒（A）整合貢獻**：從最新 `main` 建立 `feature/onlynotonly-integrate-btesting`，執行雙親 Merge Commit，將主線 CI、原有安全修正與 B 的新增功能合併；修復 LINE 提醒 Retry Key 更新、避免既有 LINE 帳號被覆綁、遷移新版 LINE 互動回歸測試，補充網頁啟動與 CI 驗證。
- **驗收方法**：CI 使用 `pytest` 執行模擬的 LINE Webhook 與 AI HTTP 回應測試，另外檢查 Streamlit 啟動及 Python 語法；此測試不保證 UI 全部互動或外部 API 真正送達。
- **工程限制**：單一測試使用者、JSON 檔案鎖、LINE Messaging API 金鑰及公開 HTTPS Tunnel 的部署仍需要實機驗證。合併工作以 PR 審查，不直接修改 `main`。

**歸屬原則：**合併程式碼不等於重新發明 B 的功能；Git 歷史與文件應區分 B 的原始功能提交和 A 的整合、修復與驗證提交。

### 2026-11-26：展示模式功能與驗證（蕭博軒／Onlynotonly）

- 移除 Streamlit 網頁頂部的組員分工字樣，保留 ClassPulse 產品標題。
- 加入可切換的展示模式；使用 Python ContextVar 指向本機隔離資料夾 `.classpulse-demo-data/`，避免 Streamlit 展示操作寫入正常模式的 JSON。
- 建立虛構且可編輯的課表、任務、回饋及提醒範例。加入清楚標示的「重設展示資料」，不覆寫一般模式資料。
- 課表設定加入圖片上傳與預覽（僅展示，不宣稱已完成 OCR／AI 解析）。
- LINE 通知設定可在展示資料中切換，並模擬選課、課後提醒及使用者自評／筆記；不對 LINE 發送訊息。
- AI 頁面加入 Mock 建議（固定規則，不冒稱真實模型回應），由使用者確認才能新增示範任務。
- 新增隔離、資料重設、筆記 ID 引用及完整展示用戶路徑回歸測試；GitHub Actions 驗證 43 個 Python 測試以及 Streamlit HTTP 服務啟動。

使用者的正式課表尚未提供，因此目前的三門課均為**虛構展示資料**，不得標成個人的實際選課。

### 2026-11-26：引導式控制台及 LINE 全天模擬（Onlynotonly）

- 將 Streamlit 原始 Tab 表單整合為首次使用引導（每步可略過）與側欄 Dashboard；新 UI 保留既有 JSON Storage / Scheduler / LINE Webhook / AI Model API 模組接口。
- 實作任務與時段卡片點擊後的編輯視窗、0–100% 任務進度以及同日同課的筆記群組顯示。
- 提供單向 .ics（Google / Apple Calendar）與 Google Calendar 新增事件連結；不宣稱具有 OAuth 雙向同步功能。
- 實作 08:00–21:00 LINE 虛擬情境：13 個場景，每一場三個固定回覆選項，保留回覆紀錄、理解度、是否接受 AI 任務、排程選擇與讀書進度。拒絕 AI 建議不應被模擬為已排程。
- 延續現有 demo_data.py 的獨立展示資料，絕不傳送真實 LINE／AI 請求；Mock 分析清楚標示非實際模型輸出。
- 針對純 Python 模擬引擎、ICS 時區、Streamlit 側欄逐頁導航及虛擬選項操作新增回歸測試。自動測試證明程式行為，但不能代替真人驗收全部視覺細節。
- 此次新增工作由蕭博軒／Onlynotonly 提交於獨立 PR #6；B 組員莊育哲先前的排程與真實 LINE 功能提交未被冒用。


### 2026-11-27：視覺化 Timesheet、課程衝突處理與學習成果（蕭博軒／Onlynotonly）

#### 實作範圍
- 新增 visual_planner.py：FullCalendar 拖曳／調整時長的事件轉譯、後端二次驗證、過去時段鎖定、手動固定安排、課程重疊須本人選擇請假／翹課／停課、待排／重新自動排程，以及依原有規則保存到 tasks／availability／plan JSON。
- 為 Scheduler 的自動安排新增「先排除與固定課程重疊的可用時間」的前處理；原始 Greedy 核心仍是莊育哲既有的 scheduler.py，不冒認原作者。
- 新增 progress_insights.py 與 progress_events.json：任務百分比與完成狀態變更才產生事件；日／週／月累積圖使用真實歷史，明確把「任務估時」與「實際專注時間」分開。
- Streamlit 以時間表為主視圖，支援真正拖曳與拉長、儲存前預覽、衝突確認與觸控備用表單。任務卡片新增「✦ AI 建議」來源標記。
- 中央大學圖書館空間預約、ee-class 連結僅放側欄；沒有宣稱可代為訂位或爬取校務資料。
- ICS 匯出與 LINE 學習提醒皆保留手動安排的課堂重疊原因。

#### 已知限制
- Streamlit AppTest、核心儲存與排程規則可在 CI 驗證；FullCalendar 真實滑鼠／觸控拖曳尚需以實際瀏覽器人工驗收。不要宣稱已完成瀏覽器端 E2E。
- 手動方塊仍以一項任務對應單一時段實作，不支援將同一任務拆成多段。
- 與課程部分重疊的可用時段，規則式自動排程先保守排除整段；人可以在時間表手動選擇剩下的時間。
- 進度歷史從新功能啟用後開始累積，不回填以前已完成任務的未知完成時間。
- JSON 多檔案更新非交易性，正式多人部署前應改用有交易及帳號隔離的資料庫。

以上新增程式與測試由 Onlynotonly 的獨立功能分支提交，保留既有組員原始 Commit。

## 11 月 27 至 28 日｜V2 與第一次 Final 整合

[原始版本 febfb73](https://github.com/joeuser-max/python-14-studybot/blob/febfb73a451a8ca9c70cfe4e32fe3d20c5fc1bd4/docs/ai-log.md)

本功能依規格書實作讀書排程、提醒 Worker 與 LINE Webhook。
主要採用人為確認的規則式演算法，不呼叫生成式 AI API。

### 2026-11-27：七日規劃板與第二階段 AI

- AI 參與架構設計：將使用者手動意圖與全體自動排程分成獨立操作，不再由一個拖放觸發整份計畫。
- AI 參與開發與驗證：建立七日十六節可雙向互動元件、ICS 外部事件讀寫、LINE 回報不重排、匿名訓練檔交換與 Mock API 回歸測試。
- 產品內的第二種 AI API：`study_coach.py` 支援 Gemini 2.5 Flash-Lite。模型只提出適配訓練模板的候選節次，程式驗證 task_id、期限、衝突，使用者確認才寫入。`GEMINI_API_KEY` 不提交 Git。
- 免費模型可能有額度、地區及資料使用條款限制；未經同意不傳送資料，測試使用 Mock 回應，不虛構真實 Gemini API 成功。
- 完成率、LINE 回覆率及 Focus XP 只是使用者自述／事件紀錄，可能被灌水；因此**不**宣稱防作弊 Elo 或真實 NCU 同校排行榜。
- 同學可自願互換不含課名、個別事件和 LINE ID 的匿名習慣模板；現版未建立需身份驗證的群組社交網路。
- 詳細 API 契約與 MVP／正式部署界線見 [V2 架構說明](../architecture-v2.md)。

### 2026-11-28：第一次 Final 整合與原作者貢獻追溯

- Golden Baseline 嚴格固定於 PR #16 head `be687f7b96019744bdf10b9e6a4cecd0df562ab5`；由於 `main` 已與 V2 分岔，沒有直接 merge/main reset，另開整合 PR #17 以 V2 分支為目標。
- 組員莊育哲（joeuser-max）的真實貢獻：LINE 檔案附件接收與擷取、PDF 保存、Webhook 與提醒回報、課後 AI 筆記摘要、剩餘分鐘重排概念。原始參考 commit `1ef63c8e7d98d344bc7297ac744706f2a59608ec`，此處為**選擇性移植**，不將其程式宣稱為新發明。
- 自己提出並落實的新需求：V2 畫筆式綠色 Availability∩Preference；綠色是**Soft Preference**，不是 Hard Constraint。用戶點一鍵才開啟偏好畫筆、確認後才填滿，其他可用空檔仍可後備；單日排程密度納入次順位評分，不宣稱全域最佳化。
- 整合時辨認的**相容性風險**：組員 Legacy Scheduler 會在 LINE 進度回報時重排全部任務，與 V2「手動固定不動」矛盾；修正為僅處理被回報的任務。這屬新版本行為差異，不應籠統稱原作者的產品規格為 Bug。
- 整合時辨認的**搜尋契約差異**：原 V2 搜尋筆記函式只比對標籤；LINE 自然語言「搜尋」也需比對全文，因此專為 LINE 新增正文搜尋，不破壞既有網頁搜尋方式。
- 新增「筆記 &lt;內容&gt;」「查看筆記」「搜尋 &lt;關鍵字&gt;」LINE-first 入口，未分類筆記不擅自推定課程或自動更改日曆；沒有 OCR，不接受照片當成已辨識課表。
- 修正 AI 任務接受後的行為：在 V2 中只新增待排；直到使用者手動拖排或明確確認綠色一鍵安排，才寫入 schedule。
- AI 課後整理只有明確同意且具有效 OpenAI API 設定時才可呼叫；真實 LINE 外部服務尚未完成實際端到端驗收，不以 Mock 測試冒充已通。
- 相容性及測試見 `tests/test_schedule_preferences.py`、`tests/test_line_document_integration.py`、`tests/test_line_final_integration.py`、`scripts/ui_smoke.py`；完整功能、責任、貢獻與糾錯分類見 `docs/final-integration-1-audit.md`。
