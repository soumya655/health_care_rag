---
title: Healthcare Ambiguity Detection & Linguistic Precision Rules
category: Requirements
source: IEEE Std 830 / NASA Formal Requirements Synthesis Guidelines
jurisdiction: General Healthcare
version: 1.9
effective_date: 2024-01-30
applicability: Requirements Engineering, NLP Analysis, Verification Agents
---

# Healthcare Ambiguity Detection & Linguistic Precision Rules

Linguistic ambiguity in healthcare specifications creates dangerous assumptions during coding, resulting in software that behaves unpredictably during clinical emergencies.

## 1. Taxonomy of Ambiguity
- **Lexical Ambiguity**: A single word has multiple clinical meanings (e.g., "discharge" can mean patient discharge from hospital, wound fluid discharge, or electrical defibrillation discharge).
- **Syntactic Ambiguity**: Sentence structure allows multiple groupings (e.g., "The system shall alert physicians and nurses with overdue medication orders" — does "overdue" apply to nurses or both?).
- **Semantic (Vague) Ambiguity**: Use of subjective, non-measurable adjectives and adverbs:
  - *Weak words to flag*: "appropriate", "efficient", "user-friendly", "timely", "fast", "adequate", "robust", "as soon as possible", "normally", "frequently", "periodically".
- **Passive Voice Without Actor**: "Patient records shall be audited" (Who audits them? How often? What triggers it?).

## 2. Automated Ambiguity Detection Heuristics
An automated requirement quality analyzer should flag:
1. Presence of modal auxiliaries other than RFC 2119 standards ("can", "could", "might", "should" where "shall" is mandatory).
2. Omission of explicit subject actors (specifying which precise clinical role executes the action).
3. Missing exceptional condition handling ("System shall dispense medication" without defining behavior when stock is empty or barcode is unreadable).
