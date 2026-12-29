# Lab 5 | Accelerated AI for Security Monitoring

The purpose of this lab is to understand what causes delays in an AI-based security monitoring system and how to keep alerts timely when traffic increases.
In this lab, I tested how batching, the inference engine and the number of workers affected detection time. I also checked whether the queue could recover between two traffic surges.

With one worker, recall was 99.5% in both runs, yet 24,278 of 25,846 alerts arrived late. With four workers, all 31,091 alerts arrived within one second.

## 1. Environment and setup

I ran the lab on Windows 11 with an AMD Ryzen 5 7600 (6 cores, 12 logical processors) and 32 GB of RAM. I sent events to Redpanda using Locust 2.48.0, monitored the CPU workers in ClickStack and exported the [ten runs](exports/lab5_comparison.csv) from Streamlit.

The SLA limits were 1,000 ms for end-to-end p95 and 500 events for peak lag. I used the CSV for comparisons because ClickStack groups measurements differently. The CSV reports latency for scored events and the highest sum of four-second average lags across workers.

### Lab infrastructure

The lab simulates a security monitoring system that receives and analyzes events in real time.

- **Locust** generates normal and malicious activity and sends the events to Redpanda through HTTP requests.
- **Redpanda** acts as a message broker. It stores incoming events in topics until the workers process them.
- **AI workers** read events from Redpanda, extract their features and use the trained model to detect anomalies.
- **Inference server** is an optional component used in Stage 5. It combines requests from multiple workers into larger batches before running the model.
- **ClickStack** collects and displays metrics, logs and traces, allowing me to investigate delays and security alerts.
- **Streamlit** provides the offline benchmark, experiment comparisons and CSV exports.

I used Docker Compose to run the supporting infrastructure, while Locust and Streamlit ran locally.

Since receiving and processing events are separate operations, Redpanda can continue accepting events even when the workers cannot keep up. This explains how Locust can report successful requests while security alerts are significantly delayed.

### How I ran the lab

Following the [student guide](STUDENT_GUIDE.md) I opened two PowerShell terminals in `labs/lab5`. In the first one, I set up the environment and started Streamlit.

```powershell
uv sync
docker compose up -d
uv run lab5-train
uv run streamlit run app.py
```
I started Locust in the second terminal.
```powershell
uv run locust -f src/lab5/locustfile.py --web-host 127.0.0.1
```

I kept the course defaults of 5 requests/s per user, 30% compromised user weight, 10% trace sampling, one inference thread per worker and 15 seconds to clear the queue. Locust managed the workers and server. I waited for shutdown and used a new `run_id` each time.

## 2. Tools warm-up

**Offline benchmark.** For encoding and prediction alone, I measured 42.7 events per second (EPS) with `sklearn-single` and 31,454.3 EPS with single-thread Treelite at batch size 64.

**Load test.** I manually increased the load from 5 to 40 users with one Treelite worker, batch limit 64, one partition, one event per POST and no enrichment.

| Users | Requests per second | HTTP p95 in Locust |
|---:|---:|---:|
| 5 | 25 | 10 ms |
| 40 | 200 | 18 ms (cumulative) |

Locust measures the time until Redpanda responds. ClickStack includes queueing and scoring as well.

**Worker utilization.** I saw peaks of about 3% busy time and 6% CPU usage in ClickStack. The [warm-up export](report_assets/warmup.csv) recorded 3.7% maximum utilization.

**Alert investigation.** I traced a login by `user_028` on `win-07`, flagged as `T1110` Brute Force (Credential Access, score 0.03926). The event spent 10.22 of its 12.78 ms in the queue. The worker took 4.22 ms for the entire batch of 35 events, including 2.178 ms for inference. That’s why I didn’t add the full batch time to the login’s waiting time.

**Result.** The warm-up passed both SLA limits. The end-to-end p95 was 48.02 ms and the maximum lag was 30 events. All 20,470 events were scored.

![Offline CPU benchmark](report_assets/streamlit_summary.png)

![Warm-up trace](report_assets/warmtrace.png)

## 3. Reference experiments

| Run | Produced | Scored | Peak EPS | Peak lag | p95 ms | Peak busy % | Late / logged | SLA |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `exp0_baseline` | 3,790 | 2,182 | 43.7 | 2,396 | 40,108.48 | 99.1 | 561 / 681 | FAIL |
| `exp1_batch` | 3,792 | 3,795 | 204.1 | 20 | 49.28 | 11.3 | 0 / 1,208 | PASS |
| `exp2_treelite` | 3,795 | 3,795 | 203.2 | 35 | 48.63 | 2.5 | 0 / 1,206 | PASS |
| `exp3_one_worker` | 33,355 | 20,898 | 447.1 | 16,566 | 28,462.57 | 95.6 | 5,604 / 6,377 | FAIL |
| `exp4_scaled` | 33,350 | 33,370 | 1,010.3 | 132 | 164.09 | 55.7 | 0 / 10,268 | PASS |
| `exp5_dynbatch` | 33,435 | 33,525 | 1,021.7 | 188 | 277.90 | 77.8 | 0 / 10,317 | PASS |

For **Stages 0–2**, I used the `burst` profile with one worker on `secops.raw.1p`. Each POST contained one event, and enrichment was disabled.

0. **Baseline.** With `sklearn-single`, the worker processed one event at a time. It reached about 44 EPS while Locust was sending up to 200 EPS, so the queue kept growing during the burst.
1. **Batching.** I switched to `sklearn-batch` and set the batch limit to 64. Even though the actual average was only 9.39 events per batch, processing several events in one call was enough for the worker to keep up.
2. **Treelite.** I kept the same batch limit and changed the engine to Treelite. Both runs reached about 200 EPS, but peak worker utilization dropped from 11.3% to 2.5%.

![Stage 0 backlog and delay](report_assets/clickstack_dashboard.png)

For **Stages 3–5**, I used `attack_surge` on `secops.raw.4p`, set the batch limit to 16 and added a simulated 2 ms lookup for each event. Each POST now contained five events, so at 40 users the expected load was 40 × 5 × 5 = 1,000 EPS.

3. **One worker.** One Treelite worker handled all four partitions and reached about 447 EPS. By the end of the test, it had scored only 62.7% of the events sent.
4. **Four workers.** I increased the number of workers to four so they could perform lookups at the same time. Peak lag dropped from 16,566 events to 132, and the run passed both SLA limits.
5. **Remote scoring.** I switched the four workers to a shared Treelite server that could group up to 64 rows and wait up to 15 ms per batch. The run still passed, but the end-to-end p95 increased by 113.81 ms compared with Stage 4.

When I checked `/health` during the run, the server had processed 1,561 requests in 1,167 batches (19,177 rows, averaging 16.4 per batch). Fewer batches than requests confirmed that it combined requests. I couldn’t confirm whether this was at peak load. The 76 ms trace shows the producer, worker and inference server.

![Stage 5 distributed trace](report_assets/trace_waterfall.png)

The guide explains that final requests can reach Redpanda after Locust stops counting, which could explain the small excess of scored events in some runs. In Stages 0 and 3, thousands remained unscored. The [logged alerts](report_assets/reference_alerts.csv) matched the model counts in all six runs.

## 4. My experiment – Can the queue recover between two surges?

After seeing the queue grow in Stage 3, I wanted to know whether 20 seconds of normal traffic would give the workers enough time to catch up before another surge.

**My hypothesis** was that four workers would reduce peak lag by at least 90% and clear the first surge’s backlog before the second. I based my estimate for one worker on Stage 3’s 447 EPS.

- First surge — (1,000 − 447) × 20 = 11,060 events added to the queue.
- Recovery — (447 − 125) × 20 = 6,440 events cleared while new events kept arriving.

I expected about 4,620 events to remain, ignoring changes in processing speed and the time needed to add or remove users.

**Setup.** I added `two_waves` to `_SHAPE_SCHEDULES` in [locustfile.py](src/lab5/locustfile.py). I kept the other Stage 3 settings and alternated between one and four workers twice. I excluded `custom_w1_1` because I had used `secops.raw.1p` by mistake. I repeated it as `custom_w1_1_fixed` on `secops.raw.4p` to match the other runs.

| Seconds | Target users | Spawn rate per second | Target EPS |
|---|---:|---:|---:|
| 0–10 | 5 | 5 | 125 |
| 10–30 | 40 | 20 | 1,000 |
| 30–50 | 5 | 20 | 125 |
| 50–70 | 40 | 20 | 1,000 |
| 70–100 | 5 | 20 | 125 |

Run this from `labs/lab5` for four workers. Change `--workers 4` to `--workers 1` for one worker. The timestamp gives each run a new ID.

```powershell
uv run locust -f src/lab5/locustfile.py --headless --run-id "repeat_$(Get-Date -Format yyyyMMdd_HHmmss)" --shape two_waves --target-topic secops.raw.4p --produce-batch 5 --engine treelite --batch-size 16 --workers 4 --enrich-ms 2 --threads 1 --requests-per-user 5 --attack-percent 30 --trace-sample-rate 0.1 --drain-seconds 15
```

![Locust generated two peaks of 200 POSTs per second](report_assets/waves.png)

| Run | Workers | Produced | Scored | Peak EPS | Peak lag | p95 ms | Peak busy % | SLA |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `custom_w1_1_fixed` | 1 | 47,925 | 40,738 | 450.4 | 16,542 | 45,642.15 | 96.2 | FAIL |
| `custom_w1_2` | 1 | 47,950 | 40,562 | 449.8 | 16,270 | 41,706.86 | 96.2 | FAIL |
| `custom_w4_1` | 4 | 47,935 | 47,945 | 1,018.2 | 176 | 167.98 | 55.8 | PASS |
| `custom_w4_2` | 4 | 47,925 | 47,925 | 1,014.5 | 148 | 162.95 | 56.3 | PASS |

**With one worker**, thousands of events were still waiting when the second surge started. In the graph below, the queue gets smaller between the two peaks but never comes close to zero during that interval.

![One worker, first corrected run](report_assets/one_worker.png)

**With four workers**, the number of events scored stayed close to the number sent during both surges. Between the surges, the queue dropped to a few dozen events.

![Four workers, second run](report_assets/custom_experiment.png)

**Was my hypothesis correct?** The average peak lag dropped from 16,406 events to 162, a reduction of 99.01%. Both repetitions exceeded my 90% target. The graphs show that the queue almost cleared between surges, but I couldn’t tell from the time intervals in ClickStack whether every event from the first surge had been processed.

Four workers peaked at about 1,016 EPS on average, close to the 1,000 EPS I was sending. With peak utilization at 55.8–56.3%, I’d need a higher load to find their limit.

The average batch size dropped from 15.9 to 8.7 events. This could explain why inference rose from 0.08 to 0.16 ms per event. Each model call now spread its fixed overhead across fewer events.

![Streamlit comparison of all four two-wave runs](report_assets/comparison.png)

### Security impact

| Run | Attacks scored | Alerts | Missed among scored | Recall | Late alerts |
|---|---:|---:|---:|---:|---:|
| `custom_w1_1_fixed` | 13,018 | 12,950 | 68 | 99.5% | 12,172 |
| `custom_w1_2` | 12,959 | 12,896 | 63 | 99.5% | 12,106 |
| `custom_w4_1` | 15,645 | 15,562 | 83 | 99.5% | 0 |
| `custom_w4_2` | 15,635 | 15,529 | 106 | 99.3% | 0 |

All four runs had 100% precision and 99.3–99.5% recall. What these numbers leave out is that one worker scored only 81,300 of 95,875 events (84.8%). Any attacks among the unscored events were excluded from recall. Four workers scored practically all events.

I checked PowerShell, Brute Force and Exfiltration Over C2 in the [technique export](report_assets/custom_alerts.csv). Unique alerts matched the model counts, with no duplicate rows.

**Affected host.** In `custom_w1_2`, I opened a late `process_start` alert for `user_059` on `win-27`. The model correctly flagged PowerShell (`T1059.001`) under Execution (`TA0002`), with a score of 0.09332. Of the 47,582.27 ms total delay, 47,548.35 ms (99.93%) came from waiting in the queue.

![Delayed PowerShell alert](report_assets/late.png)

## 5. Analysis

### 1. Why did Locust show no failures?

In Stage 0, [Locust](report_assets/http.png) showed 0% failures and a 22 ms HTTP p95. Redpanda could still accept requests while the worker fell behind. If I had checked only Locust, I would have missed the queue of 2,396 events and the 40.11-second end-to-end p95.

### 2. Little’s Law

I chose a relatively stable part of the warm-up (19:59:20–19:59:30). I estimated about 5 events waiting and 200 scored per second, giving an average wait of 5 / 200 = 0.025 seconds (25 ms). The full-run average was 22.7 ms.

Peak lag and average throughput during a burst cover different intervals. Little’s Law estimates a steady-state average, so it can’t tell me the p95.

### 3. Batching or Treelite?

Batching saved more time per event (22.93 − 2.66 = 20.27 ms). Treelite saved another 2.48 ms, bringing inference down to 0.18 ms. In relative terms, Treelite gave the larger speedup (14.8× vs. 8.6×).

Offline, sklearn took 23.072 ms for one event. With full batches of 64, sklearn took 8.519 / 64 ≈ 0.133 ms per event and Treelite took 1.944 / 64 ≈ 0.030 ms. During streaming, both averaged only 9.39 events per batch.

### 4. Amdahl’s Law

In the training benchmark, `treelite (auto)` took 0.15 ms for preprocessing and 0.48 ms for inference at batch size 64. Preprocessing accounted for 0.15 / 0.63 ≈ 23.8%. Even with instant inference, the maximum speedup would be 0.63 / 0.15 = 4.2×.

In Stage 3, the lookup took 2.03 ms per event compared with 0.08 ms for inference. The lookup alone limits one worker to about 493 EPS, well below the 1,000 EPS target.

### 5. Was the shared server worth using?

I would keep this model local. With HTTP requests and the wait for a batch, mean inference time rose from 0.13 to 3.43 ms per event (26.4×). I’d consider a server for a model too large to load in each worker or when several clients share a GPU.

### 6. Partitions and threads

With four workers on `secops.raw.1p`, three would be idle because only one consumer in the group can read the partition at a time. I kept `--threads 1` to reduce competition for CPU cores while comparing worker counts.

### 7. What surprised me?

The PowerShell alert on `win-27` counted as a successful detection even though an analyst would have waited almost 48 seconds to see it. That’s why I’d check late alerts and scoring coverage alongside recall.

At ten times the load (10,000 EPS), a 2 ms lookup per event would require about 20 simultaneous lookups. I’d try parallel lookups or cache results where safe, then increase partitions and workers together while monitoring coverage, lag and late alerts.

## Files changed

I added the `two_waves` schedule to [src/lab5/locustfile.py](src/lab5/locustfile.py) and left the model and detection logic unchanged. I included the [comparison CSV](exports/lab5_comparison.csv) and saved the screenshots and supporting CSV files in `report_assets/`.
