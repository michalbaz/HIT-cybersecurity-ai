# AI SOC Copilot — LLM-Based Security Investigation Assistant

## Overview

AI SOC Copilot is an extension of Morpheus Lite (Lab 2a) that introduces a guarded LLM-based investigation layer to assist Security Operations Center (SOC) analysts.

The system provides evidence-based explanations of security alerts, identifies potentially related activity and missing information, generates relevant visualizations, and supports natural-language follow-up questions while preserving human decision authority.

## Motivation

Morpheus Lite provides automated alert detection, predefined investigation findings, XAI explanations, Responsible AI assessments, and a human decision workflow.

However, investigations remain largely alert-centered. Analysts cannot interactively explore available evidence, retrieve related historical records through an investigation assistant, or receive dynamically selected graphical explanations.

AI SOC Copilot extends the existing XAI capabilities to support deeper, interactive security investigations without replacing the detection pipeline.

## Proposed Solution

The project introduces three specialized agents:

| Agent | Responsibility |
| --- | --- |
| XAI Explanation Agent | Analyzes a selected security case, retrieves supporting evidence, identifies potential relationships, and generates relevant visualizations. |
| XAI Chatbot Agent | Answers natural-language follow-up questions, explains investigation findings and existing visualizations, and retrieves additional evidence when necessary. |
| Defender Agent | Screens analyst requests against the permitted investigation scope before they reach the Chatbot Agent. |

The functional agents share restricted, read-only investigation tools. Visualization generation is assigned to the Explanation Agent.

The existing Threat Hunter, RAI Policy, XAI Provider, and Meta-AI components remain part of the automatic Morpheus Lite workflow.

## Main Capabilities

- Case-based security investigations.
- Evidence-grounded explanations and contextual follow-up questions.
- Bounded historical correlation and interpretation of potentially related security events.
- Agent-driven graphical explanations.
- Evidence-based MITRE ATT&CK interpretation.
- Guarded, read-only investigation tools.
- Investigation traceability and human decision authority.

## Supporting Improvements

- Reproducible, parameterized synthetic scenarios inspired by public cybersecurity datasets.
- Improved visibility of incoming telemetry and investigation evidence.
- Dashboard integration for explanations, visualizations, and conversations.

## Project Approach

The project follows a minimal implementation strategy. It reuses existing laboratory components wherever possible and introduces only the functionality necessary to demonstrate and evaluate the proposed architecture.

Controlled synthetic scenarios support evaluation but do not determine the investigation agents' answers. The investigation logic operates on compatible security records independently of their origin.

## Documentation

- [Project Scope and Success Criteria](docs/SCOPE.md)

## Project Status

In development.

The project follows an incremental milestone plan, beginning with scope definition and architecture design, followed by implementation, integration, evaluation, and final delivery.