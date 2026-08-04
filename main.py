import logging
from pathlib import Path
from src.ingestion.runner import IngestionPipeline
from src.preprocessing.normalizer import DataNormalizer
from src.storage.vector_store import SimpleVectorStore
from src.clustering.topic_modeler import TopicModeler
from src.clustering.contradiction import ContradictionDetector
from src.synthesis.agent import DiscoveryEngineSynthesisAgent
from src.audit.traceability import EvidenceTraceabilityMatrix
from src.audit.hallucination_guard import HallucinationDetectionGuard
from src.reports.exporter import QualitativeReportExporter
from config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("BlinkitDiscoveryEngineMain")

def run_discovery_engine(
    query: str = "Why do users repeatedly buy groceries but refrain from exploring personal care and new categories on Blinkit?",
    limit_per_source: int = 100
):
    logger.info("==========================================================")
    logger.info("  STARTING BLINKIT AI-POWERED DISCOVERY ENGINE PIPELINE  ")
    logger.info("==========================================================")
    
    # Step 1: Multi-Source Data Ingestion
    logger.info("[Step 1/7] Ingesting multi-channel qualitative customer feedback...")
    ingestion_pipeline = IngestionPipeline()
    raw_items = ingestion_pipeline.run(limit_per_source=limit_per_source)
    
    # Step 2: Data Normalization & PII Scrubbing
    logger.info("[Step 2/7] Cleaning, scrubbing PII, and normalizing feedback...")
    normalizer = DataNormalizer(min_length=15)
    cleaned_items = normalizer.process_items(raw_items)
    
    # Step 3: Vector Indexing & Hybrid Retrieval
    logger.info("[Step 3/7] Indexing vector embeddings and searching candidate evidence...")
    vector_store = SimpleVectorStore()
    vector_store.build_index(cleaned_items)
    retrieved_results = vector_store.search(query=query, top_k=20)
    candidate_items = [item for item, score in retrieved_results] or cleaned_items[:20]
    
    # Step 4: Topic Clustering & Friction Taxonomy Domain Classification
    logger.info("[Step 4/7] Performing topic modeling & friction taxonomy clustering...")
    topic_modeler = TopicModeler()
    clusters = topic_modeler.cluster_items(candidate_items)
    
    # Step 5: Cross-Platform Contradiction Detection
    logger.info("[Step 5/7] Analyzing cross-platform feedback contradictions...")
    contradiction_detector = ContradictionDetector()
    contradictions = contradiction_detector.detect_contradictions(candidate_items)
    
    # Step 6: LLM Behavioral Synthesis Agent
    logger.info("[Step 6/7] Synthesizing evidence-backed research report...")
    agent = DiscoveryEngineSynthesisAgent()
    report = agent.synthesize_research_report(
        research_question=query,
        clusters=clusters,
        contradictions=contradictions,
        evidence_items=candidate_items
    )
    
    # Step 7: Evidence Quality Audit & Markdown Export
    logger.info("[Step 7/7] Auditing citation traceability, hallucination guard, & exporting report...")
    traceability_matrix = EvidenceTraceabilityMatrix()
    trace_audit = traceability_matrix.verify_citations(report)
    
    hallucination_guard = HallucinationDetectionGuard()
    raw_texts = [item.cleaned_text for item in candidate_items]
    hallucination_audit = hallucination_guard.audit_report(report, raw_texts)
    
    logger.info(f"Audit Results -> Traceability: {trace_audit['traceability_score_pct']}%, Hallucination Rate: {hallucination_audit['hallucination_rate_pct']}%")
    
    output_path = settings.BASE_DIR / "reports" / "Blinkit_Cross_Category_Discovery_Report.md"
    exporter = QualitativeReportExporter()
    exporter.export_to_markdown(report, output_path)
    
    logger.info("==========================================================")
    logger.info(f"  DISCOVERY ENGINE PIPELINE COMPLETE! Report: {output_path}  ")
    logger.info("==========================================================")
    return report, output_path

if __name__ == "__main__":
    run_discovery_engine()
