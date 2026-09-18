---
title: Cryptographic Protection of ePHI at Rest and in Transit
category: Security
source: FIPS 140-3 / HIPAA Security Rule 45 CFR § 164.312(a)(2)(iv) & (e)(1)
jurisdiction: General Healthcare / US
version: 2.1
effective_date: 2024-01-20
applicability: Databases, Storage Arrays, Network Protocols, Mobile Devices
---

# Cryptographic Protection of ePHI at Rest and in Transit

Encryption provides statutory safe harbor under HIPAA Breach Notification Rule: if encrypted data is lost or stolen, it is not classified as a breach provided the decryption keys remain uncompromised.

## 1. Encryption in Transit
- **Enforce TLS 1.3**: Mandatory for all external and internal web, API, and inter-service communications. TLS 1.2 permitted only with secure cipher suites (ECDHE-ECDSA-AES256-GCM-SHA384). TLS 1.0, 1.1, and all unencrypted HTTP are strictly prohibited.
- **Mutual TLS (mTLS)**: Enforced for service-to-service communication between backend microservices and healthcare integration engines.
- **Strict Transport Security (HSTS)**: Header enforced with minimum max-age of 31,536,000 seconds (1 year) including subdomains.

## 2. Encryption at Rest
- **Database Storage**: Full database volume encryption (AES-256) combined with column-level or application-level encryption for sensitive direct identifiers (SSN, national ID, financial account numbers).
- **Key Management**: Cryptographic keys managed in Hardware Security Modules (HSM) or cloud Key Management Systems (KMS) with automated annual key rotation and complete separation of duties between database administrators and key custodians.
