import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class EvidenceTraceabilityMatrix:
    def verify_citations(self, report: Dict[str, Any]) -> Dict[str, Any]:
        citations = report.get("evidence_citations", [])
        total = len(citations)
        valid = 0
        for cite in citations:
            if cite.get("quote") and cite.get("source_platform") and cite.get("source_id"):
                valid += 1
        
        traceability_score = (valid / total * 100.0) if total > 0 else 0.0
        logger.info(f"Verified citation traceability: {traceability_score:.1f}% ({valid}/{total} valid citations)")
        
        return {
            "total_citations": total,
            "valid_citations": valid,
            "traceability_score_pct": round(traceability_score, 2),
            "is_fully_traceable": (valid == total and total > 0)
        }
