---
title: Inter-Organizational Healthcare Data Sharing & Transfer Controls
category: Privacy
source: TEFCA (Trusted Exchange Framework and Common Agreement) / Carequality
jurisdiction: US / Global
version: 2.1
effective_date: 2024-03-01
applicability: Health Information Networks, Qualified Health Information Networks (QHINs)
---

# Inter-Organizational Healthcare Data Sharing & Transfer Controls

Modern healthcare relies on cross-organizational data exchange between unaffiliated health systems, regional Health Information Exchanges (HIEs), laboratory networks, and national exchange frameworks like TEFCA.

## 1. TEFCA Governance & Qualified Health Information Networks (QHINs)
- **Common Agreement**: Standardized legal framework defining technical, privacy, and security requirements across nationwide health data exchange.
- **Permitted Exchange Purposes (Standard Operating Procedures)**: Treatment, Payment, Healthcare Operations, Public Health, Individual Access Services (IAS), and Government Benefits Determination.
- **Flow-Down Obligations**: All participants and sub-participants must adhere to identical privacy safeguards and breach notification duties.

## 2. Safeguards for Cross-Border / Cross-System Transfer
- Secure transport enforcing TLS 1.3 with mutual certificate authentication.
- Cryptographic payload signing ensuring non-repudiation of clinical orders and diagnostic findings.
- Re-identification risk assessments prior to transferring large clinical datasets for multi-site clinical research registries.
