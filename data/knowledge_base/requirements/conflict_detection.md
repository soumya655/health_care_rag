---
title: Conflict Detection, Inconsistency Resolution & Duplication Analysis
category: Requirements
source: IEEE 29148 / Formal Methods in Requirements Engineering
jurisdiction: General Healthcare
version: 1.7
effective_date: 2024-02-18
applicability: Systems Engineering, Requirements Analysts, Product Owners
---

# Conflict Detection, Inconsistency Resolution & Duplication Analysis

In complex healthcare systems with hundreds of interacting modules and multi-stakeholder input, requirements frequently introduce direct contradictions or duplicative specifications with slight discrepancies.

## 1. Categories of Requirement Conflicts
- **Behavioral Contradiction**: REQ-A states: *"All laboratory results shall be immediately visible to patients upon verification."* while REQ-B states: *"Pathology results indicating malignancy shall be withheld from patient portal for 72 hours to allow physician consultation."* (Resolution: Clarify Cures Act exception rules regarding physician delay).
- **Access Control Contradictions**: Nurse role granted write-access to allergy list in Module A, but designated read-only in Module B.
- **Timing & Performance Contradictions**: Real-time synchronization mandated by clinical module, while reporting module specifies nightly batch processing of the same entity tables.
- **Duplication with Semantic Drift**: Two stakeholders write similar requirements for patient intake with conflicting required field lists (e.g., one requires emergency contact relationship; the other marks it optional).

## 2. Algorithmic Conflict Detection Methodology
1. **Semantic Clustering**: Using dense vector embeddings to cluster requirements with high conceptual similarity.
2. **Entity & Action Matrix**: Extracting (Actor, Action, Resource, Condition) tuples. When two requirements target the identical (Actor, Resource) pair with mutually exclusive Actions or Conditions, an automated conflict alert is generated.
3. **Human Resolution Gate**: All flagged conflicts route to human clinical and architectural review for formal adjudication.
