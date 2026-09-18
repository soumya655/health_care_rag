---
title: De-Identification Methodologies for Healthcare Research & AI
category: Privacy
source: HIPAA Privacy Rule 45 CFR § 164.514(b) / NIST IR 8053
jurisdiction: US / General Healthcare
version: 2.2
effective_date: 2024-01-30
applicability: Secondary Data Use, Machine Learning, Clinical Analytics
---

# De-Identification Methodologies for Healthcare Research & AI

De-identification transforms protected health information so that the information cannot be used to identify an individual. De-identified health data is no longer subject to HIPAA Privacy Rule restrictions.

## 1. The Two Statutory De-Identification Standards
### A. Safe Harbor Method (45 CFR § 164.514(b)(2))
Requires the complete removal of all **18 specified direct identifiers** (names, addresses, dates except year, phone/fax, emails, SSN, MRN, account numbers, license numbers, device serial numbers, URLs, IP addresses, biometrics, photos, etc.) AND the covered entity must have **no actual knowledge** that the remaining information could be used alone or in combination with other information to identify an individual.

### B. Expert Determination Method (45 CFR § 164.514(b)(1))
A person with appropriate knowledge of and experience with generally accepted statistical and scientific principles for rendering information not individually identifiable applies statistical methods:
- Calculates risk of re-identification based on population uniqueness, data linkage capabilities, and external databases.
- Certifies that the risk is very small that the information could be used by an anticipated recipient to identify the subject.
- Documents the methods, results, and analysis in a formal cryptographic evaluation report.

## 2. Limited Data Sets (LDS) & Data Use Agreements (DUA)
A Limited Data Set excludes direct identifiers but retains city, state, ZIP code, and complete dates (admission, birth, discharge). Permitted solely for research, public health, or healthcare operations under a legally binding Data Use Agreement (DUA) prohibiting re-identification attempts.
