---
title: Patient Registration & Demographic Intake Standards
category: Healthcare
source: WEDI Patient Identity Standards / NAHAM Best Practices
jurisdiction: General Healthcare
version: 1.4
effective_date: 2024-01-10
applicability: Inpatient, Outpatient, Emergency Admissions, Telehealth Intake
---

# Patient Registration & Demographic Intake Standards

Patient registration establishes the legal, clinical, and financial foundation of the patient's care episode. Inaccurate registration compromises patient safety (e.g., misidentification of blood type or allergies) and induces financial claim denials.

## 1. Demographic & Clinical Identity Data Elements
Registration workflows must collect:
- Legal Given Name, Preferred Name, Legal Family Name, Suffix.
- Date of Birth (ISO 8601 YYYY-MM-DD) and verified Biological Sex at Birth.
- Gender Identity and Preferred Pronouns (supporting ONC USCDI v3/v4 standards).
- Primary Contact Information: Phone, Secure Email, Verified Physical & Mailing Address.
- Emergency Contacts: Name, Relationship, Legal Authority, 24/7 Telephone Number.
- Primary Care Physician (PCP) and referring provider details with NPI / regulatory registration ID.

## 2. Emergency / Trauma Registration Protocols ("John Doe")
When a patient arrives unconscious or incapacitated without identification:
- **Temporary Identifier Generation**: Deterministic generation of pseudonymous MRN (e.g., `TRAUMA-MALE-20240907-001`).
- **Chain of Custody Tracking**: Physical RFID wristband paired immediately to bed, telemetry, and pre-admission laboratory orders.
- **Reconciliation Workflow**: When legal identity is verified through biometric or familial identification, an administrative reconciliation workflow executes, porting all clinical orders, vitals, and billing items into the verified record without data loss or duplicate artifact creation.
