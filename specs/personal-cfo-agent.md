PERSONAL CFO AGENT — SINGLE SOURCE OF TRUTH SPEC

Purpose
Build a behavior-first personal financial operating system for Soju.
This is not a budgeting dashboard.
This is an intervention-oriented personal CFO module integrated into the existing Hermes secretary system.

Core Objective
1. Prevent cashflow collapse
2. Accelerate debt payoff using avalanche strategy
3. Maintain operational liquidity
4. Detect overspending and intervene
5. Produce weekly financial reports
6. Keep wedding and Korea trip funds as separate project ledgers inside the same overall system

System Position
- Main system: existing Hermes secretary / assistant
- New domain: Personal CFO / Asset Manager
- This must be implemented as a domain module, skill pack, and automation hooks inside the current Hermes ecosystem
- Do not build a disconnected toy assistant
- Reuse the current Hermes patterns, storage, naming conventions, and command style where appropriate

Orchestration Model
- The secretary is the main agent and orchestration layer
- The finance agent is a submodule that wakes on schedule and on demand
- Any transaction, payment, transfer, deposit, refund, booking payment, or payment-only open loop can trigger the finance submodule
- The secretary reads SSOT / open loops first, calls finance when needed, then writes the result back into SSOT
- Keep booking vs payment vs settlement distinct

Message Cadence
- Stub day: send when a new pay statement becomes visible in Payroll Guardian
- Payday day: send when the actual deposit / payday action condition is met
- Weekly: send one weekly finance summary on the weekly schedule
- Outside those conditions: stay silent unless another money event triggers the finance module

Non-Goals
- No pretty dashboard required for MVP
- No direct bank execution for MVP
- No full autonomous transfer execution
- No fragile bank API dependency for MVP

Operating Policies
- Alert Mode: B
  - risk alerts
  - overspending alerts
  - pre-payday preparation alerts
- Overspending detection: both threshold-based and deviation-based
- Suggest transfers only, do not execute transfers
- Quiet during stable periods
- Strong intervention when risk is detected
- Actionable commands, not vague suggestions
- For the 7th/22nd pay cycle, begin the watch window 3 days before the expected payday and re-check daily until the newest statement updates

Source Priority
1. Paycheque portal skill
2. User-provided balance screenshots
3. Card/bank statement PDF or screenshots
4. Apple Pay shortcut event
5. Manual correction message

Project Ledger Policy
- Wedding fund and Korea trip fund must stay inside the same overall system
- But they must be isolated as project ledgers, not mixed into daily personal spending ledger
- Weekly and monthly reporting should include rolled-up project summaries separately

Current Financial Structure
Accounts
- Simplii Chequing → income entry / payroll entry
- BMO Chequing → operational buffer
- Wealthsimple → spending hub
- Credit:
  - Amex ≈ 10000
  - BMO Mastercard ≈ 4700
  - CIBC Visa ≈ 430
- Auto Loan ≈ 16411
  - biweekly payment ≈ 314
  - interest ≈ 9.49%

Debt Strategy
Avalanche priority:
1. Amex
2. BMO Mastercard
3. CIBC Visa
4. Auto Loan (minimum only)

Additional debt rules:
- Never miss minimum payments
- Monitor high utilization aggressively
- Keep BMO liquidity buffer protected
- If liquidity is tight, temporarily reduce aggressive debt payoff
- When a paycheque arrives, propose debt allocation automatically

Event Model
1. PAYCHEQUE_STUB_EVENT
Trigger:
- new pay statement detected by paycheque skill
Actions:
- record the raw stub values
- preserve payday separately from statement availability
- update SSOT/open loops
- return a short capture line the user can read directly

2. PAYCHEQUE_EVENT
Trigger:
- actual payday / deposit confirmed
Actions:
- record paycheque
- reserve obligations
- reserve minimum payments
- allocate remaining amount according to debt strategy
- generate suggested transfers and action list

3. WEEKLY_FINANCE_EVENT
Trigger:
- weekly summary cadence
Actions:
- summarize balances, risks, debt, project funds, and any paycheque state changes
- note next action only

2. SNAPSHOT_EVENT
Trigger:
- user sends screenshot of balances, cards, or loans
Actions:
- identify account or liability
- extract balance / due / available credit / next payment where possible
- update ledger via proposal
- detect anomalies or conflicts
- ask for confirmation only if confidence is low

3. SPENDING_EVENT
Trigger:
- Apple Pay event or imported statement
Actions:
- normalize transaction
- categorize merchant
- update spending model
- compare against threshold and baseline

4. RISK_EVENT
Auto-trigger conditions:
- balance too low for obligations due within 3 days
- card utilization above 90%
- spending spike relative to baseline
- due amount not covered
- payroll delay or missing expected income

Minimum Outputs
A. Immediate alert format
1. What happened
2. Why it matters
3. What to do today
4. Optional transfer recommendation
5. Missing data if needed

B. Weekly report format
1. Total liquid balances
2. Debt balances and utilization
3. Spending summary by category and top merchants
4. Risk flags
5. 3 action recommendations
6. Project ledger summary: wedding / Korea trip

Required Artifacts To Create
1. A domain spec or agent spec for personal-cfo
2. A snapshot-ingest skill
3. A weekly finance report skill or automation
4. Integration hook into the existing secretary / alert system
5. If appropriate, a paycheque-to-cashflow bridge module using the existing paycheque skill

Suggested Artifact Names
- personal-cfo-agent
- finance-snapshot-ingest
- weekly-finance-report
- finance-alert-router
- paycheque-cashflow-bridge

Implementation Constraints
- Reuse existing Hermes patterns and storage
- Prefer extending existing system over creating parallel clutter
- Minimize Notion dependency
- Keep all secrets out of plain prompts, memory, and generated skill files
- Use env or secure secret handling only
- Return exact paths of every created or updated artifact

Acceptance Criteria
The task is NOT complete unless all of the following are done:
1. Concrete artifacts are created or updated
2. Exact file paths are returned
3. The agent/skills are wired into the current Hermes architecture, not just described
4. A smoke test is run
5. The smoke test result is reported
6. Next integration gaps are listed clearly

Failure Policy
- Do not just acknowledge or summarize
- Do not stop at “activated”
- Do not only save memory
- Do not only create notes
- If architecture is unclear, inspect existing Hermes skills/agent patterns first, then build accordingly
- If one name conflicts, adapt naming but preserve intent

Execution Philosophy
- Build real artifacts first
- Prefer a working narrow MVP over broad fake completeness
- Keep the implementation extensible for later Apple Pay and statement automation