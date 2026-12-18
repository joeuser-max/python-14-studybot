# ClassPulse 第 14 組｜AI 協作歷程與實際分工

[專案首頁](../../README.md) · [開發時的 AI 紀錄原文](04-history.md) · [分支與提交核對](05-branches.md) · [操作手冊](../user-guide.md)

ClassPulse 的起點是讓學生能在下課時留下疑問，之後有時間處理它。最初的規格把學習資料匯出成 Markdown，交給外部 AI 分析。最後的個人版可以從 LINE 收筆記，取得同意後請 Gemini 整理疑問，等學生逐題確認，再把選中的問題轉成可排程的任務。

本文按開發順序整理技術提問、AI 協助內容、人的決定和測試結果。每個階段都附有已公開的程式、PR 或驗收紀錄。提問採摘要，省略私人對話、帳號操作細節及執行資料。

## 原始分工與實際工作

| 組員 | 原始分工 | 後續開發、整合及驗收 |
|---|---|---|
| **蕭博軒（Onlynotonly）** | A 模組，包括 Streamlit、資料管理、統計、Markdown 匯出及 AI 分析。見 [2e170c2](https://github.com/joeuser-max/python-14-studybot/commit/2e170c2ad0e02af198d7ea71307eeea1d074641a)。 | 主導 A/B 合併、展示流程、七日拖排、偏好畫筆、AI 逐題任務、個人 LINE 與網頁整合、Gemini 及自動提醒。執行實機測試、回報錯誤並重測，處理主線衝突、Windows CI 和維運手冊。見 [PR 5](https://github.com/joeuser-max/python-14-studybot/pull/5)、[PR 14](https://github.com/joeuser-max/python-14-studybot/pull/14)、[PR 18](https://github.com/joeuser-max/python-14-studybot/pull/18)、[PR 20](https://github.com/joeuser-max/python-14-studybot/pull/20)、[PR 22](https://github.com/joeuser-max/python-14-studybot/pull/22)、[PR 23](https://github.com/joeuser-max/python-14-studybot/pull/23)、[PR 25](https://github.com/joeuser-max/python-14-studybot/pull/25)、[PR 27](https://github.com/joeuser-max/python-14-studybot/pull/27)。 |
| **莊育哲（joeuser-max）** | B 模組，包括讀書排程、提醒、LINE Webhook 與回報。見[規格書第 7 節](../../spec_第14組.md)。 | btesting 加入日週月行事曆、課後自評與筆記、AI 整理及任務確認。後續加入課程與讀書提醒、附件及剩餘分鐘重排，見 [a7ff113](https://github.com/joeuser-max/python-14-studybot/commit/a7ff1138133ba4485d8135ed15d8ce48154be845)、[1ef63c8](https://github.com/joeuser-max/python-14-studybot/commit/1ef63c8e7d98d344bc7297ac744706f2a59608ec) 與[整合對照](../final-integration-1-audit.md)。 |

兩人都改過 LINE 和排程。以下區分原始功能、後來的規格變動與整合修正。開發 AI 參與架構討論、程式生成、測試、除錯及文件整理。提交帳號可核對提交者，無法據此推算手寫程式比例。

## 一、選題、規格與首版

| 技術提問 | AI 協助 | 團隊判斷與可查結果 |
|---|---|---|
| 如何減少記筆記後還得重新規劃的負擔？ | 從課表、提醒、回饋、期限與任務拆出可持續追蹤的資料欄位。 | 先保存能連回課次的紀錄，狀態由本人回報。見[規格書](../../spec_第14組.md)、[資料層](../../storage.py)及[匯出](../../exporter.py)。 |
| 助教指出 AI 應用不足，如何讓筆記真的產生行動？ | 由 Markdown 匯出延伸到有結構化輸出的模型接口，提供原始筆記識別碼和候選建議。 | 蕭博軒將模型分析接進 A 模組。使用者確認後才建立任務，排程仍按可驗證的規則執行。見[原始 AI 紀錄](04-history.md)及[模型測試](../../tests/test_ai_assistant.py)。 |
| 如何在 LINE 補記並避免重複？ | 設計綁定、選星期及時段、確認課名、驗簽與重送測試。 | 蕭博軒補上綁定和引導流程，再保存提醒重試識別碼，避免舊資料覆蓋新紀錄。見 [d727087](https://github.com/joeuser-max/python-14-studybot/commit/d727087372f577fc1b2077bfd08039d6471dedaa)、[PR 2](https://github.com/joeuser-max/python-14-studybot/pull/2)、[PR 3](https://github.com/joeuser-max/python-14-studybot/pull/3)。 |

## 二、合併兩人的版本與展示流程

- **保留原作者。** [PR 5](https://github.com/joeuser-max/python-14-studybot/pull/5) 以 [b466e37](https://github.com/joeuser-max/python-14-studybot/commit/b466e37c035438378c10aeaf8c5d9c75a4e0715b) 合併莊育哲的 btesting。蕭博軒調整提醒寫回、綁定保護、LINE 測試與持續整合，保留組員的行事曆和課後 AI 功能。
- **隔離展示資料。** [PR 6](https://github.com/joeuser-max/python-14-studybot/pull/6) 至 [PR 10](https://github.com/joeuser-max/python-14-studybot/pull/10) 的 AI 協作涵蓋引導、一日模擬和任務編輯。展示任務在畫面上改了卻沒有保存，另一項測試誤把第一筆當成最新筆記。修正寫入位置及測試條件後，由 56 項通過、2 項失敗進展到 60 項通過。服務層測試仍無法證明瀏覽器裡按下儲存一定成功。見[當期測試審查](https://github.com/joeuser-max/python-14-studybot/blob/9b53e71cbf45ef8ab00639ca12aa3983e338d84f/docs/feature-test-gap-audit.md)。
- **從表單進入時間表。** [PR 11](https://github.com/joeuser-max/python-14-studybot/pull/11) 至 [PR 13](https://github.com/joeuser-max/python-14-studybot/pull/13) 加入拖放、調整時長、撞課確認、操作引導與進度圖。原始 Greedy 排程由莊育哲開發，蕭博軒在規劃介面和排程前的衝突檢查上擴充。舊版設計見[分支中的 AI 紀錄](04-history.md)。

## 三、V2 到 Final 1.1

| 發現的問題 | AI 協助與人工取捨 | 核對 |
|---|---|---|
| 拖入一張任務卡，重新整理後其他待排也進了行事曆。 | 蕭博軒將手排與自動填滿拆開。AI 協作撰寫七日板及測試，手動操作只寫一項，填滿前保留既有安排和外部 ICS 行程。 | [PR 14](https://github.com/joeuser-max/python-14-studybot/pull/14)、[517a958](https://github.com/joeuser-max/python-14-studybot/commit/517a9586f5074b806ffd99eb7ec2d696421161f2)、[97c2bc1](https://github.com/joeuser-max/python-14-studybot/commit/97c2bc14862ad7cd1aede2e24fe51657fca838ee) |
| 七日板重構遺失日週月、引導及模擬操作。 | 恢復檢視與聊天步驟，補回虛構課表、已排及待排任務。讓切換檢視不會動到排程。 | [PR 15](https://github.com/joeuser-max/python-14-studybot/pull/15)、[PR 16](https://github.com/joeuser-max/python-14-studybot/pull/16)、[回歸測試](../../tests/test_restored_calendar_and_line_mock.py) |
| 如何參考同儕安排，又避免模型把時間排錯？ | 用自願提供的匿名模板讓 AI 提出候選，由本機檢查期限、衝突及任務。綠色畫筆只加優先權，其他合法空檔仍可使用。 | [V2 架構](../architecture-v2.md)、[PR 17](https://github.com/joeuser-max/python-14-studybot/pull/17)、[偏好測試](../../tests/test_schedule_preferences.py) |
| 一份筆記有多個疑問時，怎麼追溯每一題？ | 蕭博軒與 AI 將每個疑問連回來源筆記和課程。逐題確認才生成紫色待排卡，預設 30 分鐘，下次上課前到期。缺少課程時由人補選。 | [PR 18](https://github.com/joeuser-max/python-14-studybot/pull/18)、[任務設計](../final-1-1-note-task-audit.md)、[生命週期測試](../../tests/test_note_task_lifecycle.py) |

## 四、好友註冊、登入及兩端同步

蕭博軒負責本機接線、操作與測試。AI 協助拆分註冊、個人資料、瀏覽器登入及官方帳號分流。從 [PR 19](https://github.com/joeuser-max/python-14-studybot/pull/19) 到 [PR 20](https://github.com/joeuser-max/python-14-studybot/pull/20) 的[開發紀錄](../line-friend-demo-progress.md)與 [Final 2.0 驗收](../final-2-0-contribution-and-acceptance.md)可核對以下轉折。

1. 好友註冊以個人為單位。修改多人索引後，完整 CI 出現 143 項通過、1 項失敗。AI 追到結束提醒仍只用任務編號查詢。[835733a](https://github.com/joeuser-max/python-14-studybot/commit/835733a6a7dd403870770c46c3ad6f290acb9660) 改為依使用者與任務一起查找，補測後為 146 項通過。
2. 登入成功後重新整理又要求驗證。連簡單的健康檢查也能重現，排查方向轉向外層代理。調整後操作者回報登入流程 6/6、工作階段 5/5。雙帳號實機測試暫緩。
3. 測試帳號與原官方帳號分別驗證。原帳號透過 [Bridge](../../line_official_bridge.py) 分流，保留既有服務，實機回報 5/5。網頁和 LINE 共用同一人的筆記資料後，另做跨端讀寫測試。

## 五、從 Gemini 到讀書結束回報

數字來自當期 [Final 3.0 驗收表](../final-3-0-contribution-and-acceptance.md)，每列只代表該階段操作。離線 CI 使用替身。

| 步驟 | AI 協作與人工驗證 | 當時結果 |
|---|---|---|
| 21.2–21.3 | 先核對同一使用者的跨端筆記，再加入 [2a75163](https://github.com/joeuser-max/python-14-studybot/commit/2a7516361e75e1b47ed317bbca2511393d3bb0e2) 的 Gemini 選項。每筆同意才送出。 | 同步 7/7，Gemini 8/8 |
| 21.4 | 讀書開始只取已保存摘要，避免重複呼叫 AI。 | 推播 7/7 |
| 21.5 | 整合組員的剩餘工時概念，[8304b39](https://github.com/joeuser-max/python-14-studybot/commit/8304b395d6f5ebeec433a2a74d0dfa45431db088) 僅重排本次回報的任務。CLI 提示字串出現語法錯誤，[8fdc36e](https://github.com/joeuser-max/python-14-studybot/commit/8fdc36e82b58909d101ca259ca89650ce3f983f1) 修正後重新驗證。 | 209 項離線測試，修正後實機 8/8 |
| 21.6、22 | 自動派送前檢查授權、課次與重複事件。由常駐 Worker 處理兩種提醒。 | Worker 8/8。課後筆記完整清單未獨立驗完。 |
| 23 | 加入受管程序的啟動、狀態、簽章檢查與停止。 | 離線 223 項，服務管理 10/10 |

## 六、主線整合、展示與維運

- **合併驗證。** [PR 22](https://github.com/joeuser-max/python-14-studybot/pull/22) 保留原有提醒測試。改期後相同時段編號擋住新提醒，加入實際起訖時間後，從 226 項通過、2 項失敗修至 228 項，再補到 230 項。[PR 23](https://github.com/joeuser-max/python-14-studybot/pull/23) 修正 Windows 載入 Linux 模組與連接埠檢查的問題。見[案例三、四與 CI 連結](../ai-log.md)。
- **展示與操作。** [PR 24](https://github.com/joeuser-max/python-14-studybot/pull/24) 的虛擬時鐘僅供錄影實驗。[PR 25](https://github.com/joeuser-max/python-14-studybot/pull/25) 改進 LINE 導頁、滑鼠與觸控放置，前端預覽後仍由後端檢查期限與衝突。見 [Final 3.1](../final-3.1-ux.md) 及[瀏覽器測試](../../scripts/ui_smoke.py)。
- **啟動故障。** 分別核對程序、外部入口和簽章。健康檢查成功仍可能驗簽失敗。固定入口的本機啟動與簽章探測有紀錄，通用固定網址支援仍待整合。見 [Issue 26](https://github.com/joeuser-max/python-14-studybot/issues/26)、[PR 27](https://github.com/joeuser-max/python-14-studybot/pull/27) 及[啟動手冊](../local-launcher.md)。

最後以 [30 個分支的提交核對表](05-branches.md) 記錄合併關係與版本取捨。整合保留 Final 3.1 執行檔案，舊版程式與錄影實驗可從 Git 歷史查閱。
