"""Tests for the /pattern Telegram rhythm-tracking command."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Minimal Telegram mock so TelegramAdapter can be imported
# ---------------------------------------------------------------------------
def _ensure_telegram_mock():
    if "telegram" in sys.modules and hasattr(sys.modules["telegram"], "__file__"):
        return

    mod = MagicMock()
    mod.ext.ContextTypes.DEFAULT_TYPE = type(None)
    mod.constants.ParseMode.MARKDOWN = "Markdown"
    mod.constants.ParseMode.MARKDOWN_V2 = "MarkdownV2"
    mod.constants.ParseMode.HTML = "HTML"
    mod.constants.ChatType.PRIVATE = "private"
    mod.constants.ChatType.GROUP = "group"
    mod.constants.ChatType.SUPERGROUP = "supergroup"
    mod.constants.ChatType.CHANNEL = "channel"
    mod.error.NetworkError = type("NetworkError", (OSError,), {})
    mod.error.TimedOut = type("TimedOut", (OSError,), {})
    mod.error.BadRequest = type("BadRequest", (Exception,), {})

    for name in ("telegram", "telegram.ext", "telegram.constants", "telegram.request"):
        sys.modules.setdefault(name, mod)
    sys.modules.setdefault("telegram.error", mod.error)


_ensure_telegram_mock()

from hermes_cli.commands import GATEWAY_KNOWN_COMMANDS, resolve_command
from gateway.config import Platform, PlatformConfig
from gateway.platforms.base import MessageEvent
from gateway.platforms.telegram import TelegramAdapter
from gateway.session import SessionSource


def _make_event(text="/pattern", platform=Platform.TELEGRAM, user_id="12345", chat_id="67890"):
    source = SessionSource(
        platform=platform,
        user_id=user_id,
        chat_id=chat_id,
        user_name="testuser",
    )
    return MessageEvent(text=text, source=source)


def _make_runner(tmp_path=None):
    from gateway.run import GatewayRunner

    runner = object.__new__(GatewayRunner)
    runner.adapters = {}
    runner._voice_mode = {}
    runner._session_db = None
    runner._reasoning_config = None
    runner._provider_routing = {}
    runner._fallback_model = None
    runner._running_agents = {}
    runner._background_tasks = set()
    runner.session_store = MagicMock()
    runner.hooks = SimpleNamespace(emit=AsyncMock(), loaded_hooks=False)
    if tmp_path is not None:
        runner._VOICE_MODE_PATH = tmp_path / "gateway_voice_mode.json"
    return runner


def _make_adapter():
    config = PlatformConfig(enabled=True, token="test-token")
    adapter = TelegramAdapter(config)
    adapter._bot = AsyncMock()
    adapter._app = MagicMock()
    return adapter


class TestPatternCommandRegistry:
    def test_pattern_is_gateway_command(self):
        cmd = resolve_command("pattern")
        assert cmd is not None
        assert cmd.name == "pattern"
        assert cmd.gateway_only is True
        assert "pattern" in GATEWAY_KNOWN_COMMANDS


class TestHandlePatternCommand:
    @pytest.mark.asyncio
    async def test_pattern_command_opens_button_panel(self):
        runner = _make_runner()
        adapter = AsyncMock()
        adapter.send_pattern_prompt = AsyncMock(return_value=MagicMock(success=True, message_id="1"))
        runner.adapters[Platform.TELEGRAM] = adapter

        result = await runner._handle_pattern_command(_make_event("/pattern"))

        assert result is None
        adapter.send_pattern_prompt.assert_called_once()
        assert adapter.send_pattern_prompt.call_args.args[0] == "67890"

    @pytest.mark.asyncio
    async def test_pattern_command_requires_telegram_adapter(self):
        runner = _make_runner()
        result = await runner._handle_pattern_command(_make_event("/pattern"))
        assert "Telegram" in result


class TestTelegramPatternPrompt:
    @pytest.mark.asyncio
    async def test_sends_inline_buttons(self):
        adapter = _make_adapter()
        mock_msg = MagicMock()
        mock_msg.message_id = 42
        adapter._bot.send_message = AsyncMock(return_value=mock_msg)

        result = await adapter.send_pattern_prompt(chat_id="12345")

        assert result.success is True
        assert result.message_id == "42"
        kwargs = adapter._bot.send_message.call_args.kwargs
        assert kwargs["chat_id"] == 12345
        assert "패턴" in kwargs["text"]
        assert kwargs["reply_markup"] is not None


    @pytest.mark.asyncio
    async def test_buttons_include_sleep_and_wake(self):
        adapter = _make_adapter()
        mock_msg = MagicMock()
        mock_msg.message_id = 42
        adapter._bot.send_message = AsyncMock(return_value=mock_msg)

        await adapter.send_pattern_prompt(chat_id="12345")

        from gateway.patterns import PATTERN_BUTTON_ORDER, PATTERN_ACTIONS

        assert PATTERN_ACTIONS["sleep"]["label"] == "자러감"
        assert PATTERN_ACTIONS["wake"]["label"] == "일어남"
        assert PATTERN_BUTTON_ORDER[0] == "sleep"
        assert PATTERN_BUTTON_ORDER[1] == "wake"


class TestTelegramPatternCallbacks:
    @pytest.mark.asyncio
    async def test_callback_records_event_and_updates_message(self, tmp_path):
        adapter = _make_adapter()
        query = AsyncMock()
        query.data = "pt:wake"
        query.message = MagicMock()
        query.message.chat_id = 12345
        query.message.message_thread_id = None
        query.from_user = MagicMock()
        query.from_user.id = 999
        query.from_user.first_name = "Soju"
        query.answer = AsyncMock()
        query.edit_message_text = AsyncMock()

        update = MagicMock()
        update.callback_query = query
        context = MagicMock()

        with patch("gateway.patterns.get_hermes_home", return_value=tmp_path):
            await adapter._handle_callback_query(update, context)

        query.answer.assert_called_once()
        query.edit_message_text.assert_called_once()

        log_path = tmp_path / "pattern_events.jsonl"
        assert log_path.exists()
        entry = log_path.read_text(encoding="utf-8").strip().splitlines()[-1]
        assert '"action": "wake"' in entry
        assert '"chat_id": "12345"' in entry

    @pytest.mark.asyncio
    async def test_cancel_button_closes_panel(self):
        adapter = _make_adapter()
        query = AsyncMock()
        query.data = "pt:cancel"
        query.message = MagicMock()
        query.message.chat_id = 12345
        query.from_user = MagicMock()
        query.from_user.id = 999
        query.from_user.first_name = "Soju"
        query.answer = AsyncMock()
        query.edit_message_text = AsyncMock()

        update = MagicMock()
        update.callback_query = query
        context = MagicMock()

        await adapter._handle_callback_query(update, context)

        query.answer.assert_called_once()
        edit_text = query.edit_message_text.call_args.kwargs["text"]
        assert "취소" in edit_text
