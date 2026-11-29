# ClassPulse — Virtual Clock 錄影模式（獨立分支）

這個錄影工具不取代 Final 3.0，亦不應合併至 main 作為正式服務。它使用實際個人提醒 Worker、LINE 對話狀態機、筆記疑問轉任務、七日拖排及進度回報邏輯；僅以虛擬時間、虛構身份、Mock AI 與模擬傳輸替代外部依賴。每次操作由獨立子程序處理，在新的暫存目錄重建該瀏覽器 session 的虛構場景，操作後清理暫存檔。重設場景不接觸現有資料。不要複製 .env 或正式資料，不要為此開 Tunnel 或變更 LINE Console。

## Mac：保持原本 staging 與 Flask 不動，另開 Terminal

```bash
cd "$HOME/classpulse-staging"
git fetch origin feature/demo-virtual-clock
git worktree add --detach "$HOME/classpulse-demo-virtual" FETCH_HEAD
cd "$HOME/classpulse-demo-virtual"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q tests/test_demo_virtual_clock.py
.venv/bin/python -m streamlit run demo_virtual_app.py --server.address 127.0.0.1 --server.port 8503
```

Open http://127.0.0.1:8503. Keep this separate from the real web app on port 8502. If 8503 is occupied, choose an unused local port. Use Ctrl+C to stop only this app.

## 錄影劇本

1. Reset → 顯示虛擬 11/29 14:55、中央大學風格七日板。
2. 點「開啟提醒」，下一個提醒應為 15:00。
3. 點「下一個提醒」→ 課後模擬推播。
4. 自評 3 → 同意 AI 整理 → 送出範例 MOSFET 筆記 → 逐題加入讀書任務。
5. 拖曳新生成的兩張 AI 建議任務（紫色），例如 15:30–16:00、16:30–17:00。若要錄製伸縮、綠色偏好及一鍵安排，建議另外重設場景後拍攝，避免改動已排定的錄影任務。
6. 下一個提醒 → 開始讀書；再按下一個提醒 → 結束回報。回覆未完成及剩餘 15 分鐘。確認原始估時及另一張任務不受影響。
7. 跳到後續已排定時段開始、結束；回覆完成，查看進度統計。自動續排時間以實際排程器結果為準。
8. 可重設後再次拍攝。顯示的「模擬推播」不能當作真實手機送達的證據。另用現有正式環境錄真實 LINE Login、手機通知、Gemini、ICS、同儕模板、Worker status 等素材。

## 邊界

- 此版本是離線加速錄影模式，不是真實 LINE 或付費模型的加速模式；不會向手機推播。
- 真實 LINE 加速另需獨立測試 OA、資料及路由；不可使用正式版的 token、修改其 webhook 或與既有 Worker 競爭。
- 虛擬日曆固定從 2026-11-29 14:55 開始，控制時間不改變 OS clock；子程序採真正的生產流程驗證但模擬 transport／AI。
- 測試涵蓋核心閉環與原始資料 sentinel；不代表所有 UI 操作或真實外部整合已驗收。
