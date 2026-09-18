---
title: End-to-End Requirements Traceability Matrix (RTM) Architecture
category: Requirements
source: ISO/IEC/IEEE 29148 / FDA Design Controls 21 CFR § 820.30
jurisdiction: General Healthcare
version: 2.1
effective_date: 2024-01-25
applicability: Quality Management Systems, Verification Engineers, Regulatory Audits
---

# End-to-End Requirements Traceability Matrix (RTM) Architecture

Traceability establishes an unbroken, bidirectional chain of evidence demonstrating that every stakeholder need is captured in system requirements, implemented in software components, verified by objective tests, and mapped to regulatory controls.

## 1. The Healthcare Traceability Chain
A complete healthcare traceability matrix establishes explicit bidirectional links:
```text
Stakeholder Statement (STK-001)
       │
       ▼
System Requirement (REQ-EHR-004)
       │
       ├──► Security Control (SEC-CTL-012: RBAC Policy)
       ├──► Privacy Control (PRIV-CTL-003: Minimization)
       ├──► Compliance Mapping (HIPAA 45 CFR § 164.312(a)(1))
       │
       ▼
Architecture Design Element (ARCH-SVC-AUTH: Token Validator)
       │
       ▼
Source Code Implementation (Git Commit / PR #142)
       │
       ▼
Verification Test Case (TC-E2E-AUTH-008)
       │
       ▼
SRS Specification Section (SRS Doc § 4.3.2)
```

## 2. Impact Analysis & Orphan Detection
- **Forward Traceability**: Demonstrates that every stakeholder requirement is addressed by development and testing. Detects *orphan requirements* (requirements with no test cases).
- **Backward Traceability**: Demonstrates that every line of code or test case traces back to an authorized requirement. Detects *gold plating* (unauthorized features added by developers that introduce security or regulatory risk).
- **Change Impact Analysis**: When a clinical requirement is modified, the automated RTM highlights all affected design documents, security controls, and regression test suites requiring re-execution.
