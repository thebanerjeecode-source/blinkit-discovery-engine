# Blinkit AI-Powered Discovery Engine

AI research copilot for Blinkit Growth PMs. Ingests multi-channel customer feedback, clusters friction themes, audits evidence quality, and synthesizes insights with Groq Llama-3.3-70b.

## Submission Links

| Deliverable | URL |
|---|---|
| **Live demo** | https://blinkit-discovery-engine-mu.vercel.app |
| **Source code** | https://github.com/thebanerjeecode-source/blinkit-discovery-engine |
| **Research report** | [`reports/Blinkit_Cross_Category_Discovery_Report.md`](reports/Blinkit_Cross_Category_Discovery_Report.md) |

## Local Run

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # add GROQ_API_KEY
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000

Full offline pipeline:

```bash
python main.py
```

## Project Layout

```
app.py                 # FastAPI / Vercel entrypoint
public/                # Research Copilot web UI
src/
  ingestion/           # Play Store, App Store, Reddit, X, competitors
  preprocessing/       # PII scrub + normalization
  storage/             # Hybrid vector retrieval
  clustering/          # Themes, contradictions, hypotheses, benchmarks
  synthesis/           # Groq Llama-3.3-70b insight agent
  audit/               # Traceability + hallucination guard
  api/                 # REST API
data/                  # Raw + cleaned feedback datasets
reports/               # Qualitative intelligence report
docs/                  # Architecture, plan, evaluation criteria
tests/                 # Unit / integration tests
```

## Environment

```bash
GROQ_API_KEY=your_key_here
```
