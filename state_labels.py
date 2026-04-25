"""Shared helpers for Korean-facing state labels.

Keep canonical storage keys stable internally, but render state labels and
summary text in Korean at presentation boundaries.
"""

from __future__ import annotations

from typing import Any

_TODO_STATUS_TO_KO = {
    "pending": "대기",
    "in_progress": "진행 중",
    "completed": "완료",
    "cancelled": "취소",
}

_TODO_STATUS_ALIASES = {
    "pending": "pending",
    "대기": "pending",
    "대기중": "pending",
    "대기 중": "pending",
    "in_progress": "in_progress",
    "진행중": "in_progress",
    "진행 중": "in_progress",
    "working": "in_progress",
    "completed": "completed",
    "완료": "completed",
    "done": "completed",
    "cancelled": "cancelled",
    "canceled": "cancelled",
    "취소": "cancelled",
}

_GATEWAY_STATE_TO_KO = {
    "starting": "시작 중",
    "running": "실행 중",
    "stopping": "중지 중",
    "stopped": "중지됨",
    "startup_failed": "시작 실패",
    "restarting": "재시작 중",
    "restart_requested": "재시작 요청됨",
    "idle": "대기 중",
}

_PLATFORM_STATE_TO_KO = {
    "connecting": "연결 중",
    "connected": "연결됨",
    "disconnected": "연결 끊김",
    "fatal": "치명적 오류",
    "retrying": "재시도 중",
    "loaded": "로딩됨",
    "not_loaded": "로딩 안 됨",
}

_BOOL_TO_KO = {True: "예", False: "아니오"}

_CONFIG_STATUS_TO_KO = {True: "구성됨", False: "미구성"}


def normalize_todo_status(value: Any) -> str:
    """Normalize todo status values to the canonical English enum."""
    text = str(value or "").strip().lower()
    if not text:
        return "pending"
    return _TODO_STATUS_ALIASES.get(text, text if text in _TODO_STATUS_TO_KO else "pending")


def todo_status_label_ko(status: Any) -> str:
    """Return a Korean label for a todo status."""
    return _TODO_STATUS_TO_KO.get(normalize_todo_status(status), str(status))


def gateway_state_label_ko(state: Any) -> str:
    """Return a Korean label for a gateway runtime state."""
    text = str(state or "").strip().lower()
    return _GATEWAY_STATE_TO_KO.get(text, str(state))


def platform_state_label_ko(state: Any) -> str:
    """Return a Korean label for a platform runtime state."""
    text = str(state or "").strip().lower()
    return _PLATFORM_STATE_TO_KO.get(text, str(state))


def bool_label_ko(value: Any) -> str:
    """Return 예/아니오 for truthy values."""
    return _BOOL_TO_KO[bool(value)]


def config_status_label_ko(value: Any) -> str:
    """Return 구성됨/미구성 for configuration-like booleans."""
    return _CONFIG_STATUS_TO_KO[bool(value)]
