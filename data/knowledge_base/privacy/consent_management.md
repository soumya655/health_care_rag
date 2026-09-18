---
title: Patient Consent Models, Directives, and Opt-In/Opt-Out Frameworks
category: Privacy
source: ONC LEAP in Health IT / HL7 FHIR Consent Resource
jurisdiction: General Healthcare
version: 2.0
effective_date: 2024-02-12
applicability: Health Information Exchanges, Clinical Portals, Research Registries
---

# Patient Consent Models, Directives, and Opt-In/Opt-Out Frameworks

Consent management tracks, interprets, and enforces patient preferences regarding the sharing of their medical records across organizational boundaries, research registries, and third-party applications.

## 1. Legal Consent Paradigms
- **Opt-In Model**: Records are excluded from electronic data sharing or Health Information Exchanges (HIE) by default until the patient submits an affirmative written or electronic election.
- **Opt-Out Model**: Patient records are shared across participating network providers automatically unless the patient explicitly files a formal opt-out declaration.
- **Granular Consent**: Patients specify consent based on sensitivity categories (e.g., "Share cardiology and surgical records, but restrict behavioral health, substance abuse, and HIV diagnostic data").

## 2. 42 CFR Part 2 (Substance Use Disorder Confidentiality)
- Regulations governing federally assisted substance use disorder (SUD) programs require strict, specific patient consent before SUD treatment records can be disclosed to other medical providers or insurers.
- Consent must explicitly state: Name of patient, specific disclosing program, recipient entity, specific amount and kind of information, explicit purpose of disclosure, expiration date or condition, and signature of patient.
- General medical consent does **not** cover 42 CFR Part 2 data.
