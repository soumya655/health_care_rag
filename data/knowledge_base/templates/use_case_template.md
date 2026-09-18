---
title: Clinical Use Case Detailed Specification Template
category: Templates
source: Alistair Cockburn Use Case Model / OpenEHR Clinical Use Case Standards
jurisdiction: General Healthcare
version: 1.8
effective_date: 2024-01-25
applicability: Systems Engineering, Functional Design, Clinical Workflow Analysis
---

# Clinical Use Case Detailed Specification Template

## Use Case Specification
- **Use Case ID**: UC-[DOMAIN]-[NUMBER]
- **Use Case Name**: [e.g., Execute Emergency Break-Glass Record Access]
- **Primary Actor**: [e.g., Trauma Surgeon, Emergency Department Nurse]
- **Secondary Actors**: [e.g., Central Security SIEM, Privacy Officer, Hospital Notification Service]
- **Stakeholder Interests**:
  - *Clinician*: Needs immediate access to vital patient history during acute deterioration without administrative delay.
  - *Patient*: Expects confidentiality while receiving life-saving emergency medical interventions.
  - *Compliance / Legal*: Demands tamper-proof audit trails justifying why standard privacy barriers were breached.

## Workflow Conditions
- **Preconditions**:
  1. Clinician is authenticated with valid workforce credentials.
  2. Patient record is locked to clinician due to absence of active scheduled census assignment.
- **Trigger**: Clinician selects the "Break-Glass / Emergency Access" override action button on the locked patient summary screen.

## Main Success Scenario (Clinical Happy Path)
1. Clinician activates the Break-Glass action.
2. System displays modal dialog warning of statutory audit tracking and prompting for mandatory justification reason.
3. Clinician selects clinical justification category (e.g., "Cardiac Arrest / Code Blue") and enters optional free-text rationale.
4. Clinician confirms acknowledgment of legal privacy obligations.
5. System unlocks complete patient clinical record for a duration of 4 hours.
6. System logs high-priority audit event containing User ID, Patient ID, Timestamp, Location, and Justification.
7. System dispatches real-time notification to Privacy Office review queue.
8. Clinician reviews active allergies, problem list, and recent medications to administer emergency treatment.

## Extensions & Alternative Scenarios
- **3a. Clinician submits empty or whitespace-only justification**:
  - System rejects submission, displays error: "Clinical justification is legally mandatory under hospital security policy."
  - Patient record remains locked.
- **5a. Network connection to central IAM directory is down**:
  - System executes local cached emergency access rules, writes audit record to encrypted local buffer, and grants access.
