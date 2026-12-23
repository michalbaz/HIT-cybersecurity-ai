# Lab 5 | Accelerated AI for Security Monitoring
Performance and latency experiments on a streaming AI security pipeline (Redpanda, Locust, Treelite, and ClickStack), including a custom [two-wave load profile](src/lab5/locustfile.py) in Locust.

**[Read the experiment report](REPORT.md)** · [Comparison CSV](exports/lab5_comparison.csv) · [Lab guide](STUDENT_GUIDE.md)

Based on the [course starter project](https://github.com/melofon/HIT-ai-cybersecurity-labs/tree/main/labs/lab5%20Accelerated%20AI).

## Run locally

With Docker Desktop running and uv installed, open PowerShell at the repository root.

```powershell
cd labs/lab5
uv sync
docker compose --profile debug up -d
uv run lab5-train
uv run streamlit run app.py
```

Open a second PowerShell terminal at the repository root.

```powershell
cd labs/lab5
uv run locust -f src/lab5/locustfile.py --web-host 127.0.0.1
```

Open [Locust](http://127.0.0.1:8089) to configure the load. Section 4 of the report includes a headless alternative.

When finished, press Ctrl+C in both terminals and run `docker compose --profile debug stop` from the lab directory.
