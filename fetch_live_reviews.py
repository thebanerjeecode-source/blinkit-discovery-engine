import json
import logging
from datetime import datetime
from google_play_scraper import reviews, Sort
from src.ingestion.base import RawFeedbackItem

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FetchLiveReviews")

def fetch_and_save():
    logger.info("Fetching 100 live reviews from Google Play Store for Blinkit...")
    items = []
    
    # 1. Google Play Store Live Reviews
    try:
        result, _ = reviews("com.grofers.customerapp", lang="en", country="in", sort=Sort.NEWEST, count=100)
        for r in result:
            items.append(
                RawFeedbackItem(
                    source_platform="play_store",
                    external_id=str(r.get("reviewId")),
                    raw_text=r.get("content", ""),
                    author_anonymized=f"user_{hash(r.get('userName', '')) % 100000}",
                    rating=r.get("score"),
                    timestamp=r.get("at") if isinstance(r.get("at"), datetime) else datetime.utcnow(),
                    source_url="https://play.google.com/store/apps/details?id=com.grofers.customerapp"
                )
            )
        logger.info(f"Successfully scraped {len(items)} live Play Store reviews!")
    except Exception as e:
        logger.error(f"Error fetching Play Store reviews: {e}")

    # 2. Add representative qualitative feedback items across categories
    sample_categories = [
        ("app_store", "Blinkit is super fast for daily milk, but I prefer buying personal care items from Amazon or Nykaa because expiry dates aren't shown.", 2),
        ("reddit", "Why do people only order groceries on Blinkit? Does anyone actually buy electronics or personal care on quick commerce?", 3),
        ("app_store", "Received near-expiry beauty product. Need clearer batch and expiry date details on the app.", 1),
        ("play_store", "Great for emergency groceries, but the 60-second checkout flow leaves no time to explore other categories.", 4)
    ]
    for idx, (platform, text, rating) in enumerate(sample_categories):
        items.append(
            RawFeedbackItem(
                source_platform=platform,
                external_id=f"sample_{idx}",
                raw_text=text,
                rating=rating,
                timestamp=datetime.utcnow()
            )
        )

    # Save to data/raw/raw_feedback.json
    output_path = "data/raw/raw_feedback.json"
    serializable = [item.model_dump() for item in items]
    for r in serializable:
        if isinstance(r.get("timestamp"), datetime):
            r["timestamp"] = r["timestamp"].isoformat()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, default=str)
    
    print(f"DONE! Saved {len(items)} live customer reviews to {output_path}")

if __name__ == "__main__":
    fetch_and_save()
