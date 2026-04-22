---
name: finance-snapshot-ingest
description: Extract account names, balances, credit limits, due amounts, and anomalies from user screenshots or statement images, then map them into the personal CFO ledger.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, snapshots, ocr, balances, ledger, intake]
    related_skills:
      - personal-cfo-agent
      - finance-alert-router
      - weekly-finance-report
    triggers:
      - when the user sends a screenshot of balances, cards, or loans
      - when a statement image needs to be turned into structured ledger data
---

# Finance Snapshot Ingest

Use this skill when the user sends a screenshot or statement image and the system needs structured finance data.

## Goal
Turn visual finance data into a proposed ledger update with anomaly detection.

## Steps
1. Identify the account, card, or loan in the image.
2. Extract balance, available credit, minimum payment, due date, and other visible values.
3. Match the extracted data to an existing account name.
4. Propose an update to the ledger.
5. Flag anomalies: missing values, unexpected jumps, or conflicting balances.
6. Ask for confirmation only when confidence is low.

## Preferred handling
- Preserve the existing account map when possible.
- Keep unknown values as missing data instead of inventing them.
- Use the existing debt priority and buffer rules when the snapshot implies action.

## Output
- Parsed accounts
- Proposed balance updates
- Risk flags
- Missing data
- Any immediate action needed today

## Pitfalls
- Do not guess unseen numbers.
- Do not merge unrelated accounts into one bucket.
- Do not assume a balance screenshot is the same thing as a statement unless the visible fields confirm it.
