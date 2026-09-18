---
title: Comprehensive Audit Logging & Forensic Analysis in Healthcare
category: Security
source: HIPAA Security Rule 45 CFR § 164.312(b) / IHE ATNA Profile
jurisdiction: General Healthcare
version: 2.2
effective_date: 2024-02-10
applicability: EHR Platforms, PACS, Pharmacy Systems, Audit Repositories
---

# Comprehensive Audit Logging & Forensic Analysis in Healthcare

Healthcare audit logs provide the legal and forensic record of every interaction with sensitive patient data. Under HIPAA, audit controls are an addressable specification requiring hardware, software, and procedural mechanisms to record and examine activity in systems containing or using ePHI.

## 1. Mandatory Audit Event Types
The audit subsystem must record:
1. **User Authentication Events**: Successful and failed logons, logoffs, password changes, MFA challenges.
2. **ePHI Access (Read/View)**: Every instance where a patient's chart, record, or specific tab is displayed on screen, including search queries and query results.
3. **ePHI Mutation (Create, Update, Delete)**: Full snapshot or delta of modifications to clinical notes, orders, vitals, or demographics.
4. **Data Export & Printing**: Document generation, PDF export, printing, and external transmission.
5. **Privilege Escalation & Break-Glass**: Administrative role changes and emergency access activations.

## 2. Standard Audit Record Schema (IHE ATNA / RFC 3881)
Every audit log record must contain:
- Exact Timestamp in UTC (RFC 3339 format with millisecond resolution).
- Event Type Code (e.g., DICOM/IHE audit event codes: Patient Record View, Order Created).
- Active User Identity: User ID, Full Name, Clinical Role, Department.
- Subject Patient Identity: Medical Record Number (MRN), Master Patient Index ID.
- Client Device Context: Workstation IP Address, MAC Address, Hostname, Browser User Agent.
- Outcome Indicator: Success, Minor Failure, Serious Failure, Major Failure.

## 3. Log Immutability & Retention
Audit logs must be written to write-once-read-many (WORM) storage or append-only SIEM systems. Audit records must be retained for a minimum of 6 years under federal HIPAA guidelines (or up to 10 years per state laws).
