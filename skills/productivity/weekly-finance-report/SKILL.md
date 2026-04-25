---
name: weekly-finance-report
description: Produce a quiet-during-stability but intervention-ready weekly finance report with balances, debt status, spending summary, risk flags, and three action recommendations.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, weekly-report, summary, debt, spending, risk]
    related_skills:
      - personal-cfo-agent
      - finance-alert-router
      - finance-snapshot-ingest
    triggers:
      - when the user asks for a weekly financial summary
      - when a recurring finance review is needed
---

# Weekly Finance Report

Use this skill to assemble a weekly report for Soju’s personal CFO system.

## Include
1. Total liquid balances
2. Debt balances and utilization
3. Spending summary by category and top merchants
4. Risk flags
5. 3 action recommendations
6. Project ledger summary for wedding and Korea trip funds
7. Latest paycheque / payday state if it changed this week

## Style
- Quiet when stable
- Strong when risk is present
- Actionable commands, not vague advice
- Mention missing data explicitly

## Workflow
1. Gather the latest balances, statements, and spending events.
2. Summarize totals and deltas.
3. Check against debt priority and liquidity buffer rules.
4. Surface risk flags only when they matter.
5. Provide exactly three action recommendations.

## Pitfalls
- Do not inflate routine variance into an alert.
- Do not omit debt utilization.
- Do not bury project funds inside general spending.
- Do not give more than three recommendations.
