"""
Timezone-aware clock for Hermes.

Provides a single ``now()`` helper that returns a timezone-aware datetime
based on the user's configured IANA timezone (e.g. ``Asia/Kolkata``).

Resolution order:
  1. Active travel-window timezone from ``secretary-os/state.json``
  2. ``HERMES_TIMEZONE`` environment variable
  3. ``timezone`` key in ``~/.hermes/config.yaml``
  4. Secretary canonical/home timezone from ``secretary-os/state.json``
  5. Falls back to the server's local time (``datetime.now().astimezone()``)

Invalid timezone values log a warning and fall back safely — Hermes never
crashes due to a bad timezone string.
"""

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any, Optional

from hermes_constants import get_config_path, get_hermes_home

logger = logging.getLogger(__name__)

try:
    from zoneinfo import ZoneInfo
except ImportError:
    # Python 3.8 fallback (shouldn't be needed — Hermes requires 3.9+)
    from backports.zoneinfo import ZoneInfo  # type: ignore[no-redef]

# Cached state — resolved once, reused until reset by tests/config mutations.
_cached_tz: Optional[ZoneInfo] = None
_cached_tz_name: Optional[str] = None
_cache_resolved: bool = False
_cached_state_mtime_ns: Optional[int] = None
_cached_state_data: dict[str, Any] | None = None


def _secretary_state_path():
    return get_hermes_home() / "secretary-os" / "state.json"


def _load_secretary_state() -> dict[str, Any]:
    """Load secretary runtime state with a lightweight mtime cache."""
    global _cached_state_mtime_ns, _cached_state_data

    state_path = _secretary_state_path()
    if not state_path.exists():
        _cached_state_mtime_ns = None
        _cached_state_data = {}
        return {}

    try:
        stat = state_path.stat()
        mtime_ns = getattr(stat, "st_mtime_ns", int(stat.st_mtime * 1_000_000_000))
        if _cached_state_data is not None and _cached_state_mtime_ns == mtime_ns:
            return _cached_state_data
        data = json.loads(state_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
        _cached_state_mtime_ns = mtime_ns
        _cached_state_data = data
        return data
    except Exception:
        logger.debug("Failed to load secretary state from %s", state_path, exc_info=True)
        _cached_state_mtime_ns = None
        _cached_state_data = {}
        return {}


def _read_config_timezone_name() -> str:
    try:
        import yaml
        config_path = get_config_path()
        if config_path.exists():
            with open(config_path, encoding="utf-8") as f:
                cfg = yaml.safe_load(f) or {}
            tz_cfg = cfg.get("timezone", "")
            if isinstance(tz_cfg, str) and tz_cfg.strip():
                return tz_cfg.strip()
    except Exception:
        logger.debug("Failed to read timezone from config.yaml", exc_info=True)
    return ""


def _resolve_timezone_name() -> str:
    """Resolve the canonical/base timezone string (not travel-window override)."""
    env_tz = os.getenv("HERMES_TIMEZONE", "").strip()
    cfg_tz = _read_config_timezone_name()

    # If a runtime env override differs from config, treat it as explicit.
    if env_tz and cfg_tz and env_tz != cfg_tz:
        return env_tz
    if env_tz:
        return env_tz
    if cfg_tz:
        return cfg_tz

    state = _load_secretary_state()
    time_policy = state.get("time_policy", {}) if isinstance(state, dict) else {}
    for candidate in (
        time_policy.get("canonical_timezone"),
        state.get("home_timezone") if isinstance(state, dict) else None,
    ):
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return ""


def _parse_iso_datetime(value: str) -> Optional[datetime]:
    if not value or not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _resolve_active_timezone_name(base_name: str) -> str:
    """Apply secretary travel-window rules on top of the canonical timezone."""
    state = _load_secretary_state()
    if not isinstance(state, dict):
        return base_name

    time_policy = state.get("time_policy", {})
    if not isinstance(time_policy, dict):
        return base_name

    strategy = str(time_policy.get("execution_timezone_strategy", "")).strip().lower()
    if not strategy or "travel" not in strategy:
        return base_name

    now_utc = _utc_now()
    travel_windows = time_policy.get("travel_windows", [])
    if not isinstance(travel_windows, list):
        return base_name

    for window in travel_windows:
        if not isinstance(window, dict):
            continue
        start = _parse_iso_datetime(str(window.get("start_local", "")))
        end = _parse_iso_datetime(str(window.get("end_local", "")))
        if start is None or end is None:
            continue
        start_utc = start.astimezone(timezone.utc)
        end_utc = end.astimezone(timezone.utc)
        if start_utc <= now_utc <= end_utc:
            active_name = str(window.get("active_timezone", "")).strip()
            if active_name:
                return active_name
            break
    return base_name


def _get_zoneinfo(name: str) -> Optional[ZoneInfo]:
    """Validate and return a ZoneInfo, or None if invalid."""
    if not name:
        return None
    try:
        return ZoneInfo(name)
    except (KeyError, Exception) as exc:
        logger.warning(
            "Invalid timezone '%s': %s. Falling back to server local time.",
            name, exc,
        )
        return None


def get_timezone() -> Optional[ZoneInfo]:
    """Return the effective ZoneInfo, including active travel-window overrides."""
    global _cached_tz, _cached_tz_name, _cache_resolved

    if not _cache_resolved:
        _cached_tz_name = _resolve_timezone_name()
        _cache_resolved = True

    base_name = _cached_tz_name or ""
    effective_name = _resolve_active_timezone_name(base_name)
    tz = _get_zoneinfo(effective_name)
    if tz is None and effective_name != base_name:
        tz = _get_zoneinfo(base_name)
        effective_name = base_name
    _cached_tz_name = base_name
    _cached_tz = tz
    return tz


def get_timezone_name() -> str:
    """Return the effective timezone name, or empty string when none is active."""
    tz = get_timezone()
    if tz is None:
        return ""
    return getattr(tz, "key", str(tz))


def now() -> datetime:
    """
    Return the current time as a timezone-aware datetime.

    If a valid timezone is configured, returns wall-clock time in that zone.
    Otherwise returns the server's local time (via ``astimezone()``).
    """
    tz = get_timezone()
    if tz is not None:
        return datetime.now(tz)
    # No timezone configured — use server-local (still tz-aware)
    return datetime.now().astimezone()
