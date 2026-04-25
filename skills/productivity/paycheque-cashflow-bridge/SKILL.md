---
name: paycheque-cashflow-bridge
description: Convert detected pay statements into cashflow actions: reserve obligations, allocate minimum payments, and route surplus by debt avalanche priority.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, paycheque, cashflow, allocation, debt-avalanche]
    related_skills:
      - personal-cfo-agent
      - finance-alert-router
      - finance-snapshot-ingest
    triggers:
      - when a new pay statement is detected
      - when the user asks how to allocate paycheck surplus
      - when a paycheque is expected soon and the watch window is active
---

# Paycheque Cashflow Bridge

Use this skill when a paycheque event should become a concrete allocation plan.

## Trigger
- Actual payday / money landed
- The payroll window is active and a deposit has been confirmed

## Actions
1. Record the paycheque.
2. Reserve known obligations.
3. Reserve minimum payments.
4. Protect the BMO liquidity buffer.
5. Allocate remaining surplus by debt avalanche priority.
6. Return suggested transfers and today actions.
7. Preserve payday separately from statement availability.
8. Turn the amount into an action plan, not just a capture note.

## Priority order
1. Amex
2. BMO Mastercard
3. CIBC Visa
4. Auto Loan minimum only

## Rules
- Never miss minimums.
- Do not increase high-interest debt.
- If liquidity is tight, reduce aggressive debt payoff before touching minimum coverage or the buffer.
- Keep recommendations operational and exact.
- When the user is inside the 7th/22nd watch window, re-check daily until the stub updates.
- Keep the stub path separate from the actual payday path:
  - stub path = capture only
  - payday path = allocation/action plan
- If the statement appears early, do not treat it as spendable cash until deposit is confirmed.

## Pitfalls
- Do not treat gross pay as spendable cash.
- Do not ignore recurring obligations.
- Do not send transfer instructions as if execution already happened.
- Do not confuse statement availability with actual payday.
