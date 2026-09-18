---
title: Engineering Privacy Requirements & Data Subject Rights
category: Requirements
source: ISO/IEC 27701 Privacy Information Management / HIPAA Privacy Rule
jurisdiction: General Healthcare
version: 1.9
effective_date: 2024-02-12
applicability: Privacy Engineers, Data Architects, Compliance Officers
---

# Engineering Privacy Requirements & Data Subject Rights

Privacy engineering ensures that privacy principles—such as consent enforcement, purpose limitation, and data minimization—are directly reflected in software data models and service APIs.

## 1. Essential Healthcare Privacy Requirements
1. **Granular Consent Enforcement**: The system SHALL verify active patient consent directives prior to disclosing clinical records to external health information networks or research repositories.
2. **Accounting of Disclosures**: The system SHALL maintain a searchable record of all non-TPO disclosures of a patient's ePHI, recording date, recipient identity, specific data elements shared, and legal basis, accessible upon patient request for a 6-year lookback period.
3. **Sensitive Data Segregation (42 CFR Part 2)**: The system SHALL logically separate or tag substance use disorder, psychotherapy, and behavioral health records, preventing automated disclosure to general medical providers without specific patient authorization.
4. **Automated Right of Access Delivery**: The system SHALL provide authenticated patients with electronic self-service capabilities to download and export their complete electronic health record in standardized formats (C-CDA and FHIR JSON) without fee or artificial delay.
