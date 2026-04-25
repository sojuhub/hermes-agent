"""Helpers for Telegram rhythm / pattern tracking."""

from __future__ import annotations

import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from hermes_constants import get_hermes_home

_PATTERN_LOCK = threading.Lock()

PATTERN_ACTIONS: dict[str, dict[str, str]] = {
    "sleep": {"label": "자러감", "kind": "sleep_start"},
    "wake": {"label": "일어남", "kind": "wake"},
    "work_start": {"label": "출근함", "kind": "work_start"},
    "work_end": {"label": "퇴근함", "kind": "work_end"},
    "home": {"label": "집도착", "kind": "home_arrival"},
    "fatigue": {"label": "피곤함", "kind": "fatigue"},
    "nap": {"label": "낮잠", "kind": "nap"},
}

PATTERN_BUTTON_ORDER = (
    "sleep",
    "wake",
    "work_start",
    "work_end",
    "home",
    "fatigue",
    "nap",
)


def pattern_log_path() -> Path:
    return get_hermes_home() / "pattern_events.jsonl"


def pattern_prompt_text() -> str:
    return (
        "📍 *패턴 기록*\n\n"
        "버튼 누르면 지금 시각으로 저장함.\n"
        "원하면 여러 개 연달아 눌러도 됨."
    )


def pattern_callback_data(action: str) -> str:
    return f"pt:{action}"


def pattern_button_label(action: str) -> str:
    return PATTERN_ACTIONS[action]["label"]


def pattern_kind(action: str) -> str:
    return PATTERN_ACTIONS[action]["kind"]


def record_pattern_event(
    *,
    action: str,
    chat_id: str,
    user_id: str | None = None,
    user_name: str | None = None,
    thread_id: str | None = None,
    message_id: str | None = None,
    platform: str = "telegram",
    note: str | None = None,
) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
        "action": action,
        "kind": pattern_kind(action),
        "label": pattern_button_label(action),
        "platform": platform,
        "chat_id": str(chat_id),
    }
    if user_id is not None:
        entry["user_id"] = str(user_id)
    if user_name:
        entry["user_name"] = user_name
    if thread_id is not None:
        entry["thread_id"] = str(thread_id)
    if message_id is not None:
        entry["message_id"] = str(message_id)
    if note:
        entry["note"] = note

    path = pattern_log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, ensure_ascii=False)
    with _PATTERN_LOCK:
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    return entry
