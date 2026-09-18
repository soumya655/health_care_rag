---
title: Healthcare Revenue Cycle & Clinical Billing Workflows
category: Healthcare
source: HFMA Revenue Cycle Principles / CMS Claims Processing Manual
jurisdiction: US / Multi-Payer
version: 2.2
effective_date: 2024-01-30
applicability: Hospital Revenue Cycle, Physician Practice Billing, Clearinghouses
---

# Healthcare Revenue Cycle & Clinical Billing Workflows

Healthcare revenue cycle management (RCM) transforms clinical documentation into compliant, reimbursable insurance claims while managing patient financial responsibility. The system must navigate complex payer policies, prior authorizations, and regulatory billing rules.

## 1. Charge Capture and Clinical Coding
- **Encounter Documentation**: Clinical procedures, surgical notes, and physician visits translate into standard billing codes:
  - **CPT / HCPCS**: Procedural coding (e.g., 99214 for level 4 office visit; 47562 for laparoscopic cholecystectomy).
  - **ICD-10-CM**: Medical necessity diagnosis codes justifying the corresponding procedure.
  - **DRG (Diagnosis Related Groups)**: Inpatient bundled prospective payment classifications.
- **National Correct Coding Initiative (NCCI) Edits**: Automated validation preventing unbundling of mutually exclusive procedures on the same date of service.

## 2. Electronic Claims Processing (EDI Standards)
- **HIPAA X12 270/271**: Real-time insurance eligibility inquiry and response.
- **HIPAA X12 278**: Prior authorization request and response for high-cost imaging and specialty surgeries.
- **HIPAA X12 837 (837I Inpatient, 837P Professional)**: Electronic healthcare claim submission.
- **HIPAA X12 835**: Electronic Remittance Advice (ERA) detailing adjudication, paid amounts, contractual write-offs, and patient co-pay/deductible responsibility.
