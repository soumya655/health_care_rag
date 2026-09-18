---
title: Healthcare Session Security & Clinical Workstation Management
category: Security
source: OWASP Session Management / HIPAA 45 CFR § 164.312(a)(2)(iii)
jurisdiction: General Healthcare
version: 1.5
effective_date: 2024-01-18
applicability: Web EHR Clients, Mobile Clinical Apps, Nurse Station Terminals
---

# Healthcare Session Security & Clinical Workstation Management

Clinical environments frequently feature shared workstations in nurse stations, triage rooms, and operating theaters. Unattended active sessions represent one of the most common vectors for unauthorized ePHI inspection and chart pollution.

## 1. Automatic Session Termination (Screen Timeout)
- **Shared Clinical Terminals**: Mandatory inactivity lock after 3 to 5 minutes of no keyboard/mouse interaction. Unlocking requires password re-entry or fast badge tap by the active user.
- **Administrative & Remote Sessions**: Inactivity timeout enforced at 15 minutes.
- **Zero Data Exposure on Lock**: Workstation lock must blur or conceal active clinical charts, lab results, and patient names to prevent casual shoulder surfing by visitors.

## 2. Cryptographic Session Token Hygiene
- **Cookie Security Attributes**: Session cookies must enforce `Secure`, `HttpOnly`, and `SameSite=Strict` (or `SameSite=Lax` for external OAuth callbacks).
- **Token Rotation**: Session IDs must be regenerated upon authentication, privilege elevation, and break-glass activation.
- **Concurrent Session Policy**: Disallowing concurrent sessions for high-privilege administrative accounts; clinical accounts alert users when a new logon terminates an existing active session.
