---
title: Fast Healthcare Interoperability Resources (HL7 FHIR Release 4)
category: Interoperability
source: HL7 FHIR Release 4 (R4) Specification / US Core Implementation Guide
jurisdiction: Global / US
version: 3.0
effective_date: 2024-01-15
applicability: Modern EHRs, Health Apps, Cloud Integration, SMART on FHIR
---

# Fast Healthcare Interoperability Resources (HL7 FHIR Release 4)

HL7 FHIR (Fast Healthcare Interoperability Resources) represents the contemporary standard for healthcare data exchange, combining the best features of HL7 v2, v3, and CDA with modern web technologies: RESTful APIs, JSON/XML payloads, OAuth 2.0 security, and semantic terminology binding.

## 1. Core Architectural Concepts
- **Resources**: Modular, discrete granular data models representing distinct clinical and administrative concepts. Each resource has a standardized URI, schema, versioning metadata, and human-readable narrative (`<text>`).
- **RESTful Interactions**: Standard HTTP verbs:
  - `GET [base]/Patient/123`: Read a specific patient resource.
  - `POST [base]/Observation`: Create a new lab or vital sign observation.
  - `PUT [base]/Condition/456`: Update an existing diagnostic condition.
  - `GET [base]/Observation?patient=123&code=85354-9`: Search for blood pressure readings for a specific patient.

## 2. Key Clinical Resources
- **Patient**: Demographics, identifiers, contact information, primary language.
- **Encounter**: Hospital admission, outpatient visit, or virtual telehealth session.
- **Practitioner & PractitionerRole**: Clinician credentials, NPI, and departmental roles.
- **Observation**: Diagnostic measurements, vital signs, lab results, social history.
- **Condition**: Clinical problems, diagnoses, and health concerns.
- **DiagnosticReport**: Multimodal laboratory or imaging reports combining findings, textual interpretations, and referenced binary files.
- **MedicationRequest**: Clinician prescription or medication administration order.
- **Consent**: Patient directives governing data sharing and treatment authorization.
