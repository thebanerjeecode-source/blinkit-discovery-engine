import pytest
from src.ingestion.base import RawFeedbackItem
from src.preprocessing.pii_scrubber import PIIScrubber
from src.preprocessing.normalizer import DataNormalizer

def test_pii_scrubber():
    scrubber = PIIScrubber()
    sample_text = "Contact john.doe@gmail.com or call 9876543210 for issues with Blinkit order."
    sanitized = scrubber.sanitize(sample_text)
    assert "[REDACTED_EMAIL]" in sanitized
    assert "[REDACTED_PHONE]" in sanitized
    assert "john.doe@gmail.com" not in sanitized

def test_data_normalizer_filtering():
    normalizer = DataNormalizer(min_length=15)
    items = [
        RawFeedbackItem(source_platform="play_store", raw_text="Good"),
        RawFeedbackItem(source_platform="play_store", raw_text="I repeatedly order groceries but cannot find personal care products on Blinkit.")
    ]
    processed = normalizer.process_items(items)
    assert len(processed) == 1
    assert "personal care products" in processed[0].cleaned_text
