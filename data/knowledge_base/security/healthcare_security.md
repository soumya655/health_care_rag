---
title: Healthcare Cybersecurity & Defense-in-Depth Architecture
category: Security
source: NIST SP 800-66 Rev. 2 / HHS Cybersecurity Performance Goals (CPGs)
jurisdiction: General Healthcare / US
version: 2.4
effective_date: 2024-01-15
applicability: Healthcare Delivery Organizations, Health IT Vendors, Cloud Services
---

# Healthcare Cybersecurity & Defense-in-Depth Architecture

Healthcare infrastructure represents critical national infrastructure subjected to targeted ransomware, state-sponsored data exfiltration, and extortion attacks. Unlike conventional financial IT, cybersecurity controls in healthcare must balance data protection against immediate clinical urgency: security friction must never prevent a physician from accessing emergency resuscitation records.

## 1. Zero Trust Architecture (ZTA) in Healthcare
- **Explicit Verification**: Every access request (human clinician, API client, microservice, IoT medical device) must be authenticated, authorized, and validated against environmental context (IP geolocation, device health posture, active clinical assignment) before granting access.
- **Least Privilege Access**: Access permissions granted solely to the minimum clinical and administrative data sets required to perform the immediate task.
- **Assume Breach Mindset**: Network segmentation isolating clinical workstation LANs, Medical IoT / Biomedical VLANs, core EHR database servers, and public guest Wi-Fi.

## 2. HHS Healthcare Cybersecurity Performance Goals (CPGs)
1. **Essential CPGs**: Universal Multi-Factor Authentication (MFA), Basic Cybersecurity Training, Strong Encryption of ePHI, Revocation of Default Credentials, Vulnerability Management with 30-day remediation SLAs for known exploited vulnerabilities.
2. **Enhanced CPGs**: Asset Inventory & Management, Third-Party Vendor Risk Management, Network Microsegmentation, Immutable Offline Backups for Ransomware Recovery, and Incident Response Tabletop Simulations.
