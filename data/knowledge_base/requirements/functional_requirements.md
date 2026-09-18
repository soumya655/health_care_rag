---
title: Healthcare Functional Requirements Engineering & Elicitation
category: Requirements
source: IEEE 29148 / IREB (International Requirements Engineering Board)
jurisdiction: General Healthcare
version: 2.3
effective_date: 2024-01-15
applicability: Healthcare Software Architects, Product Managers, Business Analysts
---

# Healthcare Functional Requirements Engineering & Elicitation

Functional requirements define what a software system must accomplish: its behavior, data processing rules, workflow transitions, and interactions with clinical users and external systems. In healthcare, functional specifications must align strictly with validated clinical practices and patient safety objectives.

## 1. Standardized Functional Requirement Schema
Every healthcare functional requirement must possess:
- **Unique Identifier**: Hierarchical ID (e.g., `REQ-EHR-CLIN-001`).
- **Descriptive Title**: Concise statement of functionality.
- **Normative Statement**: Using RFC 2119 precision keywords (**SHALL**, **SHALL NOT**, **SHOULD**, **MAY**).
- **Clinical / Business Rationale**: Why this function is essential to clinical care or administrative operations.
- **Source Stakeholder / Authority**: Identifying the clinical role or statutory mandate originating the requirement.
- **Preconditions & Trigger**: System state required prior to execution.
- **Main Success Scenario**: Step-by-step sequential behavior.
- **Exceptional / Alternative Flows**: System response to invalid inputs, missing data, or hardware disconnects.
- **Postconditions**: Resulting state of the clinical database and user interface.

## 2. High-Quality Healthcare Requirement Example
```text
ID: REQ-MAR-BCMA-004
Title: Bedside Barcode Medication Administration Verification
Statement: The system SHALL verify that the scanned medication unit-dose barcode
matches an active, verified physician order for the scanned patient prior to recording
medication administration.
Precondition: The nurse has authenticated to the mobile terminal and successfully
scanned the patient's barcoded wristband.
Trigger: Nurse scans medication package barcode.
Main Flow:
  1. System extracts NDC/RxNorm identifier from scanned barcode.
  2. System queries active MAR for matching verified order.
  3. System confirms dosage, route, and time match scheduled window (+/- 30 minutes).
  4. System displays green verification prompt with medication details.
  5. Nurse confirms administration; system records timestamp and nurse ID.
Alternative Flow (Mismatched Medication):
  3a. Medication does not match active order.
  3b. System emits high-frequency audible warning, displays red alert modal:
      "UNORDERED MEDICATION - DO NOT ADMINISTER".
  3c. System records audit log entry of scan discrepancy.
```
