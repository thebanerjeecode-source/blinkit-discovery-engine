# Blinkit AI-Powered Discovery Engine

Growth PM research copilot that ingests multi-channel customer feedback, clusters friction themes, and synthesizes evidence-backed insights with Groq Llama-3.3-70b.

## Links

- **GitHub:** https://github.com/thebanerjeecode-source/blinkit-discovery-engine
- **Streamlit deploy:** https://share.streamlit.io/deploy?repository=thebanerjeecode-source/blinkit-discovery-engine&branch=main&mainModule=streamlit_app.py
- **Live demo:** set after Streamlit Cloud deploy (`https://<app-name>.streamlit.app`)

## Local Run

```bash
python -m venv venv_win
venv_win\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # then add GROQ_API_KEY
streamlit run streamlit_app.py
```

App: http://127.0.0.1:8501

FastAPI (optional):

```bash
uvicorn src.api.server:app --host 127.0.0.1 --port 8000
```

## Streamlit Cloud Secrets

In the Streamlit Cloud app settings → Secrets, add:

```toml
GROQ_API_KEY = "your_key_here"
```

## Project Layout

- `streamlit_app.py` — Research Copilot UI
- `src/` — ingestion, preprocessing, clustering, synthesis, audit
- `frontend/` — FastAPI-served web UI
- `data/` — raw + cleaned feedback datasets
- `reports/` — generated qualitative intelligence report
- `docs/` — architecture, implementation plan, evaluation criteria
