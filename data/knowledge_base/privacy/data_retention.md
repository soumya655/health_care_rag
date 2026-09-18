---
title: Healthcare Data Retention Schedules & Secure Disposal Protocols
category: Privacy
source: AHIMA Record Retention Standards / HIPAA 45 CFR § 164.310(d)(2)(i)
jurisdiction: US / General Healthcare
version: 1.6
effective_date: 2024-02-08
applicability: Data Storage, Cloud Archiving, Data Life Cycle Management
---

# Healthcare Data Retention Schedules & Secure Disposal Protocols

Healthcare data retention balances historical clinical utility, medical malpractice statutes of limitations, pediatric maturity horizons, and privacy risks associated with holding obsolete data.

## 1. Statutory Retention Baselines
- **Adult Medical Records**: General consensus requires retention for a minimum of **7 to 10 years** from the date of the last clinical encounter.
- **Pediatric Medical Records**: Records of minor patients must be retained for the period of adult retention **calculated from the date the minor reaches the age of majority** (e.g., age 18 + 7 years = age 25).
- **Mammography Screening Records**: Federal Mammography Quality Standards Act (MQSA) requires retention for 10 years.
- **HIPAA Compliance Records**: All policies, risk assessments, training records, audit logs, and BAA agreements must be preserved for **6 years** from the date of creation or last effective date.

## 2. Cryptographic & Physical Sanitization (NIST SP 800-88 Rev. 1)
- **Clear**: Overwriting storage space with non-sensitive data using standard read/write commands.
- **Purge**: Executing cryptographic erase (Cryptographic Erase - CE) by destroying the media encryption keys (MEK), rendering data unrecoverable.
- **Destroy**: Physical degaussing, disintegration, incineration, or shredding of magnetic and solid-state storage media.
