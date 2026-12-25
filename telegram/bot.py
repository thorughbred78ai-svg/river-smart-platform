#!/usr/bin/env python3
"""Telegram query/push example for river-smart-platform (demo).

Standard library only. The bot token is read from the environment and is
never stored in this repository. Only chat IDs listed in
TELEGRAM_ALLOWED_CHAT_IDS may query data or subscribe to pushes.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = os.environ.get("RIVER_API_BASE", "http://127.0.0.1:8900").rstrip("/")
STATE_PATH = Path(os.environ.get("TELEGRAM_STATE_PATH", "telegram_subscriptions.json"))
PUSH_INTERVAL_SECS = int(os.environ.get("TELEGRAM_PUSH_INTERVAL_SECS", "1800"))
MAX_MESSAGE = 3900

HELP = """河川智慧營運管理平台（示範） / River smart platform (demo)
/health - 平台狀態
/cases [關鍵字] - 案件清單（已存檔狀態）
/open - 未結案件
/pending - AI 待確認案件
/subscribe [關鍵字] - 訂閱新案件推播
/unsubscribe - 取消訂閱
/subscriptions - 查看訂閱
/id - 顯示 chat id（設定白名單用）
也可直接輸入：案件、未結
示範平台僅公開／合成資料；封閉、警示、派工、結案均由授權人員確認。"""
ALIASES = {"案件": "/cases", "未結": "/open"}

PUSH_HEADING = "🔔 新案件"


def format_health(data: dict[str, Any]) -> str:
    return f"📊 河川智慧營運管理平台（示範）\n狀態：{data.get('status', '?')}｜服務：{data.get('service', '?')}"


def load_cases() -> list[dict[str, Any]] | None:
    """Return saved cases, or None when no state has been saved yet (404)."""
    try:
        data = api_get("/api/state")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    cases = data.get("cases")
    return cases if isinstance(cases, list) else []


def format_case(case: dict[str, Any]) -> str:
    level = {"H": "高", "M": "中", "L": "低"}.get(str(case.get("lv", "")), str(case.get("lv", "")))
    lines = [f"📋 {case.get('id', '')} {case.get('t', '')}｜{case.get('st', '')}｜{level}風險"]
    if case.get("loc"):
        lines.append(f"位置：{case['loc']}")
    if case.get("src"):
        lines.append(f"來源：{case['src']}")
    return "\n".join(lines)


def format_cases(cases: list[dict[str, Any]] | None, heading: str) -> str:
    if cases is None:
        return f"{heading}\n尚無已存檔狀態：請先在平台網頁操作並存檔（後端僅持久化前端狀態，內建示範案件不在後端）。"
    if not cases:
        return f"{heading}\n查無符合案件。"
    body = "\n\n".join(format_case(c) for c in cases[:5])
    return clip(f"{heading}（共 {len(cases)} 件，顯示 {min(5, len(cases))} 件）\n\n{body}")


def fetch_items(keyword: str = "") -> list[dict[str, Any]]:
    cases = load_cases() or []
    items = []
    for case in cases:
        text = format_case(case)
        if keyword and keyword not in text:
            continue
        items.append({"id": str(case.get("id", "")), "text": text})
    return [item for item in items if item["id"]]


def handle_command(command: str, arg: str) -> str | None:
    if command == "/health":
        return format_health(api_get("/api/health"))
    if command in {"/cases", "/open", "/pending"}:
        cases = load_cases()
        if cases is not None:
            if command == "/open":
                cases = [c for c in cases if c.get("st") != "已結案"]
            elif command == "/pending":
                cases = [c for c in cases if c.get("st") == "待確認"]
            elif arg:
                cases = [c for c in cases if arg in format_case(c)]
        heading = {"/cases": "📋 案件清單", "/open": "📋 未結案件", "/pending": "📋 AI 待確認案件"}[command]
        return format_cases(cases, heading)
    return None


def format_sample() -> str:
    return format_case({"id": "C101", "t": "自行車道坑洞", "loc": "基隆河-02", "lv": "H", "st": "已派工"})


def self_test_extra() -> None:
    assert "自行車道坑洞" in format_sample()
    assert "尚無已存檔" in format_cases(None, "案件")


def dry_run() -> str:
    return format_health(api_get("/api/health")) + "\n\n" + format_cases(load_cases(), "📋 案件清單")


def allowed_chat_ids() -> set[str]:
    raw = os.environ.get("TELEGRAM_ALLOWED_CHAT_IDS", "")
    return {part.strip() for part in raw.split(",") if part.strip()}


def is_authorized(chat_id: Any) -> bool:
    return str(chat_id) in allowed_chat_ids()


def api_get(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    url = API_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return json.loads(resp.read().decode("utf-8"))


def clip(text: str) -> str:
    return text if len(text) <= MAX_MESSAGE else text[: MAX_MESSAGE - 20] + "\n…（已截斷）"


def load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {"subscriptions": {}}
    try:
        data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"subscriptions": {}}
    if not isinstance(data.get("subscriptions"), dict):
        data["subscriptions"] = {}
    return data


def save_state(state: dict[str, Any]) -> None:
    tmp = STATE_PATH.with_suffix(STATE_PATH.suffix + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE_PATH)


def subscribe(chat_id: Any, keyword: str, state: dict[str, Any]) -> str:
    items = fetch_items(keyword)
    state["subscriptions"][str(chat_id)] = {
        "keyword": keyword,
        "seen_ids": [str(item["id"]) for item in items if item.get("id")],
    }
    save_state(state)
    return f"已訂閱「{keyword or '全部'}」推播（目前 {len(items)} 筆作為基準，不補推舊資料）。"


def new_push_messages(state: dict[str, Any]) -> list[tuple[str, str]]:
    """Return (chat_id, text) for newly seen matching items; updates state."""
    messages: list[tuple[str, str]] = []
    changed = False
    for chat_id, sub in list(state.get("subscriptions", {}).items()):
        keyword = str(sub.get("keyword") or "")
        items = fetch_items(keyword)
        seen = set(sub.get("seen_ids") or [])
        fresh = [item for item in items if str(item.get("id")) not in seen]
        if fresh:
            body = "\n\n".join(item["text"] for item in fresh[:5])
            messages.append((chat_id, clip(f"{PUSH_HEADING}（{keyword or '全部'}，共 {len(fresh)} 筆）\n\n{body}")))
        sub["seen_ids"] = [str(item["id"]) for item in items if item.get("id")]
        changed = True
    if changed:
        save_state(state)
    return messages


def handle_text(chat_id: Any, text: str, state: dict[str, Any]) -> str:
    text = (text or "").strip()
    if text in {"/id", "id"}:
        return f"chat id: {chat_id}\n請將此值加入 TELEGRAM_ALLOWED_CHAT_IDS 後重新啟動。"
    if not is_authorized(chat_id):
        return "未授權的 chat。請先傳 /id，並由管理者加入白名單。"
    if text in ALIASES:
        text = ALIASES[text]
    parts = text.split(maxsplit=1)
    command = parts[0].split("@", 1)[0].lower() if parts else ""
    arg = parts[1].strip() if len(parts) > 1 else ""
    try:
        if command in {"/start", "/help"}:
            return HELP
        if command == "/subscribe":
            return subscribe(chat_id, arg, state)
        if command == "/unsubscribe":
            existed = state["subscriptions"].pop(str(chat_id), None) is not None
            save_state(state)
            return "已取消訂閱。" if existed else "目前沒有訂閱。"
        if command == "/subscriptions":
            sub = state["subscriptions"].get(str(chat_id))
            return f"目前訂閱：{sub.get('keyword') or '全部'}" if sub else "目前沒有訂閱。"
        result = handle_command(command, arg)
        if result is not None:
            return result
    except Exception as exc:  # keep bot alive; never echo token-bearing URLs
        return f"查詢失敗：{type(exc).__name__}。請確認本機平台已啟動（{API_BASE}）。"
    return HELP


class Telegram:
    def __init__(self, token: str):
        self.base = f"https://api.telegram.org/bot{token}"

    def call(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.base}/{method}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=40) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def send(self, chat_id: Any, text: str) -> None:
        self.call("sendMessage", {"chat_id": chat_id, "text": clip(text), "disable_web_page_preview": True})


def run_bot() -> int:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("TELEGRAM_BOT_TOKEN is required", file=sys.stderr)
        return 2
    if not allowed_chat_ids():
        print("TELEGRAM_ALLOWED_CHAT_IDS is empty; only /id will answer", file=sys.stderr)
    tg = Telegram(token)
    state = load_state()
    offset = 0
    next_push = time.monotonic() + PUSH_INTERVAL_SECS
    while True:
        try:
            data = tg.call("getUpdates", {"offset": offset, "timeout": 5})
            for update in data.get("result", []):
                offset = max(offset, int(update.get("update_id", 0)) + 1)
                message = update.get("message") or {}
                chat_id = (message.get("chat") or {}).get("id")
                if chat_id is not None and message.get("text"):
                    tg.send(chat_id, handle_text(chat_id, message["text"], state))
            if time.monotonic() >= next_push:
                for chat_id, text in new_push_messages(state):
                    if is_authorized(chat_id):
                        tg.send(chat_id, text)
                next_push = time.monotonic() + PUSH_INTERVAL_SECS
        except KeyboardInterrupt:
            return 0
        except Exception as exc:
            print(f"polling error: {type(exc).__name__}", file=sys.stderr)
            time.sleep(5)


def self_test() -> int:
    os.environ["TELEGRAM_ALLOWED_CHAT_IDS"] = "123"
    state: dict[str, Any] = {"subscriptions": {}}
    assert "未授權" in handle_text(999, "/help", state)
    assert "123" in handle_text(123, "/id", state)
    self_test_extra()
    print("self-test ok")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="offline logic test")
    parser.add_argument("--dry-run", action="store_true", help="query local API and print, no Telegram")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.dry_run:
        print(dry_run())
        return 0
    return run_bot()


if __name__ == "__main__":
    raise SystemExit(main())
