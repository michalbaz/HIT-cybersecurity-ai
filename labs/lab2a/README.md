# Lab 2a: Morpheus Lite — Human-AI Decision-Making in a SOC

In this lab, I ran the Morpheus Lite SOC system using simulated security logs, checked the alerts in Redpanda Console and the Streamlit dashboard, reviewed what the AI layers (XAI, RAI, and Meta-AI) produced, and recorded my own human decision.

* **Lab Repository:** [HIT-ai-cybersecurity-labs / lab2a-morpheus-lite](https://github.com/melofon/HIT-ai-cybersecurity-labs/tree/main/labs/lab2a-morpheus-lite)
* **Saved Evidence:** [`evidence/audit.jsonl`](./evidence/audit.jsonl)

---

## 1. Architecture & How the System Works

Instead of one big script doing everything, Morpheus Lite splits the work into five parts connected through **Redpanda** (which works like Kafka—a message board with separate channels called topics):

```mermaid
flowchart TD
    A["telemetry_generator.py (Creates fake logs)"] -->|raw.logs| B["morpheus_lite_detector.py (Scores risk & creates alerts)"]
    B -->|morpheus.alerts| C["agent_orchestrator.py (Threat Hunter + XAI + RAI + Meta-AI)"]
    C -->|"agent.investigations / agent.explanations / audit.rai / agent.meta_ai"| D["dashboard.py (Streamlit SOC UI :8501)"]
    D <--> E["Human Analyst"]
    D -->|human.decisions| F["Redpanda Console (:8080) & data/audit.jsonl"]
```

* **Redpanda & Redpanda Console (Docker, port `8080`):** Holds the message channels and gives us a web page to inspect the raw messages. As done in class, I removed the unused GPU `triton` section from `docker-compose.yml` so both `redpanda` and `redpanda-console` start cleanly (`Up / healthy`).
* **Generator & Detector:** `telemetry_generator.py` creates simulated security logs (`raw.logs`), and `morpheus_lite_detector.py` scores them using an Isolation Forest model plus each user's normal activity profile (`morpheus.alerts`).
* **Agent Orchestrator (`deterministic` mode):** Started with `$env:MORPHEUS_INFERENCE_PROVIDER="deterministic"` so it uses fixed rules instead of a local LLM (Ollama) and gives consistent results. It adds Threat Hunter notes, an explanation (**XAI**), a policy check (**RAI**), and a self-check (**Meta-AI**).
* **SOC Dashboard (Streamlit, port `8501`):** Shows the alerts and AI notes so a human makes the final call instead of letting the system act on its own. Decisions are saved to `human.decisions` and `data/audit.jsonl`.
* **`alert_id` vs. `correlation_id`:** `alert_id` (like `alert-0-131`) is created by the detector so you can pick a case in the dashboard. `correlation_id` (like `4093e79c-4d5f-4e11-929b-8638a36d11ff`) is created with the very first raw log, which lets you follow the same event from start to finish across all channels.

![Redpanda Console showing 6 active channels before decision submission](../misc/lab2a_redpanda_topics.png)
*Redpanda Console showing the 6 active channels (`raw.logs`, `morpheus.alerts`, `agent.investigations`, `agent.explanations`, `audit.rai`, `agent.meta_ai`) right before submitting the first human decision. The 7th channel (`human.decisions`) is created automatically after clicking **Record decision**.*

---

## 2. Initial Results (`alert-0-131` & `alert-0-132`)

Before running the system, I checked the setup with `python -m pytest -q` (**5 passed in 0.14s**). After starting all five services in deterministic mode and clicking **Fetch new cases from Kafka**, the dashboard loaded **121 cases**: **17 high-risk**, **17 pending human review**, and **0 Meta-AI escalations**.

![Morpheus Lite SOC Dashboard showing 121 cases](../misc/lab2a_dashboard.jpg)

To see how the system treats a serious alert compared to a routine one, I looked at one high-risk case (`alert-0-131`) and one medium-risk case (`alert-0-132`), pulling the exact raw numbers from `data/audit.jsonl`:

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
| **Max Deviation (Z-score)** | `297.0187` (`bytes_out`) | `155.4928` (`login_hour` only) |
| **Risk Score / Mode** | `100` / `deterministic` | `80` / `deterministic` |
| **RAI Output** | `recommend_isolation_with_human_approval` (`human_approval_required: true`, 6 signals) | `increase_monitoring` (`human_approval_required: false`, 1 signal) |
| **Meta-AI Output** | `approve`, `uncertainty: 0.0`, `issues: []` | `approve`, `uncertainty: 0.2`, `issues: []` |

---

## 3. Explanation & Solution (XAI + RAI + Human Decision)

![XAI Explanation and Evidence for alert-0-131](../misc/lab2a_xai.jpg)
![RAI Decision and Meta-AI Review for alert-0-131](../misc/lab2a_rai_meta.png)

### What XAI and RAI Showed
* **XAI (`alert-0-131`):** Listed the 6 warning signs (failed logins, large outbound data transfer, high process count, unusual country, Isolation Forest anomaly, and `z = 297.0187`) and suggested isolating the host. The problem is that the dashboard only showed short text labels without the actual numbers (like `23` failed logins or `40.95 MB` sent out) and didn't show whether any login actually succeeded.
* **RAI Policy Rules:** RAI acted differently depending on the risk score. On `alert-0-131` (risk `100`), it allowed recommending isolation (`allowed: true`) but stopped the system from doing it automatically by requiring human approval (`human_approval_required: true`). On `alert-0-132` (risk `80`), it only suggested `increase_monitoring` and did not require human approval (`human_approval_required: false`).

### My Decision & Saved Log Check
* **Decision for `alert-0-131` (`escalate`):** Even with a risk score of `100`, immediately disconnecting `vpn-gw` (a VPN gateway) could kick a lot of normal remote users offline. I chose **`escalate`** so someone can check the original logs (`185.220.101.5`, `CN`, `40.95 MB` outbound) and confirm whether a login succeeded before shutting `vpn-gw` down.
* **Saved Log Check (`data/audit.jsonl`, line 122):** After clicking **Record decision**, my decision and explanation were saved to `data/audit.jsonl`:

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

* **Comparison with `alert-0-132` (`request_more_evidence` / false positive):** In the dashboard, `alert-0-132` only showed `fingerprint_z = 155.4928` without saying *which* value was unusual, so asking for more evidence (`request_more_evidence`) makes sense first. Checking the raw log in `data/audit.jsonl` showed it was actually a normal internal login by `bob` from `192.168.1.8` (`IL`) where Isolation Forest marked it normal and only the `login_hour` differed from the saved baseline.

---

## 4. Meta-AI Evaluation & Suggested Improvements

### What Meta-AI Did Wrong
Across all **121 cases**, Meta-AI had **0 escalations** (`approved: true`, `disposition: "approve"`, `issues: []`, `questions_or_requests: []`). Instead of acting like a real second check, it approved everything automatically:

* On `alert-0-131` (risk `100`), it reported `uncertainty: 0.0` on an important gateway (`vpn-gw`) without warning about disconnecting normal users or noticing that the dashboard hid the raw numbers.
* On the 104 risk-80 cases (like `alert-0-132`), it approved every alert with zero questions even though they were normal events triggered only by the `login_hour` baseline.

### Solution / Ideas to Improve the System 
1. **Fix the dashboard & show raw numbers live:** Allow the dashboard to view incoming logs live while the generator is running (with a Pause/Resume button instead of freezing), display the actual raw log values (`src_ip`, `country`, `failed_logins`, `bytes_out`, `process_count`, and which value spiked) directly in the UI, and add simple summary charts.
2. **Improve the simulated data generator:** Upgrade `telemetry_generator.py` so normal and attack logs look more realistic, include normal edge cases (like scheduled backups or maintenance) to properly test false alarms, and add a fixed random seed so runs can be repeated.
3. **Add a guarded AI helper agent:** Instead of a Meta-AI that always approves with `0` uncertainty, add an on-demand LLM assistant with read-only tools that can check the raw logs, look up MITRE ATT&CK info, and check how important a server is (like `vpn-gw`)—with a safety filter blocking unsafe requests while keeping the RAI approval rules enforced in code.

