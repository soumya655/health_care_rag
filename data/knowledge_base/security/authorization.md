---
title: Fine-Grained Authorization & Policy Enforcement in Healthcare
category: Security
source: NIST SP 800-162 / OASIS XACML Standard
jurisdiction: General Healthcare
version: 1.8
effective_date: 2024-02-05
applicability: EHR Systems, Clinical APIs, Microservices Architecture
---

# Fine-Grained Authorization & Policy Enforcement in Healthcare

Authorization determines whether an authenticated entity has the right to inspect, create, modify, or delete a specific clinical resource. Simple role-based models are insufficient in healthcare: an authorized physician should only view records of patients with whom they maintain an active treatment relationship.

## 1. Attribute-Based Access Control (ABAC) in Clinical Systems
ABAC evaluates multidimensional attributes before granting record access:
- **Subject Attributes**: Role (e.g., Attending Physician, Registered Nurse, Billing Clerk), Specialty (e.g., Oncology, Psychiatry), Department, Facility Affiliation.
- **Resource Attributes**: Patient ID, Data Sensitivity Level (e.g., General Medical, Behavioral Health, Substance Abuse 42 CFR Part 2, HIV Status), Authoring Clinician.
- **Action Attributes**: Read, Write, Sign, Append, Delete, Export.
- **Contextual / Environmental Attributes**: Current Shift Time, Physical Terminal Location (e.g., ICU workstation vs. remote public IP), Active Clinical Relationship (patient on physician's inpatient census).

## 2. Policy Enforcement Points (PEP) and Policy Decision Points (PDP)
Clinical APIs must intercept all resource requests at a centralized PEP, passing token claims and resource IDs to the PDP to execute deterministic policy rules before returning data.
