---
title: Secure Healthcare API Architecture & SMART on FHIR Standards
category: Security
source: ONC 21st Century Cures Act / HL7 SMART App Launch Framework
jurisdiction: US / Global
version: 2.5
effective_date: 2024-02-28
applicability: Healthcare APIs, Third-Party Application Integration, FHIR Endpoints
---

# Secure Healthcare API Architecture & SMART on FHIR Standards

Healthcare APIs expose clinical repositories to external mobile apps, provider networks, and analytical platforms. Secure API design enforces granular authorization, rate limiting, and structured validation to prevent data mass exfiltration.

## 1. SMART on FHIR Authentication & Scopes
- **OAuth 2.0 with PKCE**: Mandated authorization code flow with Proof Key for Code Exchange (RFC 7636) for public clients (mobile apps, single-page web applications).
- **Granular Clinical Scopes**:
  - `patient/Observation.read`: Grants permission to read only lab results and vitals for the authorized patient.
  - `user/Condition.write`: Grants permission to write diagnostic conditions within the logged-in clinician's context.
  - Scopes must follow strict principle of least privilege; broad `*/*.*` scopes are prohibited in production apps.

## 2. API Threat Prevention & Rate Limiting
- **Throttling & DoS Protection**: Tiered rate limits (e.g., 100 requests/minute per client IP for public endpoints; 1000 requests/minute for authenticated partners) to prevent Denial of Service and programmatic scraping.
- **Input Validation & JSON Schema Enforcement**: Strict rejection of payloads containing unexpected fields or non-conforming types, preventing injection attacks.
- **Direct Object Reference (BOLA/IDOR) Prevention**: Validating that the patient identifier in the URL path matches the patient claim bound inside the validated OAuth 2.0 access token.
