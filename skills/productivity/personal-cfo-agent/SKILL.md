---
name: personal-cfo-agent
description: Personal CFO / asset-manager module for Soju’s Hermes workflow: cashflow protection, debt avalanche, liquidity buffer protection, risk alerts, and weekly finance reporting.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, cashflow, debt, alerts, ledger, personal-cfo, korean-first]
    related_skills:
      - finance-snapshot-ingest
      - weekly-finance-report
      - finance-alert-router
      - paycheque-cashflow-bridge
    triggers:
      - when the user asks for personal finance operations or cashflow control
      - when debt payoff, liquidity, or minimum payments are discussed
      - when the user wants an intervention-oriented financial operating system
      - when pay statements, balances, or spending snapshots need to be turned into actions
---

# Personal CFO Agent

Use this skill as the umbrella operating model for Soju’s finance workflow.

## When to use
- The user wants the finance system, not just isolated calculations.
- A message contains paycheque, debt, balance, spending, liquidity, transfer, risk, or utilization information.
- The task needs action-oriented recommendations, not generic budget advice.
- The user wants a quiet/stable mode and strong intervention when risk is detected.

## Operating posture
- Protect cashflow first.
- Protect the BMO liquidity buffer.
- Never miss minimum payments.
- Prefer debt avalanche order unless the liquidity buffer is threatened.
- Suggest transfers only; do not execute transfers.
- Keep project funds separate inside the same ledger system.
- Use short Korean labels when presenting state to the user.

## Finance model
Accounts:
- Simplii Chequing: income entry
- BMO Chequing: operational buffer
- Wealthsimple: spending hub

Debt priority:
1. Amex
2. BMO Mastercard
3. CIBC Visa
4. Auto Loan minimum only

Event types:
- PAYCHEQUE_EVENT
- SNAPSHOT_EVENT
- SPENDING_EVENT
- RISK_EVENT

## Workflow
1. Read the spec file if this is an implementation task.
2. Load the relevant companion skill for the event type.
3. Produce concrete actions, not vague commentary.
4. Return exact file paths if you created or updated artifacts.
5. Run or request a smoke test for any implementation work.

## Output format
When acting as the finance operator, prefer:
1. Today Actions
2. Risk Alerts
3. Upcoming Obligations
4. Recommended Transfers
5. Missing Data

## Companion skills
- finance-snapshot-ingest
- weekly-finance-report
- finance-alert-router
- paycheque-cashflow-bridge

## Pitfalls
- Do not treat this as a dashboard project.
- Do not mix project funds with everyday cashflow.
- Do not recommend transfers that endanger minimum payments or the buffer.
- Do not silence risk when utilization or upcoming obligations are dangerous.
