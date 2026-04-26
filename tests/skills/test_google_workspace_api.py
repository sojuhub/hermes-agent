"""Tests for Google Workspace gws bridge and CLI wrapper."""

import importlib.util
import json
import os
import subprocess
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


BRIDGE_PATH = (
    Path(__file__).resolve().parents[2]
    / "skills/productivity/google-workspace/scripts/gws_bridge.py"
)
API_PATH = (
    Path(__file__).resolve().parents[2]
    / "skills/productivity/google-workspace/scripts/google_api.py"
)


@pytest.fixture
def bridge_module(monkeypatch, tmp_path):
    hermes_home = tmp_path / ".hermes"
    hermes_home.mkdir()
    monkeypatch.setenv("HERMES_HOME", str(hermes_home))

    spec = importlib.util.spec_from_file_location("gws_bridge_test", BRIDGE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def api_module(monkeypatch, tmp_path):
    hermes_home = tmp_path / ".hermes"
    hermes_home.mkdir()
    monkeypatch.setenv("HERMES_HOME", str(hermes_home))

    spec = importlib.util.spec_from_file_location("gws_api_test", API_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_token(path: Path, *, token="ya29.test", expiry=None, **extra):
    data = {
        "token": token,
        "refresh_token": "1//refresh",
        "client_id": "123.apps.googleusercontent.com",
        "client_secret": "secret",
        "token_uri": "https://oauth2.googleapis.com/token",
        **extra,
    }
    if expiry is not None:
        data["expiry"] = expiry
    path.write_text(json.dumps(data))


def test_bridge_returns_valid_token(bridge_module, tmp_path):
    """Non-expired token is returned without refresh."""
    future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    token_path = bridge_module.get_token_path()
    _write_token(token_path, token="ya29.valid", expiry=future)

    result = bridge_module.get_valid_token()
    assert result == "ya29.valid"


def test_bridge_refreshes_expired_token(bridge_module, tmp_path):
    """Expired token triggers a refresh via token_uri."""
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    token_path = bridge_module.get_token_path()
    _write_token(token_path, token="ya29.old", expiry=past)

    mock_resp = MagicMock()
    mock_resp.read.return_value = json.dumps({
        "access_token": "ya29.refreshed",
        "expires_in": 3600,
    }).encode()
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)

    with patch("urllib.request.urlopen", return_value=mock_resp):
        result = bridge_module.get_valid_token()

    assert result == "ya29.refreshed"
    # Verify persisted
    saved = json.loads(token_path.read_text())
    assert saved["token"] == "ya29.refreshed"


def test_bridge_exits_on_missing_token(bridge_module):
    """Missing token file causes exit with code 1."""
    with pytest.raises(SystemExit):
        bridge_module.get_valid_token()


def test_bridge_main_injects_token_env(bridge_module, tmp_path):
    """main() sets GOOGLE_WORKSPACE_CLI_TOKEN in subprocess env."""
    future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    token_path = bridge_module.get_token_path()
    _write_token(token_path, token="ya29.injected", expiry=future)

    captured = {}

    def capture_run(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["env"] = kwargs.get("env", {})
        return MagicMock(returncode=0)

    with patch.object(sys, "argv", ["gws_bridge.py", "gmail", "+triage"]):
        with patch.object(subprocess, "run", side_effect=capture_run):
            with pytest.raises(SystemExit):
                bridge_module.main()

    assert captured["env"]["GOOGLE_WORKSPACE_CLI_TOKEN"] == "ya29.injected"
    assert captured["cmd"] == ["gws", "gmail", "+triage"]


def test_api_calendar_list_uses_agenda_by_default(api_module):
    """calendar list without dates defaults to a local 7-day events range."""
    captured = {}

    def capture_run(cmd, **kwargs):
        captured["cmd"] = cmd
        return MagicMock(returncode=0, stdout="{}", stderr="")

    fixed_now = datetime(2026, 4, 26, 9, 15, 0, tzinfo=timezone(timedelta(hours=-7)))
    args = api_module.argparse.Namespace(
        start="", end="", max=25, calendar="primary", func=api_module.calendar_list,
    )

    with patch.object(api_module, "_gws_binary", return_value=True):
        with patch.object(api_module, "_ensure_authenticated", return_value=None):
            with patch.object(api_module.hermes_time, "now", return_value=fixed_now):
                with patch.object(subprocess, "run", side_effect=capture_run):
                    api_module.calendar_list(args)

    gws_args = captured["cmd"][2:]
    assert "events" in gws_args
    assert "list" in gws_args
    params = json.loads(gws_args[gws_args.index("--params") + 1])
    assert params["timeMin"] == fixed_now.isoformat()
    assert params["timeMax"] == (fixed_now + timedelta(days=7)).isoformat()


def test_api_calendar_list_respects_date_range(api_module):
    """calendar list with --start/--end uses raw events list API."""
    captured = {}

    def capture_run(cmd, **kwargs):
        captured["cmd"] = cmd
        return MagicMock(returncode=0, stdout="{}", stderr="")

    args = api_module.argparse.Namespace(
        start="2026-04-01T00:00:00Z",
        end="2026-04-07T23:59:59Z",
        max=25,
        calendar="primary",
        func=api_module.calendar_list,
    )

    with patch.object(api_module, "_gws_binary", return_value=True):
        with patch.object(api_module, "_ensure_authenticated", return_value=None):
            with patch.object(subprocess, "run", side_effect=capture_run):
                api_module.calendar_list(args)

    gws_args = captured["cmd"][2:]
    assert "events" in gws_args
    assert "list" in gws_args
    params_idx = gws_args.index("--params")
    params = json.loads(gws_args[params_idx + 1])
    assert params["timeMin"] == "2026-03-31T17:00:00-07:00"
    assert params["timeMax"] == "2026-04-07T16:59:59-07:00"


def test_api_calendar_list_defaults_to_local_timezone(api_module):
    """calendar list without dates should default to Vancouver-local time."""
    captured = {}

    def capture_run(cmd, **kwargs):
        captured["cmd"] = cmd
        return MagicMock(returncode=0, stdout="{}", stderr="")

    fixed_now = datetime(2026, 4, 26, 9, 15, 0, tzinfo=timezone(timedelta(hours=-7)))
    args = api_module.argparse.Namespace(
        start="",
        end="",
        max=25,
        calendar="primary",
        func=api_module.calendar_list,
    )

    with patch.object(api_module, "_gws_binary", return_value=True):
        with patch.object(api_module, "_ensure_authenticated", return_value=None):
            with patch.object(api_module.hermes_time, "now", return_value=fixed_now):
                with patch.object(subprocess, "run", side_effect=capture_run):
                    api_module.calendar_list(args)

    gws_args = captured["cmd"][2:]
    params = json.loads(gws_args[gws_args.index("--params") + 1])
    assert params["timeMin"] == fixed_now.isoformat()
    assert params["timeMax"] == (fixed_now + timedelta(days=7)).isoformat()
    assert params["timeMin"].endswith("-07:00")
    assert params["timeMax"].endswith("-07:00")


def test_api_calendar_create_localizes_naive_times(api_module):
    """calendar create should treat naive times as Vancouver local wall clock."""
    captured = {}

    class FakeEvents:
        def insert(self, *, calendarId, body):
            captured["calendarId"] = calendarId
            captured["body"] = body
            return MagicMock(execute=lambda: {"id": "evt", "summary": body["summary"], "htmlLink": "https://example.com"})

    class FakeService:
        def events(self):
            return FakeEvents()

    args = api_module.argparse.Namespace(
        summary="House showing",
        start="2026-04-26T10:30:00",
        end="2026-04-26T11:00:00",
        location="4908 Inverness St, Vancouver",
        description="",
        attendees="",
        calendar="primary",
        func=api_module.calendar_create,
    )

    with patch.object(api_module, "_gws_binary", return_value=False):
        with patch.object(api_module, "build_service", return_value=FakeService()):
            api_module.calendar_create(args)

    body = captured["body"]
    assert captured["calendarId"] == "primary"
    assert body["start"]["dateTime"] == "2026-04-26T10:30:00-07:00"
    assert body["end"]["dateTime"] == "2026-04-26T11:00:00-07:00"
    assert body["start"]["timeZone"] == "America/Vancouver"
    assert body["end"]["timeZone"] == "America/Vancouver"


def test_api_calendar_update_localizes_naive_times(api_module):
    """calendar update should treat naive times as effective local wall clock."""
    captured = {}

    class FakeEvents:
        def update(self, *, calendarId, eventId, body):
            captured["calendarId"] = calendarId
            captured["eventId"] = eventId
            captured["body"] = body
            return MagicMock(execute=lambda: {"id": eventId, "summary": body.get("summary", ""), "htmlLink": "https://example.com"})

    class FakeService:
        def events(self):
            return FakeEvents()

    args = api_module.argparse.Namespace(
        event_id="evt123",
        summary="Moved showing",
        start="2026-04-26T12:00:00",
        end="2026-04-26T12:30:00",
        location="5838 Argyle St, Vancouver",
        description="updated",
        attendees="",
        calendar="primary",
        func=api_module.calendar_update,
    )

    with patch.object(api_module, "_gws_binary", return_value=False):
        with patch.object(api_module, "build_service", return_value=FakeService()):
            api_module.calendar_update(args)

    body = captured["body"]
    assert captured["calendarId"] == "primary"
    assert captured["eventId"] == "evt123"
    assert body["start"]["dateTime"] == "2026-04-26T12:00:00-07:00"
    assert body["end"]["dateTime"] == "2026-04-26T12:30:00-07:00"
    assert body["start"]["timeZone"] == "America/Vancouver"
    assert body["end"]["timeZone"] == "America/Vancouver"


def test_api_calendar_update_converts_explicit_timezone_to_effective_local(api_module):
    """calendar update should normalize explicit-offset times into effective timezone."""
    captured = {}

    class FakeEvents:
        def update(self, *, calendarId, eventId, body):
            captured["body"] = body
            return MagicMock(execute=lambda: {"id": eventId, "summary": body.get("summary", ""), "htmlLink": "https://example.com"})

    class FakeService:
        def events(self):
            return FakeEvents()

    args = api_module.argparse.Namespace(
        event_id="evt456",
        summary="Korea dinner",
        start="2026-05-20T21:00:00+09:00",
        end="2026-05-20T22:00:00+09:00",
        location="Seoul",
        description="",
        attendees="",
        calendar="primary",
        func=api_module.calendar_update,
    )

    with patch.object(api_module.hermes_time, "get_timezone_name", return_value="Asia/Seoul"):
        with patch.object(api_module, "_gws_binary", return_value=False):
            with patch.object(api_module, "build_service", return_value=FakeService()):
                api_module.calendar_update(args)

    body = captured["body"]
    assert body["start"]["dateTime"] == "2026-05-20T21:00:00+09:00"
    assert body["end"]["dateTime"] == "2026-05-20T22:00:00+09:00"
    assert body["start"]["timeZone"] == "Asia/Seoul"
    assert body["end"]["timeZone"] == "Asia/Seoul"
