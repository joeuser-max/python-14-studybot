import pytest
from line_links import web_link

@pytest.fixture
def personal(monkeypatch):
    monkeypatch.setenv("CLASSPULSE_LINE_WEB_STAGING", "1")
    monkeypatch.setenv("CLASSPULSE_FRIEND_E2E", "1")
    monkeypatch.setenv("CLASSPULSE_PUBLIC_WEB", "0")
    monkeypatch.setenv("CLASSPULSE_WEB_ORIGIN", "https://one.example.com/")

@pytest.mark.parametrize("message", [
    "請至 ClassPulse 確認安排。", "所有疑問已處理，可至 ClassPulse 任務管理查看紫色任務。",
    "請至網頁核對任務及排程。", "找不到關聯的課後筆記，請從 ClassPulse 筆記庫查看。",
    "已記錄剩餘 15 分鐘；目前無合法時段，任務保留在待排區。",
])
def test_navigation(personal, message, monkeypatch):
    result = web_link(message)
    assert result.endswith("https://one.example.com/auth/line/start?openExternalBrowser=1")
    assert web_link(result) == result
    monkeypatch.setenv("CLASSPULSE_WEB_ORIGIN", "https://two.example.com")
    assert "https://two.example.com/auth/line/start" in web_link(message)

def test_no_unneeded_link(personal, monkeypatch):
    assert web_link("請輸入理解程度 1–5") == "請輸入理解程度 1–5"
    message = "請前往 ClassPulse"
    monkeypatch.setenv("CLASSPULSE_PUBLIC_WEB", "1")
    assert web_link(message) == message

@pytest.mark.parametrize("origin", ["", "http://localhost:8502", "https://one.example.com/path",
                                   "https://user:pass@example.com", "https://[broken"])
def test_invalid_origin(personal, monkeypatch, origin):
    monkeypatch.setenv("CLASSPULSE_WEB_ORIGIN", origin)
    assert web_link("請前往 ClassPulse") == "請前往 ClassPulse"
