# Lab 2a: Morpheus Lite — Human-AI Decision-Making in a SOC

In this lab, we ran the Morpheus Lite Agentic SOC pipeline on synthetic security telemetry, inspected alerts across Kafka/Redpanda topics and the Streamlit dashboard, critically evaluated XAI, RAI, and Meta-AI outputs, and recorded a justified human decision.

* **Lab Repository:** [HIT-ai-cybersecurity-labs / lab2a-morpheus-lite](https://github.com/melofon/HIT-ai-cybersecurity-labs/tree/main/labs/lab2a-morpheus-lite)
* **Saved Evidence:** [`evidence/audit.jsonl`](./evidence/audit.jsonl)

---

## 1. Architecture & How the System Works

Instead of one script doing everything, Morpheus Lite splits detection, AI review, and human oversight into five services connected through **Redpanda** (a Kafka-compatible message broker):

```mermaid
flowchart TD
    A["telemetry_generator.py (Synthetic logs)"] -->|raw.logs| B["morpheus_lite_detector.py (Isolation Forest + Fingerprints)"]
    B -->|morpheus.alerts| C["agent_orchestrator.py (Threat Hunter + XAI + RAI + Meta-AI)"]
    C -->|"agent.investigations / agent.explanations / audit.rai / agent.meta_ai"| D["dashboard.py (Streamlit SOC UI :8501)"]
    D <--> E["Human Analyst"]
    D -->|human.decisions| F["Redpanda Console (:8080) & data/audit.jsonl"]
```

* **Redpanda & Redpanda Console (Docker, port `8080`):** Runs the Kafka broker and web UI. As instructed in class, the unused GPU `triton` service was removed from `docker-compose.yml` so both `redpanda` and `redpanda-console` start cleanly (`Up / healthy`).
* **Generator & Detector:** `telemetry_generator.py` creates synthetic logs (`raw.logs`), and `morpheus_lite_detector.py` scores them using Isolation Forest plus per-user behavioral fingerprints (`morpheus.alerts`).
* **Agent Orchestrator (`deterministic` mode):** Started with `$env:MORPHEUS_INFERENCE_PROVIDER="deterministic"` for reproducible outputs. It adds Threat Hunter findings, an XAI explanation, an RAI policy check, and a Meta-AI supervisory review.
* **SOC Dashboard (Streamlit, port `8501`):** Displays alerts and AI outputs so a human analyst makes the final decision instead of letting the AI act automatically. Decisions are written to `human.decisions` and `data/audit.jsonl`.
* **`alert_id` vs. `correlation_id`:** `alert_id` (e.g., `alert-0-131`) is assigned by the detector to identify one case in the dashboard and `human.decisions`. `correlation_id` (e.g., `4093e79c-4d5f-4e11-929b-8638a36d11ff`) starts in the original `raw.logs` event before any alert exists, allowing end-to-end backend tracing across all topics.

![Redpanda Console showing 6 populated topics before decision submission](../misc/lab2a_redpanda_topics.png)
*Redpanda Console showing the 6 populated pipeline topics (`raw.logs`, `morpheus.alerts`, `agent.investigations`, `agent.explanations`, `audit.rai`, `agent.meta_ai`) taken right before submitting the first human decision. The 7th topic (`human.decisions`) is auto-created when clicking **Record decision**.*

---

## 2. Initial Results & Raw Telemetry (`alert-0-131` & `alert-0-132`)

Environment verification passed with `python -m pytest -q` (**5 passed in 0.14s**). After running all five services in deterministic mode and clicking **Fetch new cases from Kafka**, the dashboard loaded **121 cases**: **17 high-risk**, **17 pending human review**, and **0 Meta-AI escalations**.

![Morpheus Lite SOC Dashboard showing 121 cases](../misc/lab2a_dashboard.jpg)

To compare how the pipeline handles a critical threat vs. a routine medium-risk alert, I examined one high-risk case (`alert-0-131`) and one medium-risk case (`alert-0-132`) using both the dashboard and the raw event records in `data/audit.jsonl`:

| Field | `alert-0-131` (High Risk) | `alert-0-132` (Medium Risk) |
| :--- | :--- | :--- |
| **Correlation ID** | `4093e79c-4d5f-4e11-929b-8638a36d11ff` | `ed4fec9d-995c-4822-abf9-f5f4fdffdf82` |
| **User / Host** | `svc-backup` / `vpn-gw` | `bob` / `vpn-gw` |
| **Event Type / Label** | `failed_login` / `suspicious` | `login` / `normal` |
| **Source IP / Country** | `185.220.101.5` / `CN` | `192.168.1.8` / `IL` |
| **Failed Logins** | `23` (`z = 21.69`) | `3` (`z = 1.23`) |
| **Bytes Out** | `40,952,276` (`40.95 MB`, `z = 297.02`) | `439,309` (`0.44 MB`, `z = 1.55`) |
| **Process Count** | `211` (`z = 5.34`) | `72` (`z = 0.07`) |
| **Isolation Forest** | Anomaly (`prediction: -1`, score `-0.0886`) | Normal (`prediction: 1`, score `0.0600`) |
| **Max Fingerprint Z** | `297.0187` (`bytes_out`) | `155.4928` (`login_hour` only) |
| **Risk Score / Provider** | `100` / `deterministic` | `80` / `deterministic` |
| **RAI Output** | `recommend_isolation_with_human_approval` (`human_approval_required: true`, 6 signals) | `increase_monitoring` (`human_approval_required: false`, 1 signal) |
| **Meta-AI Output** | `approve`, `uncertainty: 0.0`, `issues: []` | `approve`, `uncertainty: 0.2`, `issues: []` |

---

## 3. Explanation & Human Decision (XAI + RAI)

![XAI Explanation and Evidence for alert-0-131](../misc/lab2a_xai.jpg)
![RAI Decision and Meta-AI Review for alert-0-131](../misc/lab2a_rai_meta.png)

### What XAI and RAI Showed
* **XAI (`alert-0-131`):** Clearly listed the 6 warning signals (failed logins, large outbound transfer, high process count, unusual country, Isolation Forest anomaly, and `z = 297.0187`) and linked them to the isolation recommendation. However, the dashboard only showed short text labels without the raw numbers (such as `23` failed logins or `40.95 MB` outbound) or confirmation of whether a login actually succeeded.
* **RAI Policy Behavior:** RAI enforced different guardrails by risk threshold. On `alert-0-131` (risk `100`), it allowed recommending isolation (`allowed: true`) but blocked automatic execution by requiring human sign-off (`human_approval_required: true`). On `alert-0-132` (risk `80`), it recommended `increase_monitoring` with `human_approval_required: false`.

### Human Decision & Audit Verification
* **Decision for `alert-0-131` (`escalate`):** Even with a risk score of `100` and 6 strong signals, immediately isolating `vpn-gw` (a shared VPN gateway) could disconnect remote users across the organization. I chose **`escalate`** so the raw telemetry (`185.220.101.5`, `CN`, `40.95 MB` outbound) and login outcome can be verified with proper sign-off before taking `vpn-gw` offline.
* **Audit Trail Check (`data/audit.jsonl`, line 122):** After clicking **Record decision**, the decision and justification were preserved in `data/audit.jsonl` (confirming that the current dashboard does **not** record a timestamp field):

```json
{
  "human_decision": {
    "alert_id": "alert-0-131",
    "correlation_id": "4093e79c-4d5f-4e11-929b-8638a36d11ff",
    "decision": "escalate",
    "justification": "Alert alert-0-131 (risk 100) on vpn-gw shows 6 strong warning signs (failed logins, large outbound data transfer, high process count, unusual country, Isolation Forest anomaly, and z=297.0187). However, the dashboard only shows short summaries without the actual numbers or proof that a login succeeded, and Meta-AI says 0 uncertainty without thinking about what happens if we shut this host down. Since RAI requires human approval and isolating a VPN gateway could disconnect a lot of normal users, I am escalating this so we can check the original logs in raw.logs first before taking vpn-gw offline.",
    "risk_score": 100,
    "rai_recommendation": "recommend_isolation_with_human_approval",
    "meta_ai_disposition": "approve"
  }
}
```

* **Comparison with `alert-0-132` (`request_more_evidence` / false positive):** In the dashboard, `alert-0-132` only showed `fingerprint_z = 155.4928` without explaining which feature spiked, making `request_more_evidence` the right initial call. Inspecting the raw event in `data/audit.jsonl` confirmed it was a `normal` internal login by `bob` from `192.168.1.8` (`IL`) where Isolation Forest scored it normal and only `login_hour` deviated from the baseline.

---

## 4. Meta-AI Evaluation & Suggested Improvements

### What Meta-AI Did Wrong
Across all **121 cases**, Meta-AI produced **0 escalations** (`approved: true`, `disposition: "approve"`, `issues: []`, `questions_or_requests: []`). It acted like a rubber stamp:
* On `alert-0-131` (risk `100`), it returned `uncertainty: 0.0` on a critical shared gateway (`vpn-gw`) without flagging the operational blast radius or missing raw telemetry counts.
* On the 104 risk-80 cases (like `alert-0-132`), it approved every alert with zero follow-up questions even though they were routine events triggered solely by a single `login_hour` z-score spike.

### Solution / What Could Be Done Differently
1. **Show raw telemetry in the dashboard:** Display `src_ip`, `country`, `failed_logins`, `bytes_out`, `process_count`, and per-feature z-scores alongside the XAI bullets so analysts do not need to dig into Redpanda or `audit.jsonl` to verify basic facts.
2. **Make Meta-AI aware of host criticality and single-feature spikes:** High-impact infrastructure like `vpn-gw` should never get `uncertainty: 0.0`; Meta-AI should automatically raise follow-up checks for blast radius and flag when a risk-80 alert comes only from `login_hour` while Isolation Forest marks it normal.
3. **Add UTC timestamps to human decisions:** Include an explicit timestamp when saving records to `human.decisions` and `data/audit.jsonl` so the incident audit trail is complete.
