import json
import logging
from pathlib import Path
from src.ingestion.base import RawFeedbackItem
from src.preprocessing.normalizer import DataNormalizer
from src.storage.vector_store import SimpleVectorStore
from config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("Phase2Runner")

def run_phase_2():
    logger.info("==========================================================")
    logger.info("   PHASE 2: PREPROCESSING, PII SCRUBBING & VECTOR INDEX   ")
    logger.info("==========================================================")

    # 1. Load Raw Ingested Data
    raw_file = settings.RAW_DATA_DIR / "raw_feedback.json"
    if not raw_file.exists():
        logger.error("Raw feedback file not found! Please complete Phase 1 ingestion first.")
        return

    with open(raw_file, "r", encoding="utf-8") as f:
        raw_json_data = json.load(f)

    raw_items = [RawFeedbackItem(**item) for item in raw_json_data]
    logger.info(f"Loaded {len(raw_items)} raw feedback items from {raw_file}")

    # 2. Run PII Scrubbing & Normalization
    normalizer = DataNormalizer(min_length=15)
    processed_items = normalizer.process_items(raw_items)

    # Save cleaned data to data/processed/cleaned_feedback.json
    processed_file = settings.PROCESSED_DATA_DIR / "cleaned_feedback.json"
    serializable = [
        {
            "raw_id": item.raw_id,
            "cleaned_text": item.cleaned_text,
            "source_platform": item.source_platform,
            "rating": item.rating,
            "timestamp": item.timestamp,
            "source_url": item.source_url
        }
        for item in processed_items
    ]
    with open(processed_file, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2)

    logger.info(f"Saved {len(processed_items)} PII-scrubbed items to {processed_file}")

    # 3. Build Vector Store & Test Retrieval
    logger.info("Building Vector Store Index...")
    vector_store = SimpleVectorStore()
    vector_store.build_index(processed_items)

    sample_query = "personal care expiry date concerns"
    results = vector_store.search(sample_query, top_k=3)

    logger.info(f"\n--- Test Vector Search Query: '{sample_query}' ---")
    for doc, score in results:
        logger.info(f"Score [{score:.3f}] ({doc.source_platform.upper()}): {doc.cleaned_text}")

    logger.info("==========================================================")
    logger.info("               PHASE 2 COMPLETED SUCCESSFULLY             ")
    logger.info("==========================================================")

if __name__ == "__main__":
    run_phase_2()
