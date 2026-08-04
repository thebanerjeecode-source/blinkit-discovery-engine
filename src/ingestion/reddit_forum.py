import logging
import requests
from typing import List
from datetime import datetime
from src.ingestion.base import BaseIngestor, RawFeedbackItem
from config import settings

logger = logging.getLogger(__name__)

class RedditForumIngestor(BaseIngestor):
    def __init__(self, query: str = "Blinkit"):
        super().__init__(name="Reddit & Public Forums")
        self.query = query

    def fetch_data(self, limit: int = settings.DEFAULT_REVIEWS_PER_SOURCE) -> List[RawFeedbackItem]:
        logger.info(f"Fetching up to {limit} public Reddit discussions via PullPush API for query: '{self.query}'")
        items: List[RawFeedbackItem] = []
        target_size = min(limit, 500)
        url = f"https://api.pullpush.io/reddit/search/submission/?q={self.query}&size={target_size}"
        headers = {"User-Agent": "BlinkitGrowthResearchBot/1.0"}
        
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            if resp.status_code == 200:
                data = resp.json().get("data", [])
                for pdata in data:
                    title = pdata.get("title", "")
                    selftext = pdata.get("selftext", "")
                    full_text = f"{title}\n{selftext}".strip()
                    if len(full_text) > 15:
                        created_utc = pdata.get("created_utc")
                        ts = datetime.fromtimestamp(created_utc) if created_utc else datetime.utcnow()
                        post_id = pdata.get("id", str(hash(full_text)))
                        permalink = pdata.get("permalink", "")
                        item = RawFeedbackItem(
                            source_platform="reddit",
                            external_id=post_id,
                            raw_text=full_text,
                            author_anonymized=f"reddit_user_{hash(pdata.get('author', '')) % 100000}",
                            rating=None,
                            timestamp=ts,
                            source_url=f"https://reddit.com{permalink}" if permalink else "https://reddit.com/r/quickcommerce"
                        )
                        items.append(item)
            logger.info(f"Successfully fetched {len(items)} posts from Reddit via PullPush API.")
        except Exception as e:
            logger.error(f"Error fetching Reddit discussions: {e}")
        return items
