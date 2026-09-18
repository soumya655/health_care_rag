---
title: Protected Health Information (PHI) Classification & Handling
category: Privacy
source: HIPAA Privacy Rule 45 CFR § 164.502 / EU GDPR Art. 9
jurisdiction: US / EU
version: 2.1
effective_date: 2024-02-01
applicability: Data Engineering, EHR Developers, Database Architects
---

# Protected Health Information (PHI) Classification & Handling

Protected Health Information (PHI) encompasses any individually identifiable health information held or transmitted by a covered entity or business associate, in any form or media (electronic, paper, or oral).

## 1. The 18 HIPAA Direct Identifiers
Under 45 CFR § 164.514, health data is individually identifiable if it is associated with any of the following 18 elements:
1. Names of patients and relatives.
2. All geographic subdivisions smaller than a state (street address, city, county, precinct, ZIP code except initial 3 digits under specific population rules).
3. All elements of dates (except year) directly related to an individual (birth date, admission date, discharge date, date of death) and all ages over 89.
4. Telephone numbers.
5. Fax numbers.
6. Electronic mail addresses.
7. Social Security numbers.
8. Medical record numbers (MRN).
9. Health plan beneficiary numbers.
10. Account numbers.
11. Certificate/license numbers.
12. Vehicle identifiers and serial numbers, including license plates.
13. Device identifiers and serial numbers (e.g., pacemaker serial number).
14. Web Universal Resource Locators (URLs).
15. Internet Protocol (IP) address numbers.
16. Biometric identifiers, including finger and voice prints.
17. Full face photographic images and comparable images.
18. Any other unique identifying number, characteristic, or code.

## 2. GDPR Special Category Data (Article 9)
Under the European Union General Data Protection Regulation (GDPR), "data concerning health", genetic data, and biometric data are classified as Special Category Data. Processing is prohibited unless specific legal exemptions apply (explicit consent, medical diagnosis, public health necessity, or social security law).
