import os
import pytest
from datetime import datetime
from src.ingestion.base import RawFeedbackItem
from src.ingestion.play_store import PlayStoreIngestor
from src.ingestion.app_store import AppStoreIngestor
from src.ingestion.reddit_forum import RedditForumIngestor

def test_raw_feedback_item_creation():
    item = RawFeedbackItem(
        source_platform="play_store",
        raw_text="Great app for fast grocery delivery",
        rating=5
    )
    assert item.source_platform == "play_store"
    assert item.raw_text == "Great app for fast grocery delivery"
    assert item.rating == 5
    assert isinstance(item.timestamp, datetime)

def test_play_store_ingestor_mock(mocker):
    mock_reviews = [
        {
            "reviewId": "rev_1",
            "content": "Blinkit delivers fast, but personal care selection is limited.",
            "userName": "John",
            "score": 4,
            "at": datetime.utcnow()
        }
    ]
    mocker.patch("src.ingestion.play_store.reviews", return_value=(mock_reviews, None))
    ingestor = PlayStoreIngestor(app_id="com.grofers.customerapp")
    items = ingestor.fetch_data(limit=10)
    assert len(items) == 1
    assert items[0].source_platform == "play_store"
    assert "personal care selection is limited" in items[0].raw_text

def test_reddit_forum_ingestor_mock(mocker):
    mock_json = {
        "data": {
            "children": [
                {
                    "data": {
                        "id": "post_1",
                        "title": "Why do people only order veggies on Blinkit?",
                        "selftext": "I rarely see anyone buying electronics or beauty products.",
                        "author": "tester",
                        "created_utc": 1600000000,
                        "permalink": "/r/quickcommerce/comments/post_1"
                    }
                }
            ]
        }
    }
    mock_resp = mocker.MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = mock_json
    mocker.patch("requests.get", return_value=mock_resp)

    ingestor = RedditForumIngestor(query="Blinkit")
    items = ingestor.fetch_data(limit=10)
    assert len(items) == 1
    assert items[0].source_platform == "reddit"
    assert "veggies on Blinkit" in items[0].raw_text
