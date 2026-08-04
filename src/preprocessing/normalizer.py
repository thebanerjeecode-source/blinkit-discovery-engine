import re
import logging
from typing import List, Optional
from src.ingestion.base import RawFeedbackItem
from src.preprocessing.pii_scrubber import PIIScrubber

logger = logging.getLogger(__name__)

class ProcessedFeedbackItem:
    def __init__(
        self,
        raw_id: str,
        cleaned_text: str,
        source_platform: str,
        rating: Optional[int],
        timestamp: str,
        source_url: Optional[str]
    ):
        self.raw_id = raw_id
        self.cleaned_text = cleaned_text
        self.source_platform = source_platform
        self.rating = rating
        self.timestamp = timestamp
        self.source_url = source_url

class DataNormalizer:
    def __init__(self, min_length: int = 15):
        self.scrubber = PIIScrubber()
        self.min_length = min_length

    def clean_text(self, text: str) -> str:
        if not text:
            return ""
        # Scrub PII
        sanitized = self.scrubber.sanitize(text)
        # Normalize whitespace and excessive symbols
        cleaned = re.sub(r'\s+', ' ', sanitized).strip()
        return cleaned

    def process_items(self, items: List[RawFeedbackItem]) -> List[ProcessedFeedbackItem]:
        processed = []
        for item in items:
            cleaned = self.clean_text(item.raw_text)
            # Filter out single-word reviews or noise under min_length
            if len(cleaned) >= self.min_length:
                proc_item = ProcessedFeedbackItem(
                    raw_id=item.id,
                    cleaned_text=cleaned,
                    source_platform=item.source_platform,
                    rating=item.rating,
                    timestamp=item.timestamp.isoformat() if hasattr(item.timestamp, 'isoformat') else str(item.timestamp),
                    source_url=item.source_url
                )
                processed.append(proc_item)
        logger.info(f"Normalized {len(items)} raw items into {len(processed)} cleaned feedback items.")
        return processed
