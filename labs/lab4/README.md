# Lab 4 · Pharmacy Info Assistant

Two-agent LLM workflow (**Defender** + **Pharmacy agent**) built with Python and Streamlit, based on the [Lab 4 · LLM Agent Workflow](https://github.com/melofon/HIT-ai-cybersecurity-labs/tree/main/labs/lab4%20LLM%20Agent%20Workflow) starter project.
See [AGENT.md](AGENT.md) for the full system design, shared `AGENT_SCOPE`, simulated tools, and sample interactions.

## Run locally

```powershell
cd labs/lab4
uv sync
uv run streamlit run app.py
```

Open <http://localhost:8501> to use the app:

- **Demo mode** (default) uses scripted replies with the real Python tools — no API keys required.
- **Groq mode** runs live models. Copy `.env` to `.env.local`, add your Groq Free Plan API key, and select **Groq** in the UI.
