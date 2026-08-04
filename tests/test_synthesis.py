import pytest
from src.synthesis.agent import DiscoveryEngineSynthesisAgent
from src.preprocessing.normalizer import ProcessedFeedbackItem

def test_synthesis_agent_report_generation():
    agent = DiscoveryEngineSynthesisAgent()
    evidence = [
        ProcessedFeedbackItem(
            raw_id="rev_1",
            cleaned_text="I buy groceries on Blinkit but never buy personal care because expiry dates are not shown.",
            source_platform="play_store",
            rating=2,
            timestamp="2026-07-25T12:00:00",
            source_url="https://play.google.com"
        )
    ]
    report = agent.synthesize_research_report(
        research_question="Why do users refrain from exploring personal care?",
        clusters=[],
        contradictions=[],
        evidence_items=evidence
    )
    assert report["research_question"] == "Why do users refrain from exploring personal care?"
    assert "why_repeat_purchases" in report["synthesized_insights"]
    assert len(report["evidence_citations"]) == 1
