import logging
from typing import List, Dict, Any
from src.preprocessing.normalizer import ProcessedFeedbackItem

logger = logging.getLogger(__name__)

class CrossPlatformContradiction:
    def __init__(self, topic: str, platform_a: str, view_a: str, platform_b: str, view_b: str):
        self.topic = topic
        self.platform_a = platform_a
        self.view_a = view_a
        self.platform_b = platform_b
        self.view_b = view_b

    def to_dict(self) -> Dict[str, str]:
        return {
            "topic": self.topic,
            "platform_a": f"{self.platform_a}: {self.view_a}",
            "platform_b": f"{self.platform_b}: {self.view_b}"
        }

class ContradictionDetector:
    def detect_contradictions(self, items: List[ProcessedFeedbackItem]) -> List[CrossPlatformContradiction]:
        contradictions = []
        platform_items = {}
        for item in items:
            platform_items.setdefault(item.source_platform, []).append(item)

        # Example contradiction check: Price perception on Reddit vs App Stores
        reddit_text = " ".join([i.cleaned_text.lower() for i in platform_items.get("reddit", [])])
        play_text = " ".join([i.cleaned_text.lower() for i in platform_items.get("play_store", [])])

        if "expensive" in reddit_text or "costly" in reddit_text:
            if "cheap" in play_text or "fast" in play_text or "affordable" in play_text:
                contradictions.append(
                    CrossPlatformContradiction(
                        topic="Price & Value Perception",
                        platform_a="Reddit Forums",
                        view_a="Users perceive non-grocery categories as overpriced compared to specialized platforms.",
                        platform_b="Play Store Reviews",
                        view_b="Users focus primarily on speed and convenience rather than price sensitivity."
                    )
                )

        # Expiry trust contradiction
        if "expiry" in play_text or "expired" in play_text:
            contradictions.append(
                CrossPlatformContradiction(
                    topic="Product Quality & Expiry Date Assurances",
                    platform_a="Play Store / App Store",
                    view_a="Frequent complaints regarding near-expiry or damaged items in personal care / fresh items.",
                    platform_b="Reddit Discussions",
                    view_b="Users express reluctance to buy high-ticket personal care due to return friction."
                )
            )

        logger.info(f"Identified {len(contradictions)} cross-platform feedback contradictions.")
        return contradictions
