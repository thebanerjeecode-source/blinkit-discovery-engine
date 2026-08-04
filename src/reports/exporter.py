import logging
from typing import Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class QualitativeReportExporter:
    """Exports structured qualitative intelligence reports into clean Markdown documents."""
    
    def export_to_markdown(self, report: Dict[str, Any], output_filepath: Path) -> str:
        output_filepath.parent.mkdir(parents=True, exist_ok=True)
        
        md_lines = []
        md_lines.append(f"# Qualitative Research Report: Blinkit Cross-Category Exploration")
        md_lines.append(f"**Research Question**: *\"{report.get('research_question', '')}\"*\n")
        md_lines.append(f"> **Confidence Level**: `{report.get('confidence_level', 'MEDIUM')}`")
        md_lines.append(f"> **Confidence Rationale**: {report.get('confidence_rationale', '')}\n")
        md_lines.append("---")
        md_lines.append("## Executive Summary")
        md_lines.append(report.get("executive_summary", ""))
        md_lines.append("\n---")
        
        md_lines.append("## Key Behavioral Insights")
        insights = report.get("synthesized_insights", {})
        md_lines.append(f"### 1. Category Repetition & Habitual Behavior\n{insights.get('why_repeat_purchases', '')}\n")
        md_lines.append(f"### 2. Barriers to Exploration\n{insights.get('barriers_to_exploration', '')}\n")
        md_lines.append(f"### 3. Role of Habits & Mental Models\n{insights.get('role_of_habits', '')}\n")
        md_lines.append(f"### 4. Unmet Customer Needs\n{insights.get('unmet_needs', '')}\n")
        
        md_lines.append("---")
        md_lines.append("## Identified Friction Themes")
        for theme in report.get("identified_themes", []):
            md_lines.append(f"### {theme.get('theme_name', 'Theme')}")
            md_lines.append(f"* **Friction Domain**: `{theme.get('friction_domain', '')}`")
            md_lines.append(f"* **Document Count**: {theme.get('document_count', 0)}")
            md_lines.append("* **Sample Customer Quotes**:")
            for quote in theme.get("sample_quotes", []):
                md_lines.append(f"  > \"{quote}\"")
            md_lines.append("")

        md_lines.append("---")
        md_lines.append("## Cross-Platform Contradictions")
        for contradiction in report.get("cross_platform_contradictions", []):
            md_lines.append(f"### Topic: {contradiction.get('topic', '')}")
            md_lines.append(f"* **Platform A**: {contradiction.get('platform_a', '')}")
            md_lines.append(f"* **Platform B**: {contradiction.get('platform_b', '')}\n")

        md_lines.append("---")
        md_lines.append("## Ground-Truth Evidence Citations")
        for cite in report.get("evidence_citations", []):
            md_lines.append(f"* **[{cite.get('source_platform', '').upper()}]** (Rating: {cite.get('rating', 'N/A')})")
            md_lines.append(f"  > \"{cite.get('quote', '')}\"\n")

        markdown_content = "\n".join(md_lines)
        with open(output_filepath, "w", encoding="utf-8") as f:
            f.write(markdown_content)
            
        logger.info(f"Report exported successfully to: {output_filepath}")
        return markdown_content
