---
title: Role-Based Access Control (RBAC) & Break-Glass Emergency Protocols
category: Security
source: HIPAA Security Rule 45 CFR § 164.312(a)(1) / ISO 22600
jurisdiction: General Healthcare
version: 2.3
effective_date: 2024-02-15
applicability: Hospital Inpatient, Ambulatory Care, Emergency Services
---

# Role-Based Access Control (RBAC) & Break-Glass Emergency Protocols

Healthcare RBAC establishes foundational functional roles while implementing safe override procedures for unexpected clinical emergencies.

## 1. Standard Clinical Role Hierarchy
- **Attending / Resident Physician**: Full read/write access to assigned patient history, orders, clinical notes, and diagnostic results; write-access for prescriptions and discharge orders.
- **Registered Nurse (RN)**: Read access to clinical orders and history; write access to vitals, nursing progress notes, medication administration records (MAR), and intake assessments.
- **Pharmacist**: Read access to clinical diagnoses, lab results, and medication orders; write access to pharmacy notes, order verification, and dispensing records.
- **Laboratory Technologist**: Read access to lab orders and collection data; write access to lab result entry and instrument autoverification flags.
- **Medical Billing Specialist**: Read access to demographic data, insurance policies, ICD-10/CPT codes, and itemized billing charges. Direct access to confidential psychiatric therapy notes is explicitly restricted.

## 2. Emergency "Break-Glass" Access Override Protocol
When an unassigned clinician encounters an acute emergency (e.g., cardiac arrest in the hallway or trauma admission):
- The clinician clicks the explicit **Break-Glass** action button.
- The system prompts for a mandatory clinical justification reason (e.g., "Code Blue Resuscitation", "Acute Surgical Deterioration").
- Access to the full patient chart is immediately unlocked for a limited duration (e.g., 4 hours).
- **Mandatory Escalated Audit Trigger**: An automated high-priority audit event is dispatched to the Chief Medical Officer and Information Security Privacy Officer. An automated review notice is queued requiring post-event justification review within 24 hours.
