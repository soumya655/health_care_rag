---
title: Healthcare User Story & Clinical Persona Template
category: Templates
source: Agile Alliance / Clinical Informatics User Story Framework
jurisdiction: General Healthcare
version: 1.5
effective_date: 2024-01-20
applicability: Agile Sprints, Backlog Refinement, Clinician-Engineer Co-Design
---

# Healthcare User Story & Clinical Persona Template

## User Story Standard Format
```text
Title: [Concise Clinical / Technical Action]
Story ID: US-[DOMAIN]-[NUMBER]

As a [Specific Healthcare Role / Clinical Persona]
I want to [Perform a Specific Clinical or Administrative Action]
So that [Achieve an Explicit Clinical, Operational, or Safety Outcome]
```

## Detailed Metadata Attributes
- **Clinical Persona**: [e.g., Emergency Department Attending Physician, Inpatient Charge Nurse, Ambulatory Patient]
- **Clinical Setting**: [e.g., ICU, Outpatient Oncology, Bedside Care, Remote Telehealth]
- **Business / Clinical Value**: [e.g., Reduced medication administration error rate, faster patient triage]
- **Priority**: [Critical - Patient Safety | High - Clinical Efficiency | Medium - Administrative | Low - Nice-to-have]
- **Estimated Complexity / Story Points**: [1, 2, 3, 5, 8, 13]
- **Related Epic**: [e.g., Epic-04: Closed-Loop Barcode Medication Administration]
- **Regulatory / Compliance Linkages**: [e.g., HIPAA § 164.312(b), ONC § 170.315(a)(1)]

## Acceptance Criteria (Gherkin Syntax)
```gherkin
Scenario: [Successful Clinical Interaction]
  Given [Clinical Precondition, e.g., Doctor is logged into the EHR with active treatment assignment for Patient X]
  When [Clinician Action, e.g., Doctor submits an order for 500mg IV Vancomycin]
  Then [Expected System Response, e.g., System screens active creatinine labs and displays recommended therapeutic monitoring alert]

Scenario: [Exceptional / Safety Failure Condition]
  Given [Patient has documented anaphylactic allergy to Penicillin]
  When [Clinician attempts to order Amoxicillin]
  Then [System displays hard-stop critical drug-allergy alert requiring clinical override or order cancellation]
```
