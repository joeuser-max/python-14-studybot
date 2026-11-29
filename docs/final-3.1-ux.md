# Final 3.1 — UX Refinement

- LINE 回覆與推播若引導到 ClassPulse／網頁／行事曆，附上目前已設定的 HTTPS LINE Login 入口。URL 取自執行中環境，換 Tunnel 後不需要修改程式；仍需原有 LINE 身份驗證。不會向普通離線 Mock 附上虛構網址。
- 個人 LINE 網頁只顯示真實提醒授權狀態與 LINE 指令；隱藏舊版模擬開關。課後 AI 仍逐次同意。
- 七日板以 Pointer Events 統一滑鼠與觸控拖曳，半小時格座標定位、Ghost Block、衝突/期限提示、邊緣自動捲動。點選卡片再點時間格仍支援；保留待排卡長度調整、已排方塊伸縮、綠色畫筆及七日排程規則。
- 後端 Week Planner 仍是最終驗證者；前端預覽不是繞過驗證或保證寫入成功。
- 不修改資料格式、LINE 授權、Worker 的時間條件、正式資料、金鑰或 Tunnel。

## 驗收

1. pytest（含動態 URL、無效網址及重複網址測試）。
2. Chromium 桌面滑鼠拖曳/伸縮、綠格、一鍵安排，手機大小 Chromium 的實際 CDP touch drag / tap-to-place。
3. Mac 實機：原本登入帳號，輸入筆記→確認疑問→點附加連結，驗證新 Tunnel 入口；Safari/iPhone 實機拖曳及點選放置，嘗試跨日與衝突目標，確認其他任務保持不動。
4. CI 通過後才考慮部署；現有 staging worktree 不直接改動。若需要更新，停止自有 launcher 後確認乾淨 worktree 和本機資料備份，再切換版本及驗證服務。不要修改 .env、清除資料或覆寫 legacy Flask。真實手機/外部 API 驗收須由使用者實機進行。
