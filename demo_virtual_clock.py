"""Offline accelerated recording harness. Execute ONLY as a fresh subprocess.

Production worker, dialogue and planner logic are reused; network transport,
model output and the authenticated principal are simulated. No existing store
is opened, no system clock is changed, no LINE or AI request can be sent.
"""
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack

UID = "lineuser_000000000001"
SUBJECT = "U" + "0" * 32
START = "2026-11-29T14:55:00+08:00"
NOTE = "今天理解 MOSFET 通道形成。\n氧化層厚度為什麼影響臨界電壓？\n寄生電容為什麼限制高頻響應？"


def run(request):
    # This function is only used in the child process. Never import .env.
    import dotenv
    with tempfile.TemporaryDirectory(prefix="classpulse-virtual-") as root, ExitStack() as stack:
        stack.enter_context(patch.object(dotenv, "load_dotenv", return_value=False))
        for k in list(os.environ):
            if k.startswith(("CLASSPULSE_", "LINE_", "OPENAI_", "GEMINI_", "GOOGLE_API_", "AI_")):
                os.environ.pop(k)
        os.environ["CLASSPULSE_DATA_DIR"] = root
        os.environ.update(CLASSPULSE_FRIEND_AUTO_PUSH="1", CLASSPULSE_FRIEND_PROGRESS_SYNC="1",
                          CLASSPULSE_FRIEND_AI_SYNC="1")
        import socket
        def deny(*args, **kwargs):
            raise RuntimeError("External network forbidden in Virtual Demo")
        stack.enter_context(patch.object(socket.socket, "connect", deny))
        stack.enter_context(patch.object(socket.socket, "connect_ex", deny))
        import storage
        import line_bot
        import line_official_bridge as bridge
        import line_personal_auto_worker as auto
        import line_personal_class_worker as classes
        import line_personal_study_worker as study
        import line_study_ai
        import note_tasks
        import week_planner as planner
        import schedule_preferences as prefs
        from demo_data import sample_records
        from study_metrics import personal_metrics
        if storage.DATA_DIR != Path(root).resolve() or storage.is_demo_storage():
            raise RuntimeError("Refusing non-isolated storage")
        def isolated(*args, **kwargs):
            if storage.DATA_DIR != Path(root).resolve():
                raise RuntimeError("Simulation escaped temporary data directory")
        # Bypass only the live-credential preflight INSIDE this isolated child;
        # owner checks, time windows, deduplication, planner and feedback remain real.
        for module in (auto, classes, study):
            stack.enter_context(patch.object(module, "require_config", isolated))
        action = request.get("action", "reset")
        state = request.get("state")
        if action == "reset":
            now = datetime.fromisoformat(START)
            rows = sample_records(now)
            for name, records in rows.items():
                for row in records:
                    row["user_id"] = UID
                    row["demo_seed_version"] = 1
            rows["users"] = [{"user_id": UID, "line_user_id": SUBJECT,
                              "demo_status": "seeded_pending_auth", "demo_seed_version": 1,
                              "reminders_enabled": False, "study_reminders_enabled": False,
                              "ai_after_class_enabled": False}]
            rows["events"].append({"event_id": "virtual_mos", "user_id": UID,
                "title": "半導體元件物理（Demo）", "weekday": now.isoweekday(),
                "start_time": "14:00", "end_time": "15:00", "offset_minutes": 0,
                "event_type": "class", "prompt_template": "class_feedback", "enabled": True})
            # No fictitious historical reminders presented as this run's deliveries.
            rows["reminders"] = []
            state = {"now": START, "rows": rows, "messages": [], "events": [], "seq": 0}
        elif not isinstance(state, dict):
            raise ValueError("Reset the demo first")
        now = datetime.fromisoformat(state["now"]).astimezone(storage.TZ)
        for name in storage.FILES:
            storage.save_json(storage.data_path(name), state["rows"].get(name, []))
        clock = [now]
        class FixedDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return clock[0].astimezone(tz) if tz else clock[0].replace(tzinfo=None)
        stack.enter_context(patch.object(bridge, "datetime", FixedDatetime))
        def log(role, text, choices=None):
            state["messages"].append({"role": role, "text": text,
                "time": clock[0].isoformat(timespec="minutes"), "choices": choices or []})
        def reply(token, text, choices=None):
            log("assistant", text.replace("Google Gemini API（免費方案資料可能被用於改善產品）",
                                          "Mock AI（離線，不傳送資料）"), choices)
        def push(user, reminder, text):
            if user.get("user_id") != UID:
                raise RuntimeError("Only fictional recipient allowed")
            log("assistant", "【模擬推播】" + text)
            return True
        def mock_ai(feedback, title):
            questions = note_tasks.extract_questions(feedback)
            return {"summary": "【Mock AI】" + title + "：整理自評與原始筆記。",
                    "key_points": [feedback["content"].splitlines()[0][:200]],
                    "unresolved_questions": questions, "topic_tags": ["示範", "複習"],
                    "suggested_task": "逐題釐清筆記疑問", "estimated_minutes": 30}
        stack.enter_context(patch.object(line_bot, "reply_line_message", reply))
        stack.enter_context(patch.object(line_bot, "organize_class_feedback", mock_ai))
        stack.enter_context(patch.object(line_study_ai, "organize_class_feedback", mock_ai))
        stack.enter_context(patch.object(bridge, "ai_is_configured", return_value=True))
        stack.enter_context(patch.object(bridge, "ai_provider", return_value="gemini"))
        for module in (classes, study):
            stack.enter_context(patch.object(module, "push_line_message", push))

        def tick():
            for kind, status in auto.tick(clock[0]):
                state["events"].append({"time": clock[0].isoformat(timespec="minutes"),
                                        "kind": kind, "status": status})
        def next_due():
            sent = {r.get("reminder_id") for r in storage.load_json(storage.data_path("reminders"))
                    if r.get("status") == "sent"}
            due = [s["due"] for s in classes.occurrences(clock[0], automatic=True)
                   if s["due"] >= clock[0]]
            for s in study.sessions(clock[0], checkin=True, automatic=True):
                if s["reminder_id"] not in sent and s["start"] >= clock[0]:
                    due.append(s["start"])
                end = s["start"] + timedelta(minutes=s["minutes"])
                if s["reminder_id"] in sent and "checkin_"+s["reminder_id"] not in sent and end >= clock[0]:
                    due.append(end)
            return min(due) if due else None

        error = ""
        try:
            if action == "chat":
                value = str(request["text"]).strip()
                if not value or len(value) > 2000:
                    raise ValueError("請輸入 1–2000 字的虛構內容")
                state["seq"] += 1
                log("user", value)
                event = {"type": "message", "mode": "active", "source": {"type": "user", "userId": SUBJECT},
                         "webhookEventId": f"virtual_{state['seq']}", "replyToken": "virtual",
                         "message": {"type": "text", "text": value}}
                if not bridge.handle_personal_note(event):
                    log("assistant", "此指令不屬於目前的個人對話狀態；不轉送 Legacy。")
            elif action in ("advance", "next"):
                target = next_due() if action == "next" else now + timedelta(minutes=int(request["minutes"]))
                if target is None or not now <= target <= now + timedelta(days=7):
                    raise ValueError("沒有七日內的下一個提醒，請先開啟提醒或安排新任務")
                # Process each due event before reaching the destination, rather than
                # scanning every empty minute of a multi-day jump.
                tick()
                while clock[0] < target:
                    due = next_due()
                    step = due if due and due > clock[0] else (clock[0] + timedelta(minutes=1) if due else target)
                    clock[0] = min(step, target)
                    tick()
            elif action == "board":
                a = request["board"]
                kind = a["type"]
                if kind == "drop":
                    planner.place_manual(UID, a["task_id"], a["date"], a["period"],
                        int(a["blocks"]), now, duration_minutes=int(a.get("duration_minutes") or int(a["blocks"])*60))
                elif kind == "resize":
                    planner.set_task_minutes(UID, a["task_id"], int(a.get("minutes") or int(a["blocks"])*60))
                elif kind == "resize_scheduled":
                    planner.resize_scheduled(UID, a["task_id"], int(a["minutes"]), now)
                elif kind == "unplace":
                    planner.unplace(UID, a["task_id"])
                elif kind == "pref_clear":
                    prefs.clear_preferences(UID)
                elif kind == "pref_paint":
                    prefs.mark_preferences(UID, a["cells"], a["enabled"], now)
                elif kind == "fill":
                    planner.fill_remaining(UID, now)
                else:
                    raise ValueError("此錄影面板不提供外部事件編輯")
            elif action != "reset":
                raise ValueError("未知的 Demo 操作")
        except (storage.DataError, ValueError, KeyError) as exc:
            error = str(exc)
        now = clock[0]
        state["now"] = now.isoformat()
        state["rows"] = {name: storage.load_json(storage.data_path(name)) for name in storage.FILES}
        due = next_due()
        return {"state": state, "board": planner.board_payload(UID, now),
                "next": due.isoformat() if due else None,
                "metrics": personal_metrics(state["rows"]["tasks"], state["rows"]["reminders"], UID),
                "error": error}


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False))
