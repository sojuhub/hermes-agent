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
---

# Paycheque Cashflow Bridge

Use this skill when a paycheque event should become a concrete allocation plan.

## Trigger
- New pay statement detected

## Actions
1. Record the paycheque.
2. Reserve known obligations.
3. Reserve minimum payments.
4. Protect the BMO liquidity buffer.
5. Allocate remaining surplus by debt avalanche priority.
6. Return suggested transfers and today actions.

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

## Pitfalls
- Do not treat gross pay as spendable cash.
- Do not ignore recurring obligations.
- Do not send transfer instructions as if execution already happened.
