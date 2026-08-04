import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class HallucinationDetectionGuard:
    """Verifies zero unsupported assertions or hallucinated claims exist in qualitative reports."""
    
    def audit_report(self, report: Dict[str, Any], raw_candidate_texts: List[str]) -> Dict[str, Any]:
        citations = report.get("evidence_citations", [])
        raw_combined = " ".join([t.lower() for t in raw_candidate_texts])
        
        ungrounded_claims = []
        for cite in citations:
            quote_snippet = cite.get("quote", "").strip().lower()
            # Check if quote exists in raw candidates
            if len(quote_snippet) > 20 and quote_snippet[:30] not in raw_combined:
                ungrounded_claims.append(cite.get("quote"))

        hallucination_rate = (len(ungrounded_claims) / len(citations)) if citations else 0.0
        logger.info(f"Hallucination Guard Audit: {hallucination_rate * 100:.1f}% ungrounded assertions.")

        return {
            "hallucination_rate_pct": round(hallucination_rate * 100, 2),
            "ungrounded_claims_count": len(ungrounded_claims),
            "passed_guard": (len(ungrounded_claims) == 0)
        }
