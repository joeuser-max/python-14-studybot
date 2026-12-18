# Git 分支與提交核對

[回到協作索引](README.md) · 2026-12-18 · 第 14 組

這次從 [a129b8f](https://github.com/joeuser-max/python-14-studybot/commit/a129b8f71b0a9bf79c7ca2e29ad522d6f29f24fa) 的 Final 3.1 開始，核對 GitHub 上原有的 30 個分支。除 main 本身，18 個分支頭已可從 main 追溯，另 11 個可歸納為四個彼此獨立的分支頭。去除重複後共有 101 筆尚未納入主線歷史的提交。合併保留原作者與父提交，正式版仍採用 Final 3.1 的程式與測試。

## 四個分支頭的取捨

| 分支頭 | 確認過的差異 | 處理方式 |
|---|---|---|
| [9b53e71](https://github.com/joeuser-max/python-14-studybot/commit/9b53e71cbf45ef8ab00639ca12aa3983e338d84f) | 包含 [PR 6](https://github.com/joeuser-max/python-14-studybot/pull/6) 到 [PR 13](https://github.com/joeuser-max/python-14-studybot/pull/13) 的舊版歷史。舊版曾用 FullCalendar、單獨的啟動腳本和進度模組，V2 後程式結構已改變。 | 保留提交與[當期 AI 紀錄](04-history.md)。評分版使用 [七日板](../../week_board.py)、[統計](../../study_metrics.py) 與[跨平台展示流程](../demo-quickstart.md)。 |
| [813152a](https://github.com/joeuser-max/python-14-studybot/commit/813152a4085efc08ed4d9f81b94df017531eb619) | [PR 8](https://github.com/joeuser-max/python-14-studybot/pull/8) 合併後又有四筆提交未隨舊主線帶入。與 [PR 9](https://github.com/joeuser-max/python-14-studybot/pull/9) 分支頭對照，Python 檔案相同，差別在 README、macOS 啟動腳本及 CI。 | 保留修復歷史，避免舊版啟動器覆蓋現有流程。 |
| [a606e75](https://github.com/joeuser-max/python-14-studybot/commit/a606e75f1eb181f390eae401f40b2efa8fff3457) | [PR 16](https://github.com/joeuser-max/python-14-studybot/pull/16) 的合併提交與 [be687f7](https://github.com/joeuser-max/python-14-studybot/commit/be687f7b96019744bdf10b9e6a4cecd0df562ab5) 的檔案樹相同，都是 `b9214d8`。 | 補入合併關係，沿用後續版本，保留主線對巢狀專案及執行資料的清理。 |
| [29b4d13](https://github.com/joeuser-max/python-14-studybot/commit/29b4d13bdfcca715fc558d9cfea9c20684ec1fd5) | [PR 24](https://github.com/joeuser-max/python-14-studybot/pull/24) 是錄影草稿，僅新增模擬程式、測試和說明。PR 指定這套錄影工具與正式服務分開。 | 僅合入實驗歷史，可查[實驗設計](https://github.com/joeuser-max/python-14-studybot/blob/29b4d13bdfcca715fc558d9cfea9c20684ec1fd5/docs/virtual-demo.md)。不把虛擬時鐘接到正式服務，也不以模擬推播認定實機通過。 |

## 版本關係

- [PR 5](https://github.com/joeuser-max/python-14-studybot/pull/5) 由 [b466e37](https://github.com/joeuser-max/python-14-studybot/commit/b466e37c035438378c10aeaf8c5d9c75a4e0715b) 保留兩條開發歷史。[PR 14](https://github.com/joeuser-max/python-14-studybot/pull/14) 以後的 V2 與既有 LINE 在 [PR 17](https://github.com/joeuser-max/python-14-studybot/pull/17) 進行選擇性整合。
- [PR 20](https://github.com/joeuser-max/python-14-studybot/pull/20) 合併時的分支頭早於後續個人版。[PR 21](https://github.com/joeuser-max/python-14-studybot/pull/21) 是中途提案。實際整合可沿 [e617a28](https://github.com/joeuser-max/python-14-studybot/commit/e617a286fc726206766376ef70424cbb73db81f3) 及 [PR 22](https://github.com/joeuser-max/python-14-studybot/pull/22) 追溯，再接 [PR 23](https://github.com/joeuser-max/python-14-studybot/pull/23)、[PR 25](https://github.com/joeuser-max/python-14-studybot/pull/25)、[PR 27](https://github.com/joeuser-max/python-14-studybot/pull/27)。
- 「獨有提交」用 `git rev-list --count a129b8f..分支頭` 計算，表示當時主線還看不到的歷史。各列可能重疊，不能相加當成工作量。

| 原始分支 | 核對時的分支頭 | 獨有提交 | 內容 |
|---|---|---:|---|
| `archive/final-3.0` | [e835140](https://github.com/joeuser-max/python-14-studybot/commit/e835140e0658717e1fdda14ab7ec07c7d8554ed3) | 0 | 封存 Final 3.0，經 [PR 22](https://github.com/joeuser-max/python-14-studybot/pull/22) |
| `archive/pre-virtual-clock-20261129` | [e915f9f](https://github.com/joeuser-max/python-14-studybot/commit/e915f9fb54b33bf5701480be2347c28f3717fa90) | 0 | 虛擬時鐘前主線 |
| `backup/main-before-overwrite-20261127` | [9b53e71](https://github.com/joeuser-max/python-14-studybot/commit/9b53e71cbf45ef8ab00639ca12aa3983e338d84f) | 91 | [PR 6](https://github.com/joeuser-max/python-14-studybot/pull/6) 至 [PR 13](https://github.com/joeuser-max/python-14-studybot/pull/13) 所在的舊主線 |
| `backup/main-before-overwrite-20261128` | [a606e75](https://github.com/joeuser-max/python-14-studybot/commit/a606e75f1eb181f390eae401f40b2efa8fff3457) | 1 | [PR 16](https://github.com/joeuser-max/python-14-studybot/pull/16) 合併點 |
| `btesting` | [3821cac](https://github.com/joeuser-max/python-14-studybot/commit/3821caceb785562f4bb1369422c5359f9516e053) | 0 | 莊育哲的三筆開發，經 [PR 5](https://github.com/joeuser-max/python-14-studybot/pull/5) |
| `chore/onlynotonly-donate-test-gap-audit` | [028cb34](https://github.com/joeuser-max/python-14-studybot/commit/028cb34e149daa03b0a0d23e7a34c6267e4cc672) | 30 | [PR 10](https://github.com/joeuser-max/python-14-studybot/pull/10) 測試落差 |
| `chore/windows-demo-ci` | [d61d6ee](https://github.com/joeuser-max/python-14-studybot/commit/d61d6eeb99bd8e8054cec75c259cebded1f70c78) | 0 | [PR 23](https://github.com/joeuser-max/python-14-studybot/pull/23) 雙平台 CI |
| `chore/zh-tw-commit-cleanup` | [e2afaba](https://github.com/joeuser-max/python-14-studybot/commit/e2afaba7ab640819da41089974f2b543d681f6de) | 0 | [PR 4](https://github.com/joeuser-max/python-14-studybot/pull/4) 修正子模組與文件 |
| `docs/final-3.1-operations` | [b582b4a](https://github.com/joeuser-max/python-14-studybot/commit/b582b4abf4cc4343ac19e80661cebc36aed4ed59) | 0 | [PR 27](https://github.com/joeuser-max/python-14-studybot/pull/27) 維運手冊 |
| `feature/classpulse-integration` | [a849edd](https://github.com/joeuser-max/python-14-studybot/commit/a849edd8d4f094311afef71395095399d58ebabe) | 0 | [PR 2](https://github.com/joeuser-max/python-14-studybot/pull/2) 綁定與補筆記 |
| `feature/classpulse-worker-safety` | [c579c13](https://github.com/joeuser-max/python-14-studybot/commit/c579c1379e98aecd87dfde66bb3ac026cf37b69e) | 0 | [PR 3](https://github.com/joeuser-max/python-14-studybot/pull/3) 提醒安全 |
| `feature/demo-virtual-clock` | [29b4d13](https://github.com/joeuser-max/python-14-studybot/commit/29b4d13bdfcca715fc558d9cfea9c20684ec1fd5) | 5 | [PR 24](https://github.com/joeuser-max/python-14-studybot/pull/24) 錄影實驗，僅留歷史 |
| `feature/final-3.1-ux` | [28d45a1](https://github.com/joeuser-max/python-14-studybot/commit/28d45a19e51a3c3c4b4826c753a28237524afa95) | 0 | [PR 25](https://github.com/joeuser-max/python-14-studybot/pull/25) 動態連結與觸控 |
| `feature/final-note-ai-loop-ui-line-e2e` | [10b5fc5](https://github.com/joeuser-max/python-14-studybot/commit/10b5fc5c87bc6bbc5fe6f08a4e3b61a04d55f52b) | 0 | [PR 18](https://github.com/joeuser-max/python-14-studybot/pull/18) 逐題任務 |
| `feature/hsiao-data-ai` | [5537c03](https://github.com/joeuser-max/python-14-studybot/commit/5537c03eb490d1a58af209ffb73c1ac3d766279a) | 0 | [PR 1](https://github.com/joeuser-max/python-14-studybot/pull/1) 測試提交，正式內容見 [2e170c2](https://github.com/joeuser-max/python-14-studybot/commit/2e170c2ad0e02af198d7ea71307eeea1d074641a) |
| `feature/line-friend-demo` | [37b6162](https://github.com/joeuser-max/python-14-studybot/commit/37b61625a005daf11618752788e7d218dde63678) | 0 | [PR 19](https://github.com/joeuser-max/python-14-studybot/pull/19)、[PR 20](https://github.com/joeuser-max/python-14-studybot/pull/20) 與後續個人版，經 [PR 22](https://github.com/joeuser-max/python-14-studybot/pull/22) |
| `feature/onlynotonly-guided-dashboard-line-day` | [e118b22](https://github.com/joeuser-max/python-14-studybot/commit/e118b2257d54867c1abf54217892ebca8f48e67f) | 16 | [PR 6](https://github.com/joeuser-max/python-14-studybot/pull/6) 引導與一日模擬 |
| `feature/onlynotonly-integrate-btesting` | [2502e42](https://github.com/joeuser-max/python-14-studybot/commit/2502e42691f342695b9eadb39d77231df38a6fb1) | 0 | [PR 5](https://github.com/joeuser-max/python-14-studybot/pull/5) 整合 btesting |
| `feature/onlynotonly-visual-timesheet-progress` | [0677a26](https://github.com/joeuser-max/python-14-studybot/commit/0677a267a7d873ff8731eb8dfada1828bdfdb407) | 67 | [PR 11](https://github.com/joeuser-max/python-14-studybot/pull/11) 視覺化排程 |
| `feature/rich-demo-fixtures` | [97fbba8](https://github.com/joeuser-max/python-14-studybot/commit/97fbba82fb7d5c83a8211e4724d293b1e640527b) | 0 | [PR 16](https://github.com/joeuser-max/python-14-studybot/pull/16) 展示範例，後續接收 [PR 17](https://github.com/joeuser-max/python-14-studybot/pull/17) 至 [PR 20](https://github.com/joeuser-max/python-14-studybot/pull/20) |
| `feature/rolling-week-planner-ai-benchmark` | [df0dcc6](https://github.com/joeuser-max/python-14-studybot/commit/df0dcc6f45c3ba81bd5f97e51e33e0fa270e24d7) | 0 | [PR 14](https://github.com/joeuser-max/python-14-studybot/pull/14) 七日板、ICS 與教練 |
| `fix/onlynotonly-calendar-overlap-demo-data` | [c32ea27](https://github.com/joeuser-max/python-14-studybot/commit/c32ea27f9188f410f63ca80ba2460523cdd5c8d2) | 79 | [PR 13](https://github.com/joeuser-max/python-14-studybot/pull/13) 撞課提示 |
| `fix/onlynotonly-demo-task-edit-fragment` | [813152a](https://github.com/joeuser-max/python-14-studybot/commit/813152a4085efc08ed4d9f81b94df017531eb619) | 26 | [PR 8](https://github.com/joeuser-max/python-14-studybot/pull/8) 合併後仍有修復，對照 [PR 9](https://github.com/joeuser-max/python-14-studybot/pull/9) |
| `fix/onlynotonly-mac-quickstart` | [ba781f7](https://github.com/joeuser-max/python-14-studybot/commit/ba781f77ae26ff0df27ac1638fd480116038adcc) | 21 | [PR 7](https://github.com/joeuser-max/python-14-studybot/pull/7) 快速啟動 |
| `fix/onlynotonly-task-edit-ci-recovery` | [e337571](https://github.com/joeuser-max/python-14-studybot/commit/e337571305daaa3d16b2fe62ecbca6c665a135df) | 32 | [PR 9](https://github.com/joeuser-max/python-14-studybot/pull/9) 修復展示任務編輯 |
| `fix/onlynotonly-versioned-launch-onboarding` | [b2dcfad](https://github.com/joeuser-max/python-14-studybot/commit/b2dcfadf775fd158062dc7ebeb5ff023e85db563) | 78 | [PR 12](https://github.com/joeuser-max/python-14-studybot/pull/12) 啟動版本與引導 |
| `fix/restore-calendar-guided-line-demo` | [4af78de](https://github.com/joeuser-max/python-14-studybot/commit/4af78de8432147df17bbee49602cc757766eb22f) | 0 | [PR 15](https://github.com/joeuser-max/python-14-studybot/pull/15) 恢復檢視與引導 |
| `integrate/final-3.0-main` | [e617a28](https://github.com/joeuser-max/python-14-studybot/commit/e617a286fc726206766376ef70424cbb73db81f3) | 0 | [PR 22](https://github.com/joeuser-max/python-14-studybot/pull/22) Final 3.0 整合 |
| `integrate/v2-line-preference-final1` | [8d4062c](https://github.com/joeuser-max/python-14-studybot/commit/8d4062ca3b17b98eb79760d1f48bd8449ff7723f) | 0 | [PR 17](https://github.com/joeuser-max/python-14-studybot/pull/17) V2 與 LINE 功能整合 |
| `main` | [a129b8f](https://github.com/joeuser-max/python-14-studybot/commit/a129b8f71b0a9bf79c7ca2e29ad522d6f29f24fa) | 0 | 評分分支，整合前基準 |

## 如何複查

在已抓取完整歷史的 repo 執行下列指令。第一行檢查是否仍有未合入的遠端分支。第二行只列出這次相對於基準的檔案變更。若之後另有開發，請以這次整合 PR 的合併提交代替 `origin/main`。

```bash
git branch -r --no-merged origin/main
git diff --name-status a129b8f origin/main
git diff --stat 813152a e337571
git rev-parse 'a606e75^{tree}' 'be687f7^{tree}'
```
