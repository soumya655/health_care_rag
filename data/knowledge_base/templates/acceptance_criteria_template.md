---
title: Healthcare Acceptance Criteria & Verification Matrix Template
category: Templates
source: Agile Alliance / ISTQB Test Engineering Standards
jurisdiction: General Healthcare
version: 1.6
effective_date: 2024-02-01
applicability: QA Engineers, Clinical Testers, Automated Test Authors
---

# Healthcare Acceptance Criteria & Verification Matrix Template

## 1. Acceptance Criteria Formulation Rules
Every healthcare acceptance criterion must be **unambiguous**, **objectively verifiable**, and **clinically realistic**. Generic acceptance criteria like "Works properly" or "Handles errors" are strictly prohibited.

## 2. Standard Criteria Categories
For any user story or requirement, acceptance criteria must address:
1. **Functional Correctness**: Validating that calculations, clinical dosage math, and data mutations produce exact clinical outputs.
2. **Boundary & Stress Conditions**: Maximum numeric bounds (e.g., pediatric weight bounds, extreme lab values).
3. **Security & Role Permissions**: Asserting that unauthorized roles are forbidden from executing the action.
4. **Audit Logging Verification**: Verifying that the expected audit event is committed to the immutable log store.
5. **Usability & Latency**: Verifying that UI screen transitions complete within specified millisecond thresholds.

## 3. Healthcare Acceptance Criteria Checklist Example
- [ ] Given a physician with an unassigned census role, when attempting to open Patient Chart #12345, then the UI displays access denial and prompts for Break-Glass authorization.
- [ ] When Break-Glass is triggered, the system commits an audit log record containing event type `BREAK_GLASS`, exact UTC timestamp, user NPI, patient MRN, and stated clinical reason.
- [ ] If the database connection latency exceeds 1,500 ms, the system displays a non-blocking clinical warning banner and activates cached read-only charts.
- [ ] All ePHI elements rendered on the page are marked with CSS protection tags preventing casual web-cache storage.
