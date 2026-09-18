---
title: Healthcare Cybersecurity Incident Response & Breach Escalation
category: Security
source: NIST SP 800-61 Rev. 2 / HIPAA Breach Notification Rule 45 CFR §§ 164.400-414
jurisdiction: US / Global
version: 2.0
effective_date: 2024-02-18
applicability: Health Systems, Business Associates, Incident Response Teams
---

# Healthcare Cybersecurity Incident Response & Breach Escalation

Healthcare incident response plans must prioritize patient safety and clinical continuity alongside containment, forensic preservation, and statutory breach reporting obligations.

## 1. Incident Severity Classification Matrix
- **Tier 1 (Critical - Patient Safety Impact)**: Ransomware locking EHR, infusion pump network compromise, clinical decision support manipulation. Immediate activation of Hospital Incident Command System (HICS) and conversion to paper chart contingency.
- **Tier 2 (High - Large-Scale Exfiltration)**: Database breach, unauthorized access to > 500 patient records. Activation of legal counsel, forensic IR firm, and cyber insurance.
- **Tier 3 (Medium - Localized ePHI Exposure)**: Lost encrypted laptop without confirmed key compromise, employee snooping on VIP patient chart.
- **Tier 4 (Low - Routine Security Anomaly)**: Isolated phishing email reported and blocked, port scan detected on external perimeter.

## 2. Statutory Breach Notification Timeline (HIPAA)
- **Breach Notification Rule**: Notice to affected individuals must be issued without unreasonable delay and in no case later than **60 calendar days** after discovery of a breach.
- **Breaches Affecting 500+ Individuals**: Immediate notice to prominent media outlets in the jurisdiction and simultaneous notification to the HHS Secretary via the OCR portal.
- **Breaches Affecting < 500 Individuals**: Logged in annual reporting portal to HHS OCR within 60 days of the end of the calendar year.
