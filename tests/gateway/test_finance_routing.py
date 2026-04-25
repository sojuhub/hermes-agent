from gateway.finance_routing import (
    infer_finance_auto_skills,
    merge_skill_bundles,
    transcript_has_any_loaded_skill,
)


def test_infer_finance_auto_skills_paycheque_and_risk():
    skills = infer_finance_auto_skills("My payslip says the credit card due date is risky")
    assert skills == [
        "finance-event-capture",
        "personal-cfo-orchestrator",
        "paycheque-statement-tracker",
        "finance-risk-monitor",
    ]


def test_infer_finance_auto_skills_projects_and_summary():
    skills = infer_finance_auto_skills("Need to plan wedding and Korea trip salary split, weekly summary")
    assert skills == [
        "finance-event-capture",
        "personal-cfo-orchestrator",
        "project-fund-planner",
        "weekly-finance-summary",
    ]


def test_infer_finance_auto_skills_engine_mode():
    skills = infer_finance_auto_skills("Build the finance engine / SSOT workflow")
    assert skills == [
        "finance-event-capture",
        "personal-cfo-orchestrator",
        "money-tracker-ssot-architecture",
    ]


def test_infer_finance_auto_skills_payment_only_booking():
    skills = infer_finance_auto_skills("Car rental and Daegu lodging, payment only")
    assert skills == [
        "finance-event-capture",
        "personal-cfo-orchestrator",
    ]


def test_infer_finance_auto_skills_korean_terms():
    skills = infer_finance_auto_skills("결제만 남음, 이트랜스퍼, 연체료, 대출")
    assert skills == [
        "finance-event-capture",
        "personal-cfo-orchestrator",
        "finance-risk-monitor",
    ]


def test_infer_finance_auto_skills_paycheque_window_and_holiday_shift():
    skills = infer_finance_auto_skills(
        "7th and 22nd payday window, check 3 days before, daily until updated, "
        "previous business day when holiday or weekend"
    )
    assert skills == [
        "finance-event-capture",
        "personal-cfo-orchestrator",
        "paycheque-statement-tracker",
    ]


def test_merge_skill_bundles_dedupes_in_order():
    result = merge_skill_bundles(
        ["finance-event-capture", "finance-risk-monitor"],
        ["finance-risk-monitor", "weekly-finance-summary"],
        "paycheque-statement-tracker",
    )
    assert result == [
        "finance-event-capture",
        "finance-risk-monitor",
        "weekly-finance-summary",
        "paycheque-statement-tracker",
    ]


def test_transcript_has_any_loaded_skill_detects_prior_injection():
    history = [
        {
            "role": "user",
            "content": "[SYSTEM: The \"finance-event-capture\" skill is auto-loaded. Follow its instructions for this session.]\n\n# Finance Event Capture\n\nname: finance-event-capture",
        }
    ]
    assert transcript_has_any_loaded_skill(history, ["finance-event-capture"]) is True
    assert transcript_has_any_loaded_skill(history, ["project-fund-planner"]) is False
