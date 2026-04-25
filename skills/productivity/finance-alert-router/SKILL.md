---
name: finance-alert-router
description: Route finance risk conditions into immediate alerts and action commands while protecting the BMO buffer and preserving minimum payments.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, alerts, risk, liquidity, buffer, intervention]
    related_skills:
      - personal-cfo-agent
      - finance-snapshot-ingest
      - weekly-finance-report
      - paycheque-cashflow-bridge
    triggers:
      - when low balance, high utilization, or spending spike conditions are detected
      - when a payment is due without coverage
      - when cashflow risk is within 3 days
      - when a paycheque watch window is active but the newest statement has not updated yet
---

# Finance Alert Router

Use this skill when a risk condition should become an immediate, actionable alert.

## Immediate alert conditions
- Cashflow risk within 3 days
- Credit near max
- Payment due without coverage
- Spending spike vs baseline
- Paycheque expected soon but the newest statement is still stale or missing

## Alert shape
1. What happened
2. Why it matters
3. What to do today
4. Optional transfer recommendation
5. Missing data if needed

## Rules
- Protect the BMO operational buffer first.
- Suggest transfers only; do not execute them.
- Never recommend skipping minimum payments.
- Escalate strongly when risk is real.
- Stay quiet when stable.
- If the paycheque watch window is active, keep checking daily until the statement updates.

## Pitfalls
- Do not over-alert on ordinary spending.
- Do not recommend transfers that drain the buffer.
- Do not hide missing data behind confident language.
- Do not confuse a visible stub with a settled payday.
