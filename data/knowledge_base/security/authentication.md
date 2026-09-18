---
title: Healthcare User Authentication & Multi-Factor Authentication (MFA)
category: Security
source: NIST SP 800-63B / HIPAA Security Rule 45 CFR § 164.312(a)(2)(i)
jurisdiction: General Healthcare / US
version: 2.0
effective_date: 2024-01-25
applicability: Clinicians, Administrators, Patient Portal Users, Healthcare APIs
---

# Healthcare User Authentication & Multi-Factor Authentication (MFA)

Authentication establishes verified identity before access to Electronic Protected Health Information (ePHI) is granted. Systems must accommodate fast clinical tap-in workflows while enforcing cryptographic identity assurance.

## 1. Workforce Authentication & Fast-Tap Workflows
- **Clinical Badge Tap (RFID / Proximity Card)**: Clinicians in emergency or intensive care settings require rapid workstation tap-and-go (e.g., Imprivata OneSign) paired with PIN entry or biometric validation.
- **NIST Authenticator Assurance Level 2 (AAL2)**: Administrative, remote, and telehealth access must enforce phishing-resistant MFA (FIDO2 / WebAuthn hardware security keys or authenticator apps with number matching).
- **Prohibited Methods**: SMS-based OTP and unencrypted email verification codes are non-compliant for workforce clinical access due to SIM-swapping and interception vulnerabilities.

## 2. Patient Identity Verification
- Self-service portal registration requires identity proofing compliant with NIST SP 800-63A IAL1 or IAL2, utilizing credit bureau knowledge-based authentication (KBA) or mobile driver's license (mDL) verification for sensitive medical record release.
