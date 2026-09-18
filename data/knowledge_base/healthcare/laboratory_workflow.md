---
title: Laboratory Information Management System (LIMS) Workflows
category: Healthcare
source: CLSI Standards / College of American Pathologists (CAP) Checklist
jurisdiction: General Healthcare
version: 1.7
effective_date: 2024-02-10
applicability: Clinical Chemistry, Hematology, Microbiology, Molecular Pathology
---

# Laboratory Information Management System (LIMS) Workflows

The laboratory workflow handles diagnostic specimen tracking from phlebotomy order through analyzer communication to validated result publishing. Accuracy, specimen provenance, and turnaround time (TAT) are critical performance parameters.

## 1. Specimen Journey & Chain of Custody
- **Collection**: Order generation generates 2D barcode labels detailing Specimen ID, Patient Identifier, Tube Type (e.g., EDTA, Heparin, Serum Separator), and Collection Draw Order.
- **Accessioning**: Specimen scanned upon arrival at central lab receiving; checks for hemolysis, lipemia, icterus, and insufficient volume.
- **Instrumentation Interface**: Bidirectional communication with automated clinical analyzers via ASTM E1381/E1394 or HL7 v2.x (e.g., ORU^R01 messages).
- **Autoverification**: High-throughput rule engines autoverify normal result ranges, routing abnormal or panic-level values to senior medical technologists for manual review.

## 2. Critical Panic Value Alerting
- Panic values (e.g., Blood Glucose < 40 mg/dL or > 500 mg/dL; Platelets < 20,000/uL; Troponin I elevated above acute MI cutoff) mandate closed-loop communication.
- The system must require documenting the name of the licensed clinical provider who received the verbal critical read-back, the timestamp, and the technologist's credentials within 15 minutes of result validation.
