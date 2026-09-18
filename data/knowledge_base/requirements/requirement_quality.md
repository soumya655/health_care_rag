---
title: Requirements Quality Criteria & Defect Taxonomy in Healthcare
category: Requirements
source: ISO/IEC/IEEE 29148:2018 / INCOSE Guide for Writing Requirements
jurisdiction: General Healthcare
version: 2.2
effective_date: 2024-02-15
applicability: Requirements Engineers, Systems Analysts, QA Leads
---

# Requirements Quality Criteria & Defect Taxonomy in Healthcare

Poorly specified requirements represent the primary root cause of medical software recalls and clinical workflow defects. Requirements must meet rigorous quality benchmarks before entering development.

## 1. Nine Quality Characteristics of Well-Formed Requirements (ISO 29148)
1. **Unambiguous**: Only one interpretation can be derived by any reader (clinician, developer, tester).
2. **Complete**: Contains all necessary information, conditions, inputs, outputs, and constraints.
3. **Consistent**: Does not contradict any other system, regulatory, or business requirement.
4. **Verifiable (Testable)**: Can be verified through a finite, objective, cost-effective test or demonstration.
5. **Modifiable**: Structured and cross-referenced so changes can be made reliably without unintended side effects.
6. **Traceable**: Origin and downstream implementation artifacts can be definitively tracked.
7. **Feasible**: Capable of being implemented within technical, operational, and budgetary constraints.
8. **Correct**: Accurately conveys the genuine need of the clinical or administrative stakeholder.
9. **Singular**: Expresses a single discrete requirement, avoiding compound run-on logic.

## 2. Common Healthcare Requirement Defects
- **Vague Quantitative Bounds**: "System must load records quickly" (Defect: Incomplete/Untestable) vs. "System SHALL render patient problem list in <= 800 ms at 95th percentile under 500 concurrent users".
- **Ambiguous Scope**: "Clinicians should view records" (Defect: Ambiguous) vs. "Licensed Attending Physicians and Residents assigned to Patient's Care Team SHALL have read-access to Progress Notes and Vitals".
