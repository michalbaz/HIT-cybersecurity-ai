 # Introduction to AI-Enhanced Cybersecurity

Personal course repository for **AI-Enhanced Cybersecurity** (HIT), containing lab works and the final project.

**Name:** Michal Bazarsky

## Labs

| Lab | Topic | Main Files |
| :--- | :--- | :--- |
| **Lab 1** | From CTI to SOC Investigation and MITRE ATT&CK Mapping | [lab1.md](labs/lab1/lab1.md) |
| **Lab 1a** | Raw Security Logs, Rule-Based Detection & SOC Dashboard | [README.md](labs/lab1a/README.md) · [lab1a_report.md](labs/lab1a/lab1a_report.md) |
| **Lab 2** | Anomaly Detection: Isolation Forest vs. Autoencoder with Embeddings | [README.md](labs/lab2/README.md) · [AnomalyDetectionComparison.ipynb](labs/lab2/AnomalyDetectionComparison.ipynb) |
| **Lab 2a** | Morpheus Lite — Human-AI Decision-Making in a SOC (XAI, RAI, Meta-AI) | [README.md](labs/lab2a/README.md) |
| **Lab 4** | LLM Agent Workflow — Pharmacy Info Assistant (Defender + Tools) | [README.md](labs/lab4/README.md) · [AGENT.md](labs/lab4/AGENT.md) |
| **Lab 5** | Accelerated AI for Security Monitoring (Batching, Treelite & Scaling) | [README.md](labs/lab5/README.md) · [REPORT.md](labs/lab5/REPORT.md) |

## Final Project

### AI SOC Copilot — LLM-Based Security Investigation Assistant

An extension of Morpheus Lite (Lab 2a) that integrates a guarded LLM agent to assist SOC analysts in investigating security alerts. The agent analyzes available evidence, explains suspicious activity, identifies missing information, and answers follow-up questions while keeping the final decision in the analyst's hands.

The agent uses visualization tools to illustrate the evidence behind its conclusions and correlates related records to identify potential multi-stage attack chains.

The project also includes supporting improvements to the existing dashboard, telemetry visualization, and synthetic data generation.

**Status:** In development