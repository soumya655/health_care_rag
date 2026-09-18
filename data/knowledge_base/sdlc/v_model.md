---
title: "The V-Model Lifecycle: Verification, Validation, and Medical Devices"
category: SDLC
source: ISO 13485:2016 / IEC 62304 Medical Device Software Life Cycle
jurisdiction: Global / US
version: 2.2
effective_date: 2024-02-05
applicability: Medical Device Software, High-Risk Clinical Software, SaMD
---

# The V-Model Lifecycle: Verification, Validation, and Medical Devices

The V-Model (Verification and Validation Model) provides a structured lifecycle where every specification phase on the left descending branch is directly paired with a corresponding verification and testing phase on the right ascending branch.

## 1. Structural Symmetry of the V-Model
```text
User / Clinical Needs  ────────────────────────────► Clinical Validation & User Acceptance
        │                                                     ▲
        ▼                                                     │
System Requirements (SRS)  ────────────────────────► System Integration Testing
        │                                                     ▲
        ▼                                                     │
Subsystem / Architecture  ─────────────────────────► Subsystem / Integration Testing
        │                                                     ▲
        ▼                                                     │
Detailed Module Design  ───────────────────────────► Unit & Component Testing
        │                                                     ▲
        └──────────────────► Implementation ──────────────────┘
                                (Coding)
```

## 2. Verification vs. Validation in Healthcare
- **Verification ("Did we build the system right?")**: Technical testing confirming that each design output satisfies the specified design input (e.g., verifying that the encryption module uses AES-256 as specified in the SRS).
- **Validation ("Did we build the right system?")**: Clinical testing under simulated or actual operating conditions demonstrating that the software satisfies the genuine clinical user needs and patient safety intentions.

## 3. Mandatory Model for IEC 62304 Compliance
Medical device software safety classification (Class A: No injury; Class B: Non-serious injury; Class C: Death or serious injury) mandates rigorous V-model traceability between hazards, software safety requirements, architectural mitigations, and verification test reports.
