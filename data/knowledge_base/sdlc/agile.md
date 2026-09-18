---
title: "Agile Methodologies in Healthcare: Scrum, Kanban, and Compliance"
category: SDLC
source: Agile Alliance / AAMI TIR45 Guidance on Agile in Medical Devices
jurisdiction: General Healthcare
version: 2.1
effective_date: 2024-01-20
applicability: Healthcare Software Engineering, Product Teams, Digital Health
---

# Agile Methodologies in Healthcare: Scrum, Kanban, and Compliance

Agile methodologies (Scrum, Kanban) emphasize iterative delivery, cross-functional collaboration, and rapid response to change. While widely adopted in consumer tech, Agile in healthcare must reconcile fast iteration with stringent regulatory documentation, formal verification, and clinical safety gates.

## 1. Reconciling Agile with Healthcare Regulatory Mandates (AAMI TIR45)
- **Living Documentation**: Rather than producing massive documentation at the end of the waterfall cycle, Agile teams treat requirements, architecture, and verification tests as living artifacts updated continuously during each sprint.
- **Definition of Done (DoD)**: Must incorporate regulatory and security milestones:
  - Unit test coverage >= 85%.
  - Static application security testing (SAST) zero high/critical vulnerabilities.
  - Clinical workflow peer review sign-off.
  - Traceability matrix link verified between user story, code PR, and automated test.
  - HIPAA security impact assessment completed.

## 2. When to Use Pure Agile in Healthcare
- **Suitable For**: Low-risk patient-facing portals, administrative scheduling tools, non-clinical analytics dashboards, and exploratory proof-of-concept tools where failure consequences do not impact clinical care.
- **Unsuitable For**: Embedded medical device software, radiation oncology control software, closed-loop insulin delivery algorithms, or systems subject to formal pre-market FDA 510(k) approval without specialized adaptations.
