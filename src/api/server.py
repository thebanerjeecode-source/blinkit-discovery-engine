import json
import logging
from typing import Optional, List, Any

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from pathlib import Path

from config import settings
from src.ingestion.runner import IngestionPipeline
from src.preprocessing.normalizer import DataNormalizer, ProcessedFeedbackItem
from src.ingestion.base import RawFeedbackItem
from src.storage.vector_store import SimpleVectorStore
from src.synthesis.agent import DiscoveryEngineSynthesisAgent
from src.clustering.topic_modeler import TopicModeler
from src.clustering.contradiction import ContradictionDetector
from src.clustering.competitor_benchmark import CompetitorBenchmarkEngine
from src.clustering.hypothesis_engine import GrowthHypothesisEngine
from src.audit.traceability import EvidenceTraceabilityMatrix
from src.audit.hallucination_guard import HallucinationDetectionGuard

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FastAPIServer")

app = FastAPI(
    title="Blinkit Growth Research Copilot API",
    description="AI Discovery Engine REST API for Blinkit Growth PMs",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

raw_items: List[Any] = []
cleaned_items: List[Any] = []
vector_store = SimpleVectorStore()
synthesis_agent = DiscoveryEngineSynthesisAgent()
topic_modeler = TopicModeler()
contradiction_engine = ContradictionDetector()
competitor_engine = CompetitorBenchmarkEngine()
hypothesis_engine = GrowthHypothesisEngine()
traceability_matrix = EvidenceTraceabilityMatrix()
hallucination_guard = HallucinationDetectionGuard()
_workspace_ready = False

frontend_path = settings.BASE_DIR / "frontend"
public_path = settings.BASE_DIR / "public"
ui_path = public_path if public_path.exists() else frontend_path


class ResearchQueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 15


def ensure_workspace_ready() -> None:
    """Lazy init — required for Vercel serverless (no reliable startup hook)."""
    global raw_items, cleaned_items, vector_store, synthesis_agent, _workspace_ready
    if _workspace_ready:
        return

    logger.info("Initializing Blinkit Growth Research Engine workspace...")
    raw_path = settings.RAW_DATA_DIR / "raw_feedback.json"
    cleaned_path = settings.PROCESSED_DATA_DIR / "cleaned_feedback.json"

    if raw_path.exists():
        with open(raw_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            raw_items = [RawFeedbackItem(**item) for item in raw_data]
    else:
        pipeline = IngestionPipeline()
        raw_items = pipeline.run(limit_per_source=min(500, settings.DEFAULT_REVIEWS_PER_SOURCE))

    cleaned_items = []
    if cleaned_path.exists():
        with open(cleaned_path, "r", encoding="utf-8") as f:
            cleaned_data = json.load(f)
            for item in cleaned_data:
                cleaned_items.append(
                    ProcessedFeedbackItem(
                        raw_id=item.get("raw_id", item.get("id", "")),
                        cleaned_text=item.get("cleaned_text", ""),
                        source_platform=item.get("source_platform", "unknown"),
                        rating=item.get("rating"),
                        timestamp=str(item.get("timestamp", "")),
                        source_url=item.get("source_url"),
                    )
                )
    else:
        normalizer = DataNormalizer()
        cleaned_items = normalizer.process_items(raw_items)

    vector_store = SimpleVectorStore()
    vector_store.build_index(cleaned_items)
    synthesis_agent = DiscoveryEngineSynthesisAgent()
    _workspace_ready = True
    logger.info("Loaded %s raw / %s cleaned items.", len(raw_items), len(cleaned_items))


@app.on_event("startup")
def startup_event():
    try:
        ensure_workspace_ready()
    except Exception as exc:
        logger.warning("Startup init deferred: %s", exc)


@app.get("/", response_class=HTMLResponse)
def read_root():
    index_file = ui_path / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return "<h1>Blinkit Growth Research Copilot API Live</h1>"


@app.get("/static/{asset_path:path}")
def read_static(asset_path: str):
    file_path = ui_path / "static" / asset_path
    if file_path.exists() and file_path.is_file():
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Static asset not found")


@app.get("/api/v1/metrics")
def get_metrics():
    ensure_workspace_ready()
    platform_counts = {}
    for item in raw_items:
        plat = getattr(item, "source_platform", "unknown")
        platform_counts[plat] = platform_counts.get(plat, 0) + 1

    return {
        "status": "online",
        "app_name": "Blinkit Growth Research Copilot",
        "total_raw_scraped": len(raw_items),
        "total_cleaned_chunks": len(cleaned_items),
        "platform_breakdown": platform_counts,
        "groq_api_active": bool(settings.GROQ_API_KEY),
        "groq_model": settings.GROQ_MODEL,
    }


@app.get("/api/v1/competitor-benchmark")
def get_competitor_benchmark():
    ensure_workspace_ready()
    return competitor_engine.analyze_benchmark(raw_items)


@app.get("/api/v1/hypotheses")
def get_growth_hypotheses():
    ensure_workspace_ready()
    return hypothesis_engine.generate_hypotheses(raw_items)


@app.post("/api/v1/query")
def execute_research_query(req: ResearchQueryRequest):
    ensure_workspace_ready()
    logger.info("Received qualitative research query: '%s'", req.query)

    search_results = vector_store.search(req.query, top_k=req.top_k or 15)
    retrieved_docs = [doc for doc, score in search_results]
    if not retrieved_docs:
        raise HTTPException(status_code=404, detail="No relevant evidence found for this query.")

    themes = topic_modeler.cluster_items(retrieved_docs)
    contradictions = contradiction_engine.detect_contradictions(retrieved_docs)
    report = synthesis_agent.synthesize_research_report(
        research_question=req.query,
        clusters=themes,
        contradictions=contradictions,
        evidence_items=retrieved_docs,
    )
    trace_audit = traceability_matrix.verify_citations(report)
    candidate_texts = [d.cleaned_text for d in retrieved_docs]
    hallucination_audit = hallucination_guard.audit_report(report, candidate_texts)
    benchmark_data = competitor_engine.analyze_benchmark(raw_items)
    hypotheses_data = hypothesis_engine.generate_hypotheses(raw_items)

    response_payload = report.copy()
    response_payload["identified_themes"] = [t.to_dict() for t in themes]
    response_payload["cross_platform_contradictions"] = [c.to_dict() for c in contradictions]
    response_payload["competitor_benchmark"] = benchmark_data
    response_payload["growth_hypotheses"] = hypotheses_data
    response_payload["audit"] = {
        "traceability": trace_audit,
        "hallucination_guard": hallucination_audit,
    }
    return response_payload


@app.get("/api/v1/evidence")
def get_evidence(platform: Optional[str] = Query(None)):
    ensure_workspace_ready()
    items = cleaned_items
    if platform and platform.lower() != "all":
        items = [
            i for i in cleaned_items if getattr(i, "source_platform", "").lower() == platform.lower()
        ]

    return {
        "total": len(items),
        "platform_filter": platform or "all",
        "items": [
            {
                "id": getattr(item, "raw_id", getattr(item, "id", "")),
                "source_platform": item.source_platform,
                "cleaned_text": item.cleaned_text,
                "author_anonymized": getattr(item, "author_anonymized", "anonymized_user"),
                "rating": item.rating,
                "timestamp": item.timestamp.isoformat()
                if hasattr(item.timestamp, "isoformat")
                else str(item.timestamp),
            }
            for item in items[:100]
        ],
    }
