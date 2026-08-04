import logging
from typing import List
from datetime import datetime
from google_play_scraper import reviews, Sort
from src.ingestion.base import BaseIngestor, RawFeedbackItem
from config import settings

logger = logging.getLogger(__name__)

class PlayStoreIngestor(BaseIngestor):
    def __init__(self, app_id: str = settings.GOOGLE_PLAY_APP_ID):
        super().__init__(name="Google Play Store")
        self.app_id = app_id

    def fetch_data(self, limit: int = settings.DEFAULT_REVIEWS_PER_SOURCE) -> List[RawFeedbackItem]:
        target_count = min(limit, 10000)
        logger.info(f"Fetching up to {target_count} reviews from Google Play Store for app_id: {self.app_id}")
        items: List[RawFeedbackItem] = []
        try:
            result, _ = reviews(
                self.app_id,
                lang='en',
                country='in',
                sort=Sort.NEWEST,
                count=target_count
            )
            for r in result:
                raw_item = RawFeedbackItem(
                    source_platform="play_store",
                    external_id=str(r.get("reviewId")),
                    raw_text=r.get("content", ""),
                    author_anonymized=f"user_{hash(r.get('userName', '')) % 100000}",
                    rating=r.get("score"),
                    timestamp=r.get("at") if isinstance(r.get("at"), datetime) else datetime.utcnow(),
                    source_url=f"https://play.google.com/store/apps/details?id={self.app_id}"
                )
                items.append(raw_item)
            logger.info(f"✔ Google Play Store Ingestion Complete: {len(items)} reviews fetched.")
        except Exception as e:
            logger.error(f"Error fetching Google Play Store reviews: {e}")
        return items
