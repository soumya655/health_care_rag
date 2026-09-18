---
title: "Medical Data Exchange Architectures: Direct Secure Messaging & DICOM"
category: Interoperability
source: DirectTrust Standards / NEMA DICOM Standard PS3.1-3.22
jurisdiction: Global / US
version: 1.8
effective_date: 2024-01-28
applicability: Provider-to-Provider Communication, Medical Imaging Systems
---

# Medical Data Exchange Architectures: Direct Secure Messaging & DICOM

Healthcare data exchange extends beyond structured tabular clinical records to include point-to-point clinical document exchange and binary diagnostic imaging datasets.

## 1. Direct Secure Messaging (DirectTrust)
- Secure, encrypted, HIPAA-compliant email protocol utilizing S/MIME encryption, X.509 digital certificates, and DNS-based address verification.
- **Clinical Use Case**: Sending C-CDA (Consolidated Clinical Document Architecture) transition-of-care continuity summaries from an acute hospital to an outpatient rehabilitation center.
- **Zero Interception**: Messages are encrypted end-to-end between verified Health Information Service Providers (HISPs).

## 2. DICOM (Digital Imaging and Communications in Medicine)
- Standard for storing, transmitting, and viewing medical imaging across Radiology, Cardiology, and Oncology.
- **DICOM Data Elements**: Combines binary pixel data (uncompressed or JPEG Lossless/2000) with extensive header tags detailing Patient ID, Modality (CT, MRI, Ultrasound, X-Ray), Acquisition Parameters (slice thickness, kilovoltage), and Study Instance UID.
- **DICOMweb**: Modern RESTful web protocols:
  - **WADO-RS**: Web Access to DICOM Objects by RESTful Services (retrieve studies, series, or rendered JPEG/PNG viewports).
  - **STOW-RS**: Storing DICOM objects via HTTP multipart requests.
  - **QIDO-RS**: Querying PACS databases for imaging studies matching clinical parameters.
