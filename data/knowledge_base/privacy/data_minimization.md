---
title: Principle of Data Minimization & Minimum Necessary Standard
category: Privacy
source: HIPAA Privacy Rule 45 CFR § 164.502(b) & § 164.514(d) / GDPR Art. 5(1)(c)
jurisdiction: US / EU
version: 1.8
effective_date: 2024-01-22
applicability: Healthcare Software Design, Data Pipelines, API Responses
---

# Principle of Data Minimization & Minimum Necessary Standard

The Minimum Necessary Standard dictates that covered entities and business associates must make reasonable efforts to limit the request, use, and disclosure of protected health information to the minimum amount necessary to accomplish the intended clinical, administrative, or operational purpose.

## 1. Practical Application in Software Architecture
- **API Payload Filtering**: Do not return complete patient graph objects when a service requires only a contact telephone number. Use field masking, GraphQL projections, or FHIR summary modes (`_summary=true`).
- **Database Query Scope**: Administrative reporting scripts must query aggregated metrics rather than pulling individual patient identifiers into temporary files.
- **User Interface Masking**: Mask Social Security Numbers (e.g., `XXX-XX-1234`) and credit card tokens on administrative screens unless the user has elevated privilege and clicks a re-authentication prompt.

## 2. Exceptions to Minimum Necessary
The minimum necessary rule does **not** apply to:
- Disclosures to or requests by a healthcare provider for treatment purposes.
- Uses or disclosures made directly to the individual patient.
- Uses or disclosures made pursuant to an authorization signed by the patient.
- Disclosures required by law (e.g., mandatory reporting of infectious diseases to public health departments).
