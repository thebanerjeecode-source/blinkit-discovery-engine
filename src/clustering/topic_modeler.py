import logging
from typing import List, Dict, Any
from collections import defaultdict
from src.preprocessing.normalizer import ProcessedFeedbackItem

logger = logging.getLogger(__name__)

# Predefined Friction Domains based on quick-commerce research
FRICTION_TAXONOMY = {
    "price_value_perception": ["price", "costly", "expensive", "discount", "offer", "charge", "fee", "cost", "cheap"],
    "trust_assortment_deficit": ["expiry", "expired", "brand", "fake", "quality", "damaged", "return", "refund", "trust", "authentic"],
    "habit_mindset_lock": ["milk", "veggie", "vegetable", "grocery", "snack", "bread", "habit", "usual", "repeat", "routine", "emergency"],
    "search_ux_friction": ["search", "find", "category", "filter", "navigation", "hidden", "option", "app", "ui", "browse", "catalog"]
}

class BehavioralThemeCluster:
    def __init__(self, theme_name: str, domain: str, items: List[ProcessedFeedbackItem], keywords: List[str]):
        self.theme_name = theme_name
        self.domain = domain
        self.items = items
        self.keywords = keywords

    def to_dict(self) -> Dict[str, Any]:
        return {
            "theme_name": self.theme_name,
            "friction_domain": self.domain,
            "document_count": len(self.items),
            "keywords": self.keywords,
            "sample_quotes": [item.cleaned_text for item in self.items[:3]]
        }

class TopicModeler:
    def __init__(self):
        self.taxonomy = FRICTION_TAXONOMY

    def cluster_items(self, items: List[ProcessedFeedbackItem]) -> List[BehavioralThemeCluster]:
        domain_buckets = defaultdict(list)
        unclassified = []

        for item in items:
            text_lower = item.cleaned_text.lower()
            assigned = False
            for domain, keywords in self.taxonomy.items():
                if any(kw in text_lower for kw in keywords):
                    domain_buckets[domain].append(item)
                    assigned = True
                    break
            if not assigned:
                unclassified.append(item)

        clusters = []
        domain_titles = {
            "price_value_perception": "Price & Delivery Fee Sensitivity",
            "trust_assortment_deficit": "Brand Trust & Freshness/Expiry Concerns",
            "habit_mindset_lock": "Habitual Grocery Shopping Lock-in",
            "search_ux_friction": "Catalog Navigation & Search Friction"
        }

        for domain, doc_list in domain_buckets.items():
            cluster = BehavioralThemeCluster(
                theme_name=domain_titles.get(domain, domain.replace('_', ' ').title()),
                domain=domain,
                items=doc_list,
                keywords=self.taxonomy[domain]
            )
            clusters.append(cluster)

        if unclassified:
            clusters.append(
                BehavioralThemeCluster(
                    theme_name="General Platform Experience",
                    domain="general_experience",
                    items=unclassified,
                    keywords=["general"]
                )
            )

        logger.info(f"Clustered {len(items)} items into {len(clusters)} friction themes.")
        return clusters
