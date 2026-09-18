---
title: Healthcare Risk Register & Hazard Analysis Template
category: Templates
source: ISO 14971 Medical Devices - Application of Risk Management / NIST SP 800-30
jurisdiction: General Healthcare
version: 2.1
effective_date: 2024-02-15
applicability: Risk Officers, Security Architects, Clinical Safety Officers
---

# Healthcare Risk Register & Hazard Analysis Template

## 1. Risk Evaluation Dimensions in Healthcare
Healthcare risk registers evaluate hazards across 10 standardized domains:
1. **Patient Safety Risk**: Physical injury, clinical deterioration, or mortality.
2. **Privacy Risk**: Unauthorized ePHI disclosure, identity theft, statutory breach.
3. **Cybersecurity Risk**: Ransomware lockouts, malicious data tampering, unauthorized system control.
4. **Availability Risk**: System downtime during emergency clinical workflows.
5. **Data Integrity Risk**: Corrupted lab values, cross-patient chart pollution, misattributed allergy records.
6. **Interoperability Risk**: Failed data exchange with state registries, lost pharmacy orders.
7. **Operational Risk**: Disrupted hospital intake, prolonged patient wait times, staff walkouts.
8. **Regulatory Risk**: HHS OCR fines, CMS billing suspension, FDA warning letters.
9. **Requirement Risk**: Vague specifications leading to unverified software implementations.
10. **Implementation Risk**: Architecture unfeasibility, third-party vendor default, budget exhaustion.

## 2. Risk Scoring Matrix (ISO 14971 / NIST)
- **Likelihood (1 to 5)**: 1: Rare, 2: Unlikely, 3: Moderate, 4: Likely, 5: Almost Certain.
- **Impact (1 to 5)**: 1: Negligible, 2: Minor, 3: Moderate, 4: Critical, 5: Catastrophic (Patient Death / Severe Harm).
- **Risk Severity Score = Likelihood × Impact**:
  - **Low (1 - 6)**: Acceptable with standard engineering controls.
  - **Medium (8 - 12)**: Mitigations required; approved by Engineering Lead.
  - **High (15 - 25)**: Unacceptable; mandates architectural rework and formal sign-off by Chief Medical Officer and CISO.

## 3. Risk Item Structure
```json
{
  "risk_id": "RSK-PAT-003",
  "category": "Patient Safety",
  "description": "Clinician orders potassium chloride infusion without real-time renal function check, risking fatal cardiac arrhythmia in patient with acute kidney injury.",
  "inherent_likelihood": 3,
  "inherent_impact": 5,
  "inherent_severity": 15,
  "mitigation_strategy": "Implement mandatory CDS rule blocking potassium orders when serum creatinine > 2.0 mg/dL or eGFR < 30 mL/min without explicit nephrology sign-off.",
  "residual_likelihood": 1,
  "residual_impact": 5,
  "residual_severity": 5,
  "risk_owner": "Chief Medical Informatics Officer",
  "status": "Mitigated - Verified in Test Suite TC-CDS-042",
  "related_requirement": "REQ-CDS-RENAL-002"
}
```
