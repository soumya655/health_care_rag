---
title: Requirements Traceability Matrix (RTM) Structured Template
category: Templates
source: ISO/IEC/IEEE 29148 / FDA CDRH Design Controls Guidance
jurisdiction: General Healthcare
version: 2.0
effective_date: 2024-02-10
applicability: Quality Assurance, Regulatory Compliance, Verification Teams
---

# Requirements Traceability Matrix (RTM) Structured Template

The Requirements Traceability Matrix establishes end-to-end evidence linking stakeholder expectations to verified software deliverables and compliance controls.

## Tabular RTM Schema

| Stakeholder Need ID | Requirement ID | Requirement Description | Category | Security / Privacy Control | Compliance Citation | Architecture Component | Verification Test ID | SRS Section | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **STK-CLIN-01** | **REQ-AUTH-001** | Clinician MFA enforcement via FIDO2 keys | Security | SEC-CTL-01: AAL2 Authenticator | HIPAA § 164.312(a)(2)(i) | `AuthService / WebAuthn` | `TC-SEC-MFA-01` | § 5.3.1 | Approved |
| **STK-CLIN-02** | **REQ-RBAC-002** | Treatment team census access restriction | Security | SEC-CTL-04: Census ABAC Filter | HIPAA § 164.312(a)(1) | `PolicyEngine / PEP` | `TC-SEC-ABAC-04` | § 5.3.2 | Approved |
| **STK-EMRG-01** | **REQ-EMRG-003** | Break-Glass emergency access override | Functional | SEC-CTL-08: Break-Glass Escalation | HIPAA § 164.312(a)(2)(ii) | `AccessService / Override` | `TC-E2E-EMRG-02` | § 3.2.4 | Approved |
| **STK-PRIV-01** | **REQ-AUDT-004** | Immutable audit logging of ePHI views | Security | SEC-CTL-12: ATNA Audit Emitter | HIPAA § 164.312(b) | `AuditService / WORM` | `TC-AUD-LOG-05` | § 5.3.3 | Approved |
| **STK-INTG-01** | **REQ-FHIR-005** | FHIR R4 Patient resource REST endpoint | Interoperability | PRIV-CTL-02: Scoped OAuth Token | ONC § 170.315(g)(10) | `FHIRGateway / PatientController` | `TC-API-FHIR-01` | § 4.3.1 | Approved |
| **STK-PHAR-01** | **REQ-BCMA-006** | Bedside barcode medication verification | Safety | SAFE-CTL-03: Five Rights Verifier | Joint Commission NPSG.03 | `BCMAService / ScannerInterface` | `TC-MED-BCMA-03` | § 3.3.1 | Approved |
| **STK-PAT-01** | **REQ-PORT-007** | Immediate patient portal lab result release | Functional | PRIV-CTL-06: Direct EHI Release | Cures Act Info Blocking Rule | `PortalService / LabViewer` | `TC-USR-PORT-02` | § 3.4.2 | Approved |
