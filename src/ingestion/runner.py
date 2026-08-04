import json
import logging
from typing import List
from pathlib import Path
from datetime import datetime
# Lazy-load heavy scraper deps so Streamlit Cloud can boot from cached data
# even if optional scrapers fail to import in constrained environments.
from src.ingestion.base import BaseIngestor, RawFeedbackItem
from config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("IngestionRunner")

def _build_ingestors() -> List[BaseIngestor]:
    ingestors: List[BaseIngestor] = []
    try:
        from src.ingestion.play_store import PlayStoreIngestor
        ingestors.append(PlayStoreIngestor())
    except Exception as exc:
        logger.warning("Play Store ingestor unavailable: %s", exc)
    try:
        from src.ingestion.app_store import AppStoreIngestor
        ingestors.append(AppStoreIngestor())
    except Exception as exc:
        logger.warning("App Store ingestor unavailable: %s", exc)
    try:
        from src.ingestion.reddit_forum import RedditForumIngestor
        ingestors.append(RedditForumIngestor())
    except Exception as exc:
        logger.warning("Reddit ingestor unavailable: %s", exc)
    try:
        from src.ingestion.twitter_x import TwitterXIngestor
        ingestors.append(TwitterXIngestor())
    except Exception as exc:
        logger.warning("Twitter/X ingestor unavailable: %s", exc)
    try:
        from src.ingestion.competitors import CompetitorIngestor
        ingestors.append(CompetitorIngestor())
    except Exception as exc:
        logger.warning("Competitor ingestor unavailable: %s", exc)
    return ingestors

class IngestionPipeline:
    def __init__(self, output_path: Path = settings.RAW_DATA_DIR / "raw_feedback.json"):
        self.output_path = output_path
        self.ingestors: List[BaseIngestor] = _build_ingestors()

    def run(self, limit_per_source: int = settings.DEFAULT_REVIEWS_PER_SOURCE) -> List[RawFeedbackItem]:
        all_items: List[RawFeedbackItem] = []
        seen_texts = set()

        # Load existing seed items if present
        if self.output_path.exists():
            try:
                with open(self.output_path, "r", encoding="utf-8") as f:
                    existing = json.load(f)
                    for item in existing:
                        text_hash = hash(item.get("raw_text", "").strip().lower())
                        if text_hash not in seen_texts:
                            seen_texts.add(text_hash)
                            all_items.append(RawFeedbackItem(**item))
            except Exception as e:
                logger.warning(f"Could not load existing data: {e}")

        for ingestor in self.ingestors:
            logger.info(f"--- Launching Ingestor: {ingestor.name} ---")
            items = ingestor.fetch_data(limit=limit_per_source)
            new_count = 0
            for item in items:
                text_hash = hash(item.raw_text.strip().lower())
                if text_hash not in seen_texts:
                    seen_texts.add(text_hash)
                    all_items.append(item)
                    new_count += 1

            # Save immediately after each source completes!
            self.save_to_json(all_items)
            logger.info(f"Saved {new_count} new items from {ingestor.name} (Total: {len(all_items)})")

        print("\n===========================================================")
        print(f"  INGESTION RUN COMPLETE!")
        print(f"  Total Unique Feedback Items in Database: {len(all_items)}")
        print(f"  Saved File: {self.output_path}")
        print("===========================================================\n")
        return all_items

    def save_to_json(self, items: List[RawFeedbackItem]):
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        serializable_data = [item.model_dump() for item in items]
        
        for record in serializable_data:
            if isinstance(record.get("timestamp"), datetime):
                record["timestamp"] = record["timestamp"].isoformat()

        with open(self.output_path, "w", encoding="utf-8") as f:
            json.dump(serializable_data, f, indent=2, default=str)

if __name__ == "__main__":
    pipeline = IngestionPipeline()
    pipeline.run(limit_per_source=settings.DEFAULT_REVIEWS_PER_SOURCE)
