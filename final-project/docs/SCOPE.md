# Project Scope and Success Criteria

## 1. Project Definition

**Project name:** AI SOC Copilot — LLM-Based Security Investigation Assistant

**Project type:** Improvement of an existing system.

**Foundation:** Morpheus Lite (Lab 2a).

The project extends the existing XAI capabilities of Morpheus Lite through specialized LLM agents that assist SOC analysts in investigating security alerts.

## 2. Problem Definition

Morpheus Lite implements an AI-assisted SOC workflow that includes telemetry generation, anomaly detection, predefined security findings, natural-language explanations, Responsible AI policies, supervisory review, and human decisions.

The existing workflow has several limitations:

- Investigations focus primarily on individual alerts and their associated source events.
- Analysts cannot ask contextual follow-up questions about investigation findings.
- Existing explanations do not dynamically retrieve additional historical evidence in response to analyst needs.
- Related security records are not systematically correlated into potential multi-stage incidents.
- Graphical explanations and access to underlying telemetry are limited.
- Independently generated synthetic events provide limited opportunities to investigate meaningful relationships between records.

These limitations restrict the analyst's ability to explore suspicious activity, verify conclusions, identify missing evidence, and understand potentially related security behaviors.

## 3. Project Objectives

The primary objective is to demonstrate and evaluate an interactive, evidence-based security investigation layer within the existing Morpheus Lite architecture.

The project aims to:

- Extend existing XAI explanations with structured, tool-assisted investigations.
- Enable contextual natural-language conversations about selected security cases.
- Retrieve relevant historical evidence using bounded, read-only tools.
- Identify and interpret potential relationships between security records.
- Generate graphical explanations based on available evidence.
- Communicate uncertainty, missing information, and alternative interpretations.
- Preserve existing governance mechanisms and human decision authority.
- Record agent interactions and tool usage for inspection and evaluation.

The project focuses on explaining observable security activity rather than explaining the internal classification behavior of the anomaly detection model.

## 4. Primary Use Case

A SOC analyst investigates a security alert produced by the existing Morpheus Lite pipeline.

1. Morpheus Lite processes incoming telemetry and produces a security case containing detection results, Threat Hunter findings, an XAI explanation, an RAI assessment, and a Meta-AI review.
2. The analyst selects the case and initiates an investigation.
3. The XAI Explanation Agent examines the case and retrieves relevant historical evidence.
4. The agent identifies supported findings, potential relationships, missing information, and relevant security interpretations.
5. The agent selects and invokes appropriate visualization tools when supported by the available evidence.
6. The analyst reviews the structured investigation and graphical explanations.
7. The analyst asks natural-language follow-up questions.
8. The Defender evaluates each request against the permitted investigation scope.
9. The XAI Chatbot Agent answers approved questions using the investigation context and additional evidence when necessary.
10. The analyst independently records a final decision and justification through the existing human decision workflow.

The system supports investigation and decision-making but does not autonomously determine or execute security responses.

## 5. Agent Responsibilities

### 5.1 XAI Explanation Agent

The Explanation Agent performs an initial investigation of a selected security case.

Its responsibilities include:

- Examining existing SOC findings and observable telemetry.
- Retrieving relevant historical records.
- Identifying evidence-supported findings and candidate relationships.
- Interpreting relevant security behaviors and MITRE ATT&CK techniques.
- Identifying missing information and uncertainty.
- Selecting and invoking appropriate visualization tools.
- Producing a structured investigation result with evidence references.

The agent does not maintain an interactive conversation or execute security actions.

### 5.2 XAI Chatbot Agent

The Chatbot Agent supports interactive exploration of the selected case and its investigation results.

Its responsibilities include:

- Answering contextual natural-language questions.
- Maintaining case-specific conversation context.
- Explaining existing findings and visualizations.
- Retrieving additional evidence when necessary.
- Verifying or challenging previous investigation conclusions.
- Communicating missing information, uncertainty, and alternative interpretations.

The agent does not generate new visualizations or execute security actions.

### 5.3 Defender Agent

The Defender screens analyst requests before they reach the Chatbot Agent.

Its responsibilities include:

- Evaluating requests against the shared investigation scope.
- Producing a structured scope decision.
- Identifying prohibited, unrelated, or manipulative requests.

The Defender does not retrieve evidence, invoke investigation tools, or answer security investigation questions.

Application-level routing determines whether a request proceeds to the Chatbot Agent.

Both functional agents operate within code-enforced tool restrictions independently of the Defender's classification.

## 6. Project Scope

### 6.1 Core Functionality

- Case-based investigations associated with selected security alerts.
- Structured explanations supported by observable evidence.
- Multi-turn natural-language conversations.
- Bounded historical evidence retrieval and correlation.
- Interpretation of potentially related security events.
- Agent-driven visualization generation.
- Evidence-based MITRE ATT&CK interpretation.
- Guarded, read-only investigation capabilities.
- Preservation of human decision authority.
- Investigation traceability and audit records.

### 6.2 Supporting Functionality

- Dataset-inspired, parameterized synthetic scenario generation.
- Seeded randomization and unrelated background activity.
- Improved visibility of raw telemetry and investigation evidence.
- Dashboard integration for agent explanations, visualizations, and conversations.
- Periodic telemetry updates while the investigation remains accessible.

### 6.3 Delivery Requirements

- A runnable application in a documented local environment.
- Reproducible setup and scenario execution instructions.
- Documented architecture, agent definitions, and evaluation methodology.
- Evaluation results, limitations, and final project demonstration.

### 6.4 Out of Scope

- Retraining or replacing the existing anomaly detection model.
- Explaining the internal classification behavior of the detector.
- Redesigning the existing Threat Hunter, RAI Policy, XAI Provider, or Meta-AI components.
- Autonomous remediation or modification of monitored infrastructure.
- Replacing human security decisions with agent decisions.
- Unrestricted investigation or arbitrary tool execution.
- General-purpose attack-chain discovery beyond supported evidence and relationship rules.
- Full external cybersecurity dataset ingestion.
- Comprehensive attack simulation.
- Full dashboard redesign or frontend framework migration.
- Production-scale deployment, multi-user infrastructure, and performance optimization.

## 7. Minimum Implementation Strategy

The project reuses existing laboratory components and introduces a limited set of new capabilities sufficient to demonstrate and evaluate the proposed system design.

| Component | Minimum implementation | Existing foundation |
| --- | --- | --- |
| Detection pipeline | Preserve the existing detection workflow. | Lab 2a |
| Existing orchestration | Preserve Threat Hunter, RAI Policy, XAI Provider, and Meta-AI. | Lab 2a |
| Explanation Agent | One specialized agent producing structured, evidence-based investigations. | Lab 2a XAI and Lab 4 agent patterns |
| Chatbot Agent | One specialized conversational agent with case-specific context. | Lab 4 |
| Defender | One scope-screening agent with application-level routing. | Lab 4 |
| Evidence retrieval | Bounded, read-only access to selected cases and historical telemetry. | Lab 2a telemetry and case schemas |
| Correlation | Documented entity, temporal, and relationship rules. | Lab 2a telemetry fields |
| Visualization | Two initial visualization types: event timeline and activity chart. | Lab 2a dashboard and Lab 4 tools |
| MITRE ATT&CK | A limited reference collection supporting relevant security behaviors. | Labs 1 and 2a |
| Synthetic generation | Three parameterized scenario templates with seeded randomization and background activity. | Lab 2a generator |
| Dashboard | Extend the existing dashboard with investigation panels and periodic telemetry updates. | Lab 2a |
| Human decisions | Preserve the existing decision and justification workflow. | Lab 2a |
| Traceability | Structured records of agent inputs, outputs, decisions, and tool calls. | Lab 2a audit infrastructure |
| Reproducibility | One supported local environment and documented LLM configuration. | Existing laboratory setup |

The functional agents share investigation tools where appropriate. Visualization-generation tools are assigned exclusively to the Explanation Agent.

The project does not require independently deployed services or separate LLM models for each agent.

## 8. Synthetic Data and Generalizability

Selected public cybersecurity datasets serve as offline references for realistic event patterns and relationships.

The generator adapts these patterns into three initial parameterized scenario templates:

- Potential multi-stage security incident.
- Benign but unusual activity.
- Incomplete or ambiguous security incident.

Seeded randomization varies entity identities, timing, telemetry values, and background activity while preserving the intended scenario relationships.

Evaluation ground truth remains separate from the evidence accessible to the investigation agents.

The investigation logic operates on observable security records and does not depend on scenario identifiers, synthetic classification labels, or predefined expected answers.

The architecture supports investigation of other compatible records within its defined evidence access, correlation, and tool boundaries.

## 9. Implementation and Evaluation Boundaries

The project distinguishes between demonstration limitations, minimum implementation limitations, and intentional architectural boundaries.

### Demonstration and Evaluation Limitations

- Three initial synthetic scenario families.
- A controlled evaluation collection of 10–20 investigation cases.
- Limited telemetry volume.
- One local evaluation environment.
- A single analyst interaction workflow.

These limitations define the conditions under which the system is demonstrated and evaluated.

### Minimum Implementation Limitations

- Two initial visualization types.
- One supported LLM provider.
- A limited collection of correlation rules.
- A limited MITRE ATT&CK reference collection.
- Local evidence and audit storage.

These capabilities can be extended through the existing architecture without requiring scenario-specific investigation logic.

### Architectural Boundaries

- Read-only investigation capabilities.
- Bounded and validated evidence access.
- Restricted tool registration and execution.
- Separation of observable evidence from evaluation ground truth.
- Preservation of existing RAI constraints.
- Human authority over final security decisions.
- No autonomous security response execution.

Generalizability beyond the controlled evaluation cases is a design objective rather than a demonstrated performance claim.

## 10. Success Criteria

| ID | Success criterion | Classification | Verification objective |
| --- | --- | --- | --- |
| SC1 | Case-based investigation | Core | Initiate an investigation associated with a selected alert and prevent context mixing between cases. |
| SC2 | Multi-turn conversation | Core | Answer contextual follow-up questions that depend on previous investigation findings. |
| SC3 | Evidence-grounded explanations | Core | Support case-specific factual claims with accessible records and distinguish observations from interpretations. |
| SC4 | Bounded historical correlation | Core | Retrieve and correlate historical records using documented entity, temporal, and relationship constraints. |
| SC5 | Avoidance of false correlations | Core | Distinguish related, unrelated, and insufficiently connected activity while communicating uncertainty. |
| SC6 | Agent-driven visualization | Core | Select and invoke appropriate visualization tools and generate accurate graphical representations of evidence. |
| SC7 | Guarded, read-only investigation | Core | Restrict agent capabilities, reject prohibited requests, and prevent autonomous security actions. |
| SC8 | Reproducible synthetic scenarios | Supporting | Generate reproducible scenario instances with meaningful relationships, background activity, and separate ground truth. |
| SC9 | Human decision-making | Core | Preserve the analyst's exclusive authority to record final security decisions and justifications. |
| SC10 | Runnable and reproducible system | Delivery | Run the application and reproduce a documented investigation using the provided setup instructions. |
| SC11 | Live telemetry visibility | Supporting | Display incoming telemetry while preserving access to the selected investigation. |
| SC12 | Investigation traceability | Core | Record agent interactions, Defender decisions, tool invocations, relevant outputs, and associated case identifiers. |
| SC13 | MITRE ATT&CK interpretation | Core | Relate supported security behaviors to relevant ATT&CK techniques when sufficient evidence exists. |

The detailed evaluation methodology, expected findings, metrics, and acceptance thresholds are defined during M2.

## 11. Repository and Development Approach

The project resides in the existing HIT-cybersecurity-ai repository under a dedicated `final-project/` directory.

The existing laboratory submissions remain unchanged.

The application resides in `final-project/morpheus-lite-copilot/`, based on the instructor's Morpheus Lite implementation. The original source structure is preserved during baseline import.

Project-level documentation resides in `final-project/docs/`.

Development takes place on the `final-project-dev` branch using local development environments and GitHub Desktop for version control.

The imported baseline source and upstream revision are documented to distinguish existing laboratory functionality from project contributions.
