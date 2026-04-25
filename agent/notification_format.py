"""Helpers for result-first user notifications.

Keep the actionable/result content first so lock-screen previews and chat previews
show the useful part before metadata.
"""

from __future__ import annotations

from typing import Iterable, Optional


def format_result_first_message(
    body: str,
    *,
    meta_lines: Optional[Iterable[str]] = None,
    footer: Optional[str] = None,
) -> str:
    """Return a result-first notification body.

    The main result/content is shown first, with optional metadata and footer
    appended afterward.
    """
    sections: list[str] = [(body or "").rstrip("\n")]

    cleaned_meta = [line for line in (meta_lines or []) if line]
    if cleaned_meta:
        sections.append("\n".join(cleaned_meta))

    if footer:
        sections.append(footer)

    return "\n\n".join(section for section in sections if section)


def format_result_first_system_message(
    body: str,
    *,
    meta_lines: Optional[Iterable[str]] = None,
    footer: Optional[str] = None,
) -> str:
    """Wrap a result-first notification in the gateway [SYSTEM: ...] format."""
    inner = format_result_first_message(body, meta_lines=meta_lines, footer=footer)
    return f"[SYSTEM: {inner}]"
