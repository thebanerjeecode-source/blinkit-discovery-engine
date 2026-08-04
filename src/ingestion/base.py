from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
import uuid

class RawFeedbackItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_platform: str  # play_store, app_store, reddit, twitter, forum
    external_id: Optional[str] = None
    raw_text: str
    author_anonymized: Optional[str] = None
    rating: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    category_tags: List[str] = Field(default_factory=list)
    source_url: Optional[str] = None

class BaseIngestor(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def fetch_data(self, limit: int = 500) -> List[RawFeedbackItem]:
        """Fetch raw feedback items from the data source."""
        pass
