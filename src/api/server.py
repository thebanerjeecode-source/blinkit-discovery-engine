import logging
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from pathlib import Path

from config import settings
from src.ingestion.runner import IngestionPipeline
from src.preprocessing.pii_scrubber import PIIScrubber
from src.preprocessing.normalizer import DataNormalizer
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
    version="1.0.0"
)

# Global in-memory workspace instances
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

class ResearchQueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 15

@app.on_event("startup")
def startup_event():
    global raw_items, cleaned_items, vector_store
    logger.info("Initializing Blinkit Growth Research Engine workspace...")
    
    pipeline = IngestionPipeline()
    if not pipeline.output_path.exists():
        logger.info("Raw data not found. Triggering initial ingestion pipeline...")
        raw_items = pipeline.run(limit_per_source=settings.DEFAULT_REVIEWS_PER_SOURCE)
    else:
        import json
        from src.ingestion.base import RawFeedbackItem
        with open(pipeline.output_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            raw_items = [RawFeedbackItem(**item) for item in raw_data]

    # Run preprocessing and build vector index
    normalizer = DataNormalizer()
    cleaned_items = normalizer.process_items(raw_items)
    
    vector_store.build_index(cleaned_items)
    logger.info(f"Loaded {len(raw_items)} raw items and indexed {len(cleaned_items)} cleaned items.")

# Mount static frontend assets
frontend_path = settings.BASE_DIR / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

@app.get("/", response_class=HTMLResponse)
def read_root():
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return "<h1>Blinkit Growth Research Copilot API Live</h1>"

@app.get("/api/v1/metrics")
def get_metrics():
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
        "groq_model": settings.GROQ_MODEL
    }

@app.get("/api/v1/competitor-benchmark")
def get_competitor_benchmark():
    return competitor_engine.analyze_benchmark(raw_items)

@app.get("/api/v1/hypotheses")
def get_growth_hypotheses():
    return hypothesis_engine.generate_hypotheses(raw_items)

@app.post("/api/v1/query")
def execute_research_query(req: ResearchQueryRequest):
    logger.info(f"Received qualitative research query: '{req.query}'")
    
    # 1. Vector Search Retrieval
    search_results = vector_store.search(req.query, top_k=req.top_k or 15)
    retrieved_docs = [doc for doc, score in search_results]

    if not retrieved_docs:
        raise HTTPException(status_code=404, detail="No relevant evidence found for this query.")

    # 2. Topic Modeling & Contradiction Detection
    themes = topic_modeler.cluster_items(retrieved_docs)
    contradictions = contradiction_engine.detect_contradictions(retrieved_docs)

    # 3. Groq LLM Synthesis
    report = synthesis_agent.synthesize_research_report(
        research_question=req.query,
        clusters=themes,
        contradictions=contradictions,
        evidence_items=retrieved_docs
    )

    # 4. Audit & Traceability
    trace_audit = traceability_matrix.verify_citations(report)
    candidate_texts = [d.cleaned_text for d in retrieved_docs]
    hallucination_audit = hallucination_guard.audit_report(report, candidate_texts)

    # 5. Competitor Benchmarks & Hypotheses
    benchmark_data = competitor_engine.analyze_benchmark(raw_items)
    hypotheses_data = hypothesis_engine.generate_hypotheses(raw_items)

    response_payload = report.copy()
    response_payload["identified_themes"] = [t.to_dict() for t in themes]
    response_payload["cross_platform_contradictions"] = [c.to_dict() for c in contradictions]
    response_payload["competitor_benchmark"] = benchmark_data
    response_payload["growth_hypotheses"] = hypotheses_data
    response_payload["audit"] = {
        "traceability": trace_audit,
        "hallucination_guard": hallucination_audit
    }
    return response_payload

@app.get("/api/v1/evidence")
def get_evidence(platform: Optional[str] = Query(None)):
    items = cleaned_items
    if platform and platform.lower() != "all":
        items = [i for i in cleaned_items if getattr(i, "source_platform", "").lower() == platform.lower()]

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
                "timestamp": item.timestamp.isoformat() if hasattr(item.timestamp, "isoformat") else str(item.timestamp)
            }
            for item in items[:100]
        ]
    }
