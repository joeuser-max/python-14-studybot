"""瀏覽器端 smoke test：確認真正顯示 7 × 16，並能手動拖入與一鍵填滿。

只在 CI 安裝 playwright；不影響使用者執行 app.py 的依賴。
"""
from __future__ import annotations

import os
import tempfile
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8511"


def wait_for_server():
    for _ in range(60):
        try:
            with urllib.request.urlopen(URL + "/_stcore/health", timeout=2) as response:
                if response.status == 200:
                    return
        except OSError:
            pass
        time.sleep(0.5)
    raise RuntimeError("Streamlit 未在預期時間內啟動")


def main():
    output_dir = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())
    log_path = output_dir / "classpulse-ui-smoke-server.log"
    with log_path.open("w", encoding="utf-8") as log:
        server = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "app.py",
             "--server.headless=true", "--server.port=8511",
             "--server.fileWatcherType=none"],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            wait_for_server()
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                try:
                    page.goto(URL, wait_until="domcontentloaded")
                    # The 16×7 matrix must exist in the browser, not merely in Python data.
                    expect(page.locator(".matrix .cell")).to_have_count(224, timeout=25000)
                    expect(page.locator(".matrix .period")).to_have_count(16)
                    expect(page.locator(".matrix .hdr")).to_have_count(8)

                    # The previous day/week/month views must remain usable.
                    # streamlit-calendar renders FullCalendar inside a component
                    # iframe. The visible heading + mounted iframe verify each
                    # selected mode without querying across iframe boundaries.
                    for label in ("週", "月", "日"):
                        page.get_by_text(label, exact=True).first.click()
                        expect(page.get_by_role("heading", name=label + "行事曆", exact=True)).to_be_visible(timeout=25000)
                        expect(page.locator("iframe")).not_to_have_count(0, timeout=25000)
                    page.get_by_text("七日拖排", exact=True).first.click()
                    expect(page.locator(".matrix .cell")).to_have_count(224, timeout=25000)

                    # The guided route and LINE mock must be discoverable as tabs.
                    page.get_by_role("tab", name="操作引導").click()
                    expect(page.get_by_text("引導式操作｜從課表到 AI 建議")).to_be_visible()
                    # Step 4 must launch the preference painting phase, not run
                    # the old direct greedy fill behind the user's back.
                    for target_step in (2, 3, 4):
                        page.get_by_role("button", name="下一步").click()
                        # Streamlit reruns asynchronously after each click; don't
                        # send the next action before the prior step is rendered.
                        expect(page.get_by_text(
                            f"第 {target_step}／5 步", exact=False
                        )).to_be_visible(timeout=25000)
                    expect(page.get_by_role("button", name="開始設定綠色偏好（尚不自動排程）")).to_be_visible()
                    page.get_by_role("button", name="開始設定綠色偏好（尚不自動排程）").click()
                    page.get_by_role("tab", name="行事曆與拖排").click()
                    expect(page.get_by_role("tab", name="行事曆與拖排")).to_have_attribute("aria-selected","true",timeout=25000)
                    expect(page.locator(".matrix .cell")).to_have_count(224,timeout=25000)
                    expect(page.get_by_role("button", name="確認偏好並一鍵安排")).to_be_visible(timeout=25000)
                    # Here we are still in normal mode, with an empty local
                    # fresh dataset. The 8 demo cards appear only AFTER demo
                    # mode is explicitly switched on later in this test.
                    expect(page.locator(".cards .card")).to_have_count(0, timeout=25000)
                    page.get_by_role("button", name="保留偏好，暫不排程").click()
                    expect(page.get_by_role("button", name="一鍵安排：標記綠色偏好")).to_be_visible()

                    # Demo starts as a populated timetable, with both pre-planned and still draggable work.
                    page.get_by_text("展示模式（使用獨立的範例資料）", exact=False).click()
                    expect(page.locator(".cards .card")).to_have_count(8, timeout=25000)
                    expect(page.locator(".event.study")).to_have_count(3, timeout=25000)
                    expect(page.locator(".event.course")).to_have_count(14, timeout=25000)
                    expect(page.locator(".event.external")).to_have_count(3, timeout=25000)

                    # LINE chat bubbles + guided quick replies must be fully actionable.
                    page.get_by_role("tab", name="LINE 一日 Mock").click()
                    expect(page.get_by_text("LINE 一日 Mock｜一整天的提醒、互動與回饋")).to_be_visible()
                    expect(page.get_by_role("heading", name="LINE 虛擬對話｜按鈕引導式補筆記")).to_be_visible()
                    page.get_by_role("button", name="補筆記", exact=True).click()
                    page.get_by_role("button", name="星期一", exact=True).click()
                    page.get_by_role("button", name="09:00–11:00｜固態物理").click()
                    page.get_by_role("button", name="3", exact=True).click()
                    page.get_by_label("輸入要傳送的課堂筆記或疑問").fill(
                        "今天學到能帶圖，但還不熟悉費米能階與溫度的關係。")
                    page.get_by_role("button", name="傳送筆記").click()
                    expect(page.get_by_text("【Mock AI，並未呼叫模型】", exact=False)).to_be_visible()
                    page.get_by_role("button", name="只保留筆記").click()
                    expect(page.get_by_text("保留筆記，不建立新任務", exact=False)).to_be_visible()
                    page.get_by_role("button", name="重設 LINE 虛擬對話").click()
                    expect(page.get_by_role("button", name="補筆記", exact=True)).to_be_visible()
                    expect(page.get_by_text("本日提醒事件時間軸（可選）")).to_have_count(0)

                    page.get_by_role("tab", name="行事曆與拖排").click()
                    expect(page.locator(".cards .card")).to_have_count(8, timeout=25000)
                    print("瀏覽器已通過：LINE 六步引導、Mock 筆記與重設", flush=True)

                    # 224 half-hour cells with 16 official hourly period headers.
                    expect(page.locator(".matrix .cell")).to_have_count(224)
                    # Resize a pending card by dragging its right-hand handle.
                    grip = page.locator(".cards .card").first.locator(".grip")
                    grip.scroll_into_view_if_needed()
                    bounds = grip.bounding_box()
                    assert bounds is not None
                    center_x = bounds["x"] + bounds["width"] / 2
                    center_y = bounds["y"] + bounds["height"] / 2
                    page.mouse.move(center_x, center_y)
                    page.mouse.down()
                    page.mouse.move(center_x + 39, center_y, steps=6)
                    page.mouse.up()
                    expect(page.locator(".cards .card").first).to_contain_text(
                        "2 節", timeout=25000)
                    # Resizing commits to JSON and re-mounts the two-way component.
                    # Give Streamlit time to complete the remount before starting a
                    # new physical drag; otherwise the drag begins on a stale node.
                    page.wait_for_timeout(1000)

                    # 11:00–13:00 on T+1 is free in every weekday of the
                    # standard fixture and inside every pending task deadline.
                    # A weekend-only target can exceed a five-day deadline.
                    source_locator = page.locator(".cards .card").first
                    source_locator.evaluate("(el) => el.scrollIntoView({block:'center', inline:'nearest'})")
                    page.wait_for_timeout(300)
                    dates = page.locator(".matrix .cell[data-clock='08:00']").evaluate_all(
                        "(cells) => cells.map(c => c.dataset.date)")
                    target_day = dates[1]
                    target_locator = page.locator(f".matrix .cell[data-date='{target_day}'][data-clock='11:00']")
                    page.evaluate("""() => {
                      window.__cpDragTrace = [];
                      for (const type of ["pointerdown","pointerup","pointercancel"]) {
                        document.addEventListener(type, event => {
                          const first = event.composedPath()[0];
                          window.__cpDragTrace.push(type + ":" + String(first && first.className));
                        }, true);
                      }
                    }""")
                    source = source_locator.bounding_box()
                    target = target_locator.bounding_box()
                    assert source is not None and target is not None
                    sx, sy = source["x"] + 17, source["y"] + source["height"] / 2
                    tx, ty = target["x"] + target["width"] / 2, target["y"] + target["height"] / 2
                    assert 0 < sy < 900 and 0 < ty < 900, (source,target)
                    page.mouse.move(sx, sy)
                    page.mouse.down()
                    page.mouse.move(sx + 15, sy + 8, steps=4)
                    expect(page.locator(".drag-source")).to_have_count(1, timeout=5000)
                    page.mouse.move(tx, ty, steps=18)
                    expect(page.locator(".drop-preview")).to_be_visible(timeout=5000)
                    assert page.locator(".drop-preview.invalid").count() == 0, page.locator(".drop-preview").inner_text()
                    page.mouse.up()
                    page.wait_for_timeout(900)
                    print("Pointer drag trace:", page.evaluate("window.__cpDragTrace"), flush=True)
                    problems = page.get_by_text("規劃操作未儲存：", exact=False).all_text_contents()
                    assert not problems, "排程操作被後端拒絕：" + " ; ".join(problems)
                    expect(page.locator(".cards .card")).to_have_count(7, timeout=25000)
                    expect(page.locator(".event.study")).to_have_count(4)

                    # Resize an ALREADY placed block using its bottom drag handle,
                    # not by moving it back to pending. The task count stays four.
                    placed_handle=page.locator(".event.study").first.locator(".resize-handle")
                    expect(placed_handle).to_be_visible(timeout=25000)
                    placed_handle.scroll_into_view_if_needed()
                    hb=placed_handle.bounding_box()
                    assert hb is not None
                    hx,hy=hb["x"]+hb["width"]/2,hb["y"]+hb["height"]/2
                    page.mouse.move(hx,hy)
                    page.mouse.down()
                    page.mouse.move(hx,hy+25,steps=6)
                    page.mouse.up()
                    expect(page.locator(".event.study")).to_have_count(4,timeout=25000)
                    assert not page.get_by_text("規劃操作未儲存：", exact=False).all_text_contents()

                    # 一鍵安排先顯示綠色畫筆，不得立刻填入其他待排任務。
                    page.get_by_role("button", name="一鍵安排：標記綠色偏好").click()
                    expect(page.locator(".cards .card")).to_have_count(7, timeout=25000)
                    expect(page.get_by_role("button", name="確認偏好並一鍵安排")).to_be_visible()
                    # The top row T+3 / 08:00 has no fixed classes or existing
                    # study schedule in the demonstration fixture.
                    green_day = dates[3]
                    page.locator(f".matrix .cell[data-date='{green_day}'][data-clock='08:00']").click()
                    expect(page.locator(".matrix .cell.preferred")).to_have_count(2, timeout=25000)
                    # Confirm triggers automatic fill; manually placed task stays untouched.
                    page.get_by_role("button", name="確認偏好並一鍵安排").click()
                    expect(page.locator(".cards .card")).to_have_count(0, timeout=25000)
                    expect(page.locator(".event.study")).to_have_count(11)

                    # End-to-end UI: a source note question becomes a separately
                    # confirmed purple task, and only THEN appears in the drag deck.
                    page.get_by_role("tab", name="任務管理").click()
                    expect(page.get_by_role("heading",
                        name="AI：從課後疑問逐項建立複習任務")).to_be_visible()
                    page.get_by_role("button",
                        name="確認新增到紫色待排區").first.click()
                    page.get_by_role("tab", name="行事曆與拖排").click()
                    expect(page.locator(".cards .card.ai")).to_have_count(1,timeout=25000)
                    expect(page.locator(".cards .card.ai")).to_contain_text("30 分鐘")

                    # Mobile-sized Chromium touch context: use real CDP touch
                    # events, not HTML5 drag_to or a fabricated backend request.
                    mobile = browser.new_page(viewport={"width": 430, "height": 1000},
                                              has_touch=True, is_mobile=True, device_scale_factor=1)
                    try:
                        mobile.on("pageerror", lambda exc: errors.append(str(exc)))
                        mobile.goto(URL, wait_until="domcontentloaded")
                        expect(mobile.locator(".matrix .cell")).to_have_count(224, timeout=25000)
                        mobile.get_by_text("展示模式（使用獨立的範例資料）", exact=False).click()
                        mobile.get_by_role("button", name="重設展示資料").click()
                        expect(mobile.locator(".cards .card")).to_have_count(8, timeout=25000)
                        mobile.locator(".cards .card").first.evaluate("(el) => el.scrollIntoView({block:'center',inline:'nearest'})")
                        mobile.wait_for_timeout(400)
                        src = mobile.locator(".cards .card").first.bounding_box()
                        # DOM order is date then half-hour inside each period.
                        # nth(1) is TODAY 08:30, not tomorrow 08:00.
                        mobile_days = mobile.locator(".matrix .cell[data-clock='08:00']").evaluate_all(
                            "(cells) => cells.map(c => c.dataset.date)")
                        touch_target = mobile.locator(f".matrix .cell[data-date='{mobile_days[1]}'][data-clock='08:00']")
                        assert "past" not in (touch_target.get_attribute("class") or "").split()
                        dst = touch_target.bounding_box()
                        assert src is not None and dst is not None
                        x1, y1 = src["x"] + 16, src["y"] + src["height"]/2
                        x2, y2 = dst["x"] + dst["width"]/2, dst["y"] + dst["height"]/2
                        assert 0 < x1 < 430 and 0 < x2 < 430 and 0 < y1 < 1000 and 0 < y2 < 1000, (src, dst)
                        cdp = mobile.context.new_cdp_session(mobile)
                        cdp.send("Input.dispatchTouchEvent", {"type":"touchStart",
                            "touchPoints":[{"x":x1,"y":y1}]})
                        for i in range(1, 16):
                            cdp.send("Input.dispatchTouchEvent", {"type":"touchMove",
                                "touchPoints":[{"x":x1+(x2-x1)*i/15,"y":y1+(y2-y1)*i/15}]})
                        expect(mobile.locator(".drop-preview")).to_be_visible(timeout=5000)
                        assert mobile.locator(".drop-preview.invalid").count() == 0, mobile.locator(".drop-preview").inner_text()
                        cdp.send("Input.dispatchTouchEvent", {"type":"touchEnd","touchPoints":[]})
                        expect(mobile.locator(".cards .card")).to_have_count(7, timeout=25000)
                        expect(mobile.locator(".event.study")).to_have_count(4)
                        # Tap-to-place remains available after a normal rerender.
                        mobile.locator(".cards .card").first.tap()
                        expect(mobile.locator(".selection-hint")).to_be_visible()
                        # The next task may need more than 60 minutes; noon
                        # on T+2 is free for up to two hours in this fixture.
                        mobile.locator(f".matrix .cell[data-date='{mobile_days[2]}'][data-clock='11:00']").tap()
                        expect(mobile.locator(".cards .card")).to_have_count(6, timeout=25000)
                        expect(mobile.locator(".event.study")).to_have_count(5)
                        print("Mobile Chromium: touch drag and tap-to-place passed", flush=True)
                    except Exception:
                        mobile.screenshot(path=str(output_dir / "classpulse-ui-smoke-failure.png"), full_page=True)
                        raise
                    finally:
                        mobile.close()

                    assert not errors, "JavaScript errors: " + "; ".join(errors)
                    print("通過：日週月檢視、五步引導、LINE 一日 Mock、七日拖排與一鍵填滿")
                except Exception:
                    if not (output_dir / "classpulse-ui-smoke-failure.png").exists():
                        page.screenshot(path=str(output_dir / "classpulse-ui-smoke-failure.png"), full_page=True)
                    raise
                finally:
                    browser.close()
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
            if log_path.exists() and server.returncode not in (0, -15):
                print(log_path.read_text(encoding="utf-8")[-10000:])


if __name__ == "__main__":
    main()
