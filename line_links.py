"""Append the currently configured, authenticated ClassPulse entry point."""
import os
import re
from urllib.parse import urlsplit

def web_link(text: str) -> str:
    # Only the authenticated personal service has this login route.
    if (os.getenv("CLASSPULSE_LINE_WEB_STAGING") != "1"
            or os.getenv("CLASSPULSE_FRIEND_E2E") != "1"
            or os.getenv("CLASSPULSE_PUBLIC_WEB") == "1"):
        return text
    origin = os.getenv("CLASSPULSE_WEB_ORIGIN", "").rstrip("/")
    try:
        parsed = urlsplit(origin)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username
                or parsed.password or parsed.path or parsed.query or parsed.fragment
                or any(c.isspace() for c in origin)):
            return text
    except ValueError:
        return text
    url = origin + "/auth/line/start?openExternalBrowser=1"
    if origin in text:
        return text
    # Navigation prompts, including wording which uses 網頁 or 行事曆
    # rather than the product name. Do not append to every ordinary reply.
    if not re.search(r"(?:請|可|再|之後|需要時|稍後|不妨).{0,35}(?:ClassPulse|網頁|網站|行事曆|待排區|待排盒|筆記庫|任務管理)|(?:ClassPulse|網頁|網站|行事曆|待排區|待排盒|筆記庫|任務管理).{0,24}(?:查看|確認|檢查|調整|安排|修改|重新排程|歸檔)|已重新安排至|任務保留在待排區", text, re.I):
        return text
    return text + "\n\n開啟 ClassPulse：\n" + url
