---
title: Healthcare Interoperability Frameworks & Levels of Integration
category: Interoperability
source: HIMSS Definition of Interoperability / ONC Cures Act Interoperability Rule
jurisdiction: Global / US
version: 2.3
effective_date: 2024-01-10
applicability: Enterprise Health Information Exchange, Clinical Interface Engines
---

# Healthcare Interoperability Frameworks & Levels of Integration

Healthcare interoperability enables distinct information systems and devices to access, exchange, integrate, and cooperatively use data in a coordinated manner within and across organizational, regional, and national boundaries.

## 1. The Four Levels of Healthcare Interoperability (HIMSS)
1. **Foundational Interoperability**: Establishes the inter-system communication requirements (TCP/IP, HTTP/HTTPS, WebSockets) allowing data exchange from one system to another without requiring the receiving system to interpret the payload.
2. **Structural (Syntactic) Interoperability**: Defines the structure, syntax, and packaging of data exchange (HL7 v2.x, HL7 v3 CDA, HL7 FHIR, DICOM). The receiving system can parse and store discrete data fields in matching schema tables.
3. **Semantic Interoperability**: Standardizes vocabulary, terminology, and coding systems (SNOMED CT, LOINC, RxNorm, ICD-10-CM) so that systems exchange shared meaning. A blood pressure reading encoded in LOINC `85354-9` is interpreted identically across any receiving clinical decision support engine.
4. **Organizational Interoperability**: Governs inter-organizational trust agreements, consent policies, legal frameworks (TEFCA), and clinical workflows enabling sustainable shared care.

## 2. USCDI (United States Core Data for Interoperability)
The ONC USCDI sets the mandatory standardized set of health data classes and constituent data elements for nationwide, interoperable health information exchange.
- **Key Data Classes**: Patient Demographics, Vital Signs, Smoking Status, Medications, Allergies, Laboratory Results, Clinical Notes, Problems/Conditions, Immunizations, Diagnostic Imaging, Assessment and Plan of Treatment, Care Team Members, Goals, and Social Determinants of Health (SDOH).
