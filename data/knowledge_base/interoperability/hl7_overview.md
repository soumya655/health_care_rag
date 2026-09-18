---
title: Health Level Seven (HL7) Version 2 Standards & Integration Engines
category: Interoperability
source: HL7 International Standard Version 2.5.1 / 2.8
jurisdiction: Global
version: 2.0
effective_date: 2024-01-25
applicability: Hospital Interface Engines, LIS, RIS, Pharmacy Systems, Legacy EHRs
---

# Health Level Seven (HL7) Version 2 Standards & Integration Engines

Despite the advent of modern RESTful APIs, HL7 Version 2 (HL7 v2.x) remains the operational workhorse of hospital internal communication, driving real-time point-to-point data exchange over TCP/IP MLLP (Minimal Lower Layer Protocol).

## 1. Segment-Based Pipe-and-Hat Syntax
HL7 v2 messages consist of sequential segments terminated by carriage returns (`\r`), with fields delimited by pipes (`|`), components by carets (`^`), subcomponents by ampersands (`&`), and repetition by tildes (`~`).

### Example: ADT^A01 (Admission Message)
```hl7
MSH|^~\&|EPIC|HOSPITAL|LIS|LAB|20240907083000||ADT^A01|MSG00001|P|2.5.1
EVN|A01|20240907083000
PID|1||MRN987654^^^HOSPITAL^MR||DOE^JOHN^A||19750512|M|||123 ELM ST^^METROPOLIS^NY^10001||555-0199|||S
PV1|1|I|ICU^BED01^ROOM101||||12345^SMITH^ALICE^MD|||SUR|||||||ADM|20240907083000
```

## 2. Core Clinical Message Types
- **ADT (Admission, Discharge, Transfer)**: Patient registration, bed transfer, discharge notification.
- **ORM (Order Message)**: Clinician orders for lab tests, radiology imaging, or medications.
- **ORU (Observation Result - Unsolicited)**: Diagnostic lab results, pathology reports, and radiology narratives transmitted from diagnostic systems back to the EHR.
- **SIU (Scheduling Information Unsolicited)**: Notification of new, modified, or canceled patient appointments.
- **ACK (General Acknowledgment)**: Positive (`AA`) or negative (`AE`/`AR`) receipt confirmation.

## 3. Interface Engines (Mirth Connect / NextGen Connect, Rhapsody)
Healthcare integration architectures utilize centralized interface engines to handle message transformation, filtering, protocol conversion (MLLP to HTTPS/REST), and routing between heterogeneous proprietary hospital systems.
