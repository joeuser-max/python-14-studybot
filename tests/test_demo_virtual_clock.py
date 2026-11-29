"""Verify the accelerated full loop through the actual isolated subprocess."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "demo_virtual_clock.py"


def test_virtual_clock_closed_loop(tmp_path):
    # An existing store and credentials must never be used by this harness.
    sentinel = tmp_path / "events.json"
    sentinel.write_text('[{"sentinel": true}]', encoding="utf-8")
    env = dict(os.environ, CLASSPULSE_DATA_DIR=str(tmp_path),
               LINE_CHANNEL_ACCESS_TOKEN="must-not-use", GEMINI_API_KEY="must-not-use",
               PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    result = None

    def call(action, **kwargs):
        nonlocal result
        payload = {"action": action, **kwargs}
        if action != "reset":
            payload["state"] = result["state"]
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(payload),
                           capture_output=True, text=True, encoding="utf-8",
                           env=env, cwd=ROOT, timeout=60)
        assert p.returncode == 0, p.stderr
        result = json.loads(p.stdout)
        assert result["error"] == "", result["error"]
        return result

    call("reset")
    assert result["next"] is None
    call("chat", text="開啟提醒")
    assert result["next"].endswith("15:00:00+08:00")
    call("next")
    assert result["state"]["events"][-1]["kind"] == "class"
    call("chat", text="3")
    call("chat", text="同意AI整理")
    call("chat", text="今天學習 MOSFET。\n氧化層如何影響臨界電壓？\n寄生電容如何影響高頻？")
    call("chat", text="加入讀書任務")
    call("chat", text="加入讀書任務")
    tasks = [t for t in result["state"]["rows"]["tasks"] if t.get("source") == "ai_confirmed"
             and not t.get("demo_seed_version")]
    assert len(tasks) == 2
    a, b = [t["task_id"] for t in tasks]
    assert all(t["estimated_minutes"] == 30 for t in tasks)

    def place(tid, period):
        call("board", board={"type":"drop","task_id":tid,"date":"2026-11-29",
                             "period":period,"blocks":1,"duration_minutes":30})
    place(a, "7+")
    place(b, "8+")
    before = next(p for p in result["state"]["rows"]["plan"] if p["task_id"] == b)
    call("next")
    assert result["state"]["events"][-1]["kind"] == "study"
    call("next")
    assert result["state"]["events"][-1]["kind"] == "checkin"
    call("chat", text="未完成 " + a)
    call("chat", text="剩餘 " + a + " 15")
    rows = result["state"]["rows"]
    updated = next(t for t in rows["tasks"] if t["task_id"] == a)
    assert updated["remaining_minutes"] == 15 and updated["estimated_minutes"] == 30
    assert next(p for p in rows["plan"] if p["task_id"] == b) == before
    call("advance", minutes=60)
    call("chat", text="完成 " + b)
    assert next(t for t in result["state"]["rows"]["tasks"] if t["task_id"] == b)["status"] == "completed"
    sent = [x for x in result["state"]["rows"]["reminders"] if x["status"] == "sent"]
    assert len({x["reminder_id"] for x in sent}) == len(sent)
    call("reset")
    assert not result["state"]["events"]
    assert not result["state"]["messages"]
    assert sentinel.read_text(encoding="utf-8") == '[{"sentinel": true}]'
