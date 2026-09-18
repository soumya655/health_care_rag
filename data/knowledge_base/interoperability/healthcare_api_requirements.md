---
title: Healthcare API Engineering Requirements & Performance Standards
category: Interoperability
source: ONC § 170.315(g)(10) Standardized API for Patient & Population Services
jurisdiction: US / Global
version: 2.1
effective_date: 2024-02-20
applicability: Health IT Vendors, API Gateways, Microservice Developers
---

# Healthcare API Engineering Requirements & Performance Standards

Under federal interoperability mandates (including ONC Cures Act § 170.315(g)(10)), certified healthcare systems must provide standardized, open, secure FHIR APIs for both single-patient queries and multi-patient population-level exports.

## 1. Population-Level Export (FHIR Bulk Data Access)
- **Asynchronous Protocol**: Handling queries for thousands of patients (e.g., all patients in an Accountable Care Organization) via an asynchronous pattern:
  1. Client sends `POST [base]/Group/123/$export` with `Prefer: respond-async`.
  2. Server responds immediately with HTTP `202 Accepted` and a `Content-Location` polling URL.
  3. Client polls status header until job completes.
  4. Server returns HTTP `200 OK` with a JSON manifest listing pre-generated NDJSON (Newline Delimited JSON) downloadable file URLs.
- **Backend Services Authentication**: SMART on FHIR Backend Services specification using asymmetric RSA/ECDSA signed JWTs (private key JWT) rather than interactive OAuth authorization codes.

## 2. API Performance & Availability SLAs
- **Latency**: Single-resource read queries must respond within **< 200 ms** at the 95th percentile.
- **Availability**: Core clinical APIs must maintain **99.9%** availability (excluding scheduled maintenance windows communicated 7 days in advance).
- **Graceful Degradation**: When downstream legacy database queries slow down, API gateways must return structured HTTP `503 Service Unavailable` with a `Retry-After` header rather than dropping connections.
