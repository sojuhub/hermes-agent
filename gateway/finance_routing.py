"""Finance skill routing helpers for gateway auto-loading.

These helpers keep finance-related conversations on the right skill bundle
without forcing the user to manually type /skill commands every time.
"""

from __future__ import annotations

import re
from typing import Iterable, Sequence

# Ordered skill bundle for finance conversations.
# The order matters: event capture first, then planning/risk, then summary.
_BASE_FINANCE_SKILLS = [
    "finance-event-capture",
]

_PAYCHEQUE_SKILLS = [
    "paycheque-statement-tracker",
]

_PROJECT_SKILLS = [
    "project-fund-planner",
]

_RISK_SKILLS = [
    "finance-risk-monitor",
]

_SUMMARY_SKILLS = [
    "weekly-finance-summary",
]

_ARCHITECTURE_SKILLS = [
    "money-tracker-ssot-architecture",
]

_ORCHESTRATION_SKILLS = [
    "personal-cfo-orchestrator",
]

_FINANCE_PATTERNS = [
    re.compile(r"\b(payment|paid|paying|booking|booked|reserve|reservation|rent|rental|lodging|invoice|bill|receipt|refund|settlement|car rental|hotel|stay|late fee|fee|due|overdue)\b|(?:결제|예약|렌탈|숙소|환불|정산|이체|송금|연체료|수수료|납부|미납)", re.I),
    re.compile(r"\b(deposit|mobile deposit|direct deposit|e-?transfer|et?ransfer|transfer|cash tip|tip|spend|spending|expense|income|withdrawal|cash)\b|(?:디파짓|입금|송금|이체|현금팁|팁|지출|소비|수입|출금|캐시)", re.I),
    re.compile(r"\b(credit card|mastercard|visa|amex|american express|loan|debt|minimum payment|due date|buffer|balance|limit|autoloan|auto loan)\b|(?:신용카드|대출|부채|최소납부|마감일|버퍼|잔액|한도|자동차론|차대출|연체)", re.I),
    re.compile(r"\b(wedding|korea trip|korea|salary split|project fund|project savings|weekly summary|weekly report|summary|status|trend|report|skill|engine|workflow|pipeline|ssot|architecture|build)\b|(?:축의금|결혼|한국여행|주간보고|요약|상태|트렌드|엔진|워크플로우|파이프라인|아키텍처)", re.I),
]

_PAYCHEQUE_PATTERNS = [
    re.compile(r"\b(paycheque|paycheck|pay slip|payslip|pay stub|paystub|payroll|payroll guardian|payday|pay date|pay period|statement available|new statement|updated statement|3 days before|until updated|daily until updated|previous business day|business day|7th|22nd)\b|(?:급여|월급|페이스텁|명세서|공휴일|영업일|업데이트|새로(?:\s|-)?:?\s*업데이트|업데이트될때까지|새로\s*올라올\s*때까지)", re.I),
]


def _unique_in_order(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if not item:
            continue
        normalized = str(item).strip()
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result


def _contains_any(text: str, terms: Sequence[str]) -> bool:
    lowered = text.lower()
    return any(term.lower() in lowered for term in terms if term)


def infer_finance_auto_skills(text: str | None) -> list[str]:
    """Infer the finance skill bundle from the current message text.

    The router is intentionally simple: it prefers concrete event-capture first,
    then adds specialized skills when the message clearly asks for them.
    """
    source = (text or "").strip()
    if not source:
        return []

    lower = source.lower()
    skills: list[str] = []

    if any(p.search(lower) for p in _FINANCE_PATTERNS):
        skills.extend(_BASE_FINANCE_SKILLS)
        skills.extend(_ORCHESTRATION_SKILLS)

    if any(p.search(lower) for p in _PAYCHEQUE_PATTERNS):
        skills.extend(_BASE_FINANCE_SKILLS)
        skills.extend(_ORCHESTRATION_SKILLS)
        skills.extend(_PAYCHEQUE_SKILLS)

    if _contains_any(lower, ["wedding", "korea trip", "korea", "축의금", "결혼", "salary split", "project fund", "project savings", "한국여행"]):
        skills.extend(_PROJECT_SKILLS)

    if _contains_any(lower, ["credit card", "mastercard", "visa", "amex", "american express", "loan", "debt", "minimum payment", "due date", "buffer", "late payment", "risk", "danger", "balance", "limit", "autoloan", "auto loan", "신용카드", "대출", "부채", "최소납부", "마감일", "버퍼", "잔액", "한도", "자동차론", "차대출", "연체", "연체료"]):
        skills.extend(_RISK_SKILLS)

    if _contains_any(lower, ["weekly summary", "weekly report", "summary", "status", "trend", "report", "주간보고", "요약", "상태", "트렌드"]):
        skills.extend(_SUMMARY_SKILLS)

    if _contains_any(lower, ["skill", "engine", "workflow", "pipeline", "ssot", "architecture", "build", "엔진", "워크플로우", "파이프라인", "아키텍처"]):
        skills.extend(_ARCHITECTURE_SKILLS)

    # If the message is finance-related but didn't match any specific sub-path,
    # still load the capture skill so the user doesn't have to force it.
    if not skills and any(p.search(lower) for p in _FINANCE_PATTERNS[:3]):
        skills.extend(_BASE_FINANCE_SKILLS)

    return _unique_in_order(skills)


def transcript_has_loaded_skill(history: Sequence[dict] | None, skill_name: str) -> bool:
    """Return True if the transcript already contains an auto-loaded skill bundle."""
    if not history or not skill_name:
        return False

    needle = skill_name.strip().lower()
    marker = f'the "{needle}" skill is auto-loaded'
    frontmatter_marker = f"name: {needle}"

    for message in history:
        if not isinstance(message, dict):
            continue
        content = str(message.get("content") or "").lower()
        if not content:
            continue
        if marker in content or frontmatter_marker in content:
            return True
    return False


def transcript_has_any_loaded_skill(history: Sequence[dict] | None, skill_names: Sequence[str]) -> bool:
    """Return True if any skill in the bundle has already been injected."""
    if not history or not skill_names:
        return False
    return any(transcript_has_loaded_skill(history, skill_name) for skill_name in skill_names)


def merge_skill_bundles(*bundles: Sequence[str] | str | None) -> list[str]:
    """Flatten and deduplicate multiple skill bundles while preserving order."""
    flat: list[str] = []
    for bundle in bundles:
        if not bundle:
            continue
        if isinstance(bundle, str):
            flat.append(bundle)
        else:
            flat.extend(bundle)
    return _unique_in_order(flat)
