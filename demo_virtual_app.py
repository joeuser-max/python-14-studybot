"""Local-only recording UI. Never start a Tunnel for this application."""
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

import streamlit as st
from week_board import render_week_board

st.set_page_config(page_title="ClassPulse | Virtual Demo", layout="wide")
st.title("ClassPulse｜Virtual Clock")
st.warning("加速錄影模式 · 虛構資料 · LINE 傳輸與 AI 回應為模擬 · 排程、對話、Worker 與進度處理為實際程式。")
ROOT = Path(__file__).resolve().parent
NOTE = "今天理解 MOSFET 通道形成。\n氧化層厚度為什麼影響臨界電壓？\n寄生電容為什麼限制高頻響應？"


def invoke(action, **kwargs):
    payload = {"action": action, **kwargs}
    if action != "reset":
        payload["state"] = st.session_state["virtual_result"]["state"]
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("CLASSPULSE_", "LINE_", "OPENAI_", "GEMINI_", "GOOGLE_API_", "AI_"))}
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable, str(ROOT / "demo_virtual_clock.py")],
            input=json.dumps(payload, ensure_ascii=False), text=True, encoding="utf-8",
            capture_output=True, cwd=ROOT, env=env, timeout=60, check=True)
        st.session_state["virtual_result"] = json.loads(p.stdout)
    except (subprocess.SubprocessError, ValueError):
        st.error("模擬子程序未完成；舊場景保留。請在 Terminal 執行測試檢查。")
        st.stop()


if "virtual_result" not in st.session_state:
    invoke("reset")
r = st.session_state["virtual_result"]
s = r["state"]
col, controls = st.columns([1, 3])
with col:
    st.metric("虛擬時間", datetime.fromisoformat(s["now"]).strftime("%m/%d %H:%M"))
    st.caption("下一則：" + (datetime.fromisoformat(r["next"]).strftime("%m/%d %H:%M")
                            if r["next"] else "尚未安排"))
with controls:
    buttons = st.columns(5)
    for i, minutes in enumerate((5, 15, 30)):
        if buttons[i].button(f"+{minutes} 分鐘"):
            invoke("advance", minutes=minutes)
            st.rerun()
    if buttons[3].button("下一個提醒", disabled=not r["next"]):
        invoke("next")
        st.rerun()
    if buttons[4].button("重設場景"):
        invoke("reset")
        st.session_state.pop("virtual_nonce", None)
        st.session_state["virtual_pref"] = False
        st.rerun()
if r["error"]:
    st.error(r["error"])

left, right = st.columns([1, 2])
with left:
    st.subheader("LINE｜模擬聊天室")
    with st.container(height=450):
        for msg in s["messages"]:
            with st.chat_message(msg["role"]):
                st.caption(msg["time"][11:16])
                st.write(msg["text"])
    with st.form("virtual_message", clear_on_submit=True):
        message = st.text_area("LINE 指令／筆記", placeholder="開啟提醒")
        if st.form_submit_button("送出") and message.strip():
            invoke("chat", text=message)
            st.rerun()
    choices = s["messages"][-1].get("choices", []) if s["messages"] else []
    if not s["messages"]:
        choices = ["開啟提醒"]
    for i, choice in enumerate(choices):
        if st.button(choice, key=f"virtual_reply_{i}"):
            invoke("chat", text=choice)
            st.rerun()
    if st.button("送出範例 MOSFET 筆記"):
        invoke("chat", text=NOTE)
        st.rerun()
    pending = [x for x in s["rows"]["reminders"] if x.get("progress_status") in
               ("awaiting_response", "awaiting_remaining_minutes")]
    for item in pending:
        tid = item["task_id"]
        if item["progress_status"] == "awaiting_response":
            cmds = [f"完成 {tid}", f"未完成 {tid}"]
        else:
            cmds = [f"剩餘 {tid} 15", f"取消回報 {tid}"]
        for cmd in cmds:
            if st.button(cmd, key=item["reminder_id"]+cmd):
                invoke("chat", text=cmd)
                st.rerun()
with right:
    st.subheader("七日規劃板｜實際拖曳元件")
    board = dict(r["board"], preference_mode=st.session_state.get("virtual_pref", False),
                 error=r["error"])
    action = render_week_board(board)
    if action and action.get("nonce") and action["nonce"] != st.session_state.get("virtual_nonce"):
        st.session_state["virtual_nonce"] = action["nonce"]
        if action["type"] in ("pref_begin", "pref_cancel"):
            st.session_state["virtual_pref"] = action["type"] == "pref_begin"
        else:
            invoke("board", board=action)
            if action["type"] == "fill":
                st.session_state["virtual_pref"] = False
        st.rerun()
st.subheader("進度與推播紀錄")
m = r["metrics"]
a,b,c = st.columns(3)
a.metric("任務完成", f"{m['completed']}/{m['total']}")
b.metric("LINE 回報完成率", f"{m['checkin_rate']}%" if m["checkin_rate"] is not None else "—")
c.metric("Focus XP", m["xp"])
st.dataframe(s["events"], use_container_width=True)
with st.expander("本次筆記與 AI 建議任務"):
    st.dataframe([{"課次": n.get("class_date"), "筆記": n.get("content"), "自評": n.get("progress")}
                  for n in s["rows"]["feedback"] if not n.get("demo_seed_version")])
    st.dataframe([{"任務": t["title"], "來源": t.get("source"), "狀態": t["status"],
                   "剩餘": t.get("remaining_minutes"), "期限": t["deadline"]}
                  for t in s["rows"]["tasks"] if not t.get("demo_seed_version")])
