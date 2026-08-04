import json
import logging
from pathlib import Path
from typing import List
from datetime import datetime
from src.ingestion.base import BaseIngestor, RawFeedbackItem
from config import settings

logger = logging.getLogger(__name__)

class TranscriptIngestor(BaseIngestor):
    """Ingestor for loading qualitative user interview notes, transcripts, or customer support logs from files."""
    
    def __init__(self, directory: Path = settings.TRANSCRIPTS_DIR):
        super().__init__(name="User Interview Transcripts & Custom Logs")
        self.directory = directory

    def fetch_data(self, limit: int = 500) -> List[RawFeedbackItem]:
        logger.info(f"Checking for custom transcripts in: {self.directory}")
        items: List[RawFeedbackItem] = []
        if not self.directory.exists():
            return items

        # Read text & json files in data/transcripts/
        for filepath in self.directory.glob("*"):
            try:
                if filepath.suffix in [".txt", ".md"]:
                    with open(filepath, "r", encoding="utf-8") as f:
                        text = f.read().strip()
                        if text:
                            items.append(
                                RawFeedbackItem(
                                    source_platform="user_interview",
                                    external_id=filepath.name,
                                    raw_text=text,
                                    author_anonymized=f"interviewee_{filepath.stem}",
                                    timestamp=datetime.utcnow(),
                                    source_url=f"file://{filepath.resolve()}"
                                )
                            )
                elif filepath.suffix == ".json":
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        records = data if isinstance(data, list) else [data]
                        for idx, rec in enumerate(records):
                            txt = rec.get("text") or rec.get("raw_text") or rec.get("transcript", "")
                            if txt:
                                items.append(
                                    RawFeedbackItem(
                                        source_platform=rec.get("source_platform", "custom_log"),
                                        external_id=rec.get("id", f"{filepath.stem}_{idx}"),
                                        raw_text=txt,
                                        author_anonymized=rec.get("author", "anonymized_user"),
                                        rating=rec.get("rating"),
                                        timestamp=datetime.utcnow(),
                                        source_url=rec.get("source_url")
                                    )
                                )
            except Exception as e:
                logger.error(f"Error reading transcript file {filepath}: {e}")

        logger.info(f"Successfully loaded {len(items)} items from custom transcripts directory.")
        return items
