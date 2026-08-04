# Phase Evaluation Protocol, Testing & Exit Criteria: Blinkit AI-Powered Discovery Engine (Part 1)

## Overview & Evaluation Strategy
This document establishes the official quality assurance protocol, testing suite, benchmark thresholds, and strict exit criteria for each phase of the **Blinkit AI-Powered Discovery Engine** implementation. 

No phase may be marked complete, nor may work advance to the subsequent phase, until all mandatory Exit Criteria within this evaluation protocol pass with 100% compliance.

---

## Phase 1 Evaluation: Multi-Source Data Ingestion Pipeline

### 1.1 Objectives & Verification Scope
Validate that all data connectors (App Store, Play Store, Reddit, X, Community Forums) reliably extract qualitative feedback without data loss, formatting corruption, or unhandled rate-limit failures.

### 1.2 Testing Methodology
* **Unit Tests**: Test scraper functions against mock HTML/JSON payloads.
* **Integration Tests**: Execute live test runs pulling 100 sample items per connector.
* **Resilience Testing**: Simulate network drops, rate-limiting (429 HTTP status), and schema variations.

### 1.3 Target Benchmarks & Metrics
| Metric | Benchmark Target | Minimum Acceptable Threshold |
| :--- | :--- | :--- |
| **Scraper Ingestion Success Rate** | $\ge 99.5\%$ | $98.0\%$ |
| **Connector Exception Recovery** | $100\%$ handled via retries/exponential backoff | $100\%$ |
| **Raw Volume Target** | $\ge 10,000$ posts across sources | $8,000$ posts |
| **Schema Completeness** | $100\%$ items have required fields (`id`, `raw_text`, `source`, `timestamp`) | $100\%$ |

### 1.4 Strict Phase 1 Exit Criteria (Pass/Fail Gate)
- [ ] `pytest tests/test_ingestion.py` passes with 0 failures.
- [ ] At least 4 distinct data sources (Play Store, App Store, Reddit, X/Forums) are successfully connected.
- [ ] Minimum 8,000 raw customer feedback items populated in `data/raw/` staging.
- [ ] Zero unhandled API crashes or unparsed raw responses recorded in execution logs.

---

## Phase 2 Evaluation: Preprocessing, PII Scrubbing & Vector Store

### 2.1 Objectives & Verification Scope
Ensure raw text is cleaned, 100% of PII (names, emails, phone numbers) is redacted, semantic chunking preserves context, and vector search returns high-precision candidates.

### 2.2 Testing Methodology
* **PII Redaction Audit**: Run synthetic benchmark test suite containing 500 PII-seeded text samples (emails, phone numbers, addresses, credit cards).
* **Vector Index Retrieval Test**: Run 20 golden queries (e.g., *"grocery repeat buying reasons"*) and compute Precision@k and MRR (Mean Reciprocal Rank).

### 2.3 Target Benchmarks & Metrics
| Metric | Benchmark Target | Minimum Acceptable Threshold |
| :--- | :--- | :--- |
| **PII Leakage Rate** | $0.0\%$ (Zero leaked PII) | $0.0\%$ |
| **Non-English / Noise Filter Rate** | $\ge 99.0\%$ noise removed | $95.0\%$ |
| **Retrieval Precision@10** | $\ge 0.85$ | $0.75$ |
| **Mean Reciprocal Rank (MRR)** | $\ge 0.80$ | $0.70$ |
| **Hybrid Search Latency (P95)** | $\le 250\text{ ms}$ | $\le 500\text{ ms}$ |

### 2.4 Strict Phase 2 Exit Criteria (Pass/Fail Gate)
- [ ] `pytest tests/test_preprocessing.py` and `tests/test_vector_db.py` pass cleanly.
- [ ] PII audit script confirms 0% PII leak across 500 test samples.
- [ ] ChromaDB / Qdrant vector index fully populated with metadata bindings.
- [ ] Hybrid search retrieval Precision@10 exceeds $0.75$ on benchmark golden dataset.

---

## Phase 3 Evaluation: Topic Clustering & Contradiction Engine

### 3.1 Objectives & Verification Scope
Validate that topic modeling produces distinct, non-overlapping friction clusters, and that cross-platform contradiction detection accurately flags conflicting feedback.

### 3.2 Testing Methodology
* **Topic Coherence Evaluation**: Calculate Silhouette Score and Normalized Mutual Information (NMI) on generated clusters.
* **Contradiction Detection Verification**: Run synthetic cross-channel test pairs (e.g., Reddit post stating *"prices are high"* vs Play Store review stating *"prices are cheap"*) to verify detection accuracy.

### 3.3 Target Benchmarks & Metrics
| Metric | Benchmark Target | Minimum Acceptable Threshold |
| :--- | :--- | :--- |
| **Cluster Silhouette Score** | $\ge 0.45$ | $0.35$ |
| **Theme Overlap Ratio** | $\le 10.0\%$ inter-cluster similarity | $\le 15.0\%$ |
| **Contradiction Precision** | $\ge 90.0\%$ true positive conflicts | $80.0\%$ |
| **Unclassified Noise Chunk Ratio** | $\le 15.0\%$ unassigned chunks | $\le 20.0\%$ |

### 3.4 Strict Phase 3 Exit Criteria (Pass/Fail Gate)
- [ ] `pytest tests/test_clustering.py` passes cleanly.
- [ ] Topic modeler successfully generates distinct behavioral friction themes (Price, Trust, Habit, UX).
- [ ] Inter-cluster overlap ratio is $\le 15.0\%$.
- [ ] Contradiction detection engine correctly flags synthetic conflicting reviews with $\ge 80\%$ precision.

---

## Phase 4 Evaluation: Insight Synthesis & PM Query Workspace

### 4.1 Objectives & Verification Scope
Verify that the synthesis agent answers the core research questions accurately, produces structured markdown reports, and serves PM queries within latency SLAs.

### 4.2 Testing Methodology
* **Research Question Benchmark Evaluation**: Execute standard PM queries addressing all 8 core assignment questions (e.g., *"Why do users repeatedly buy from the same categories?"*).
* **Qualitative Insight Assessment**: Evaluate generated reports using LLM-as-a-Judge and human PM evaluation rubrics for clarity, actionability, and completeness.

### 4.3 Target Benchmarks & Metrics
| Metric | Benchmark Target | Minimum Acceptable Threshold |
| :--- | :--- | :--- |
| **Research Question Coverage** | $100\%$ of core assignment questions answered | $100\%$ |
| **PM Query Response Latency (P95)** | $\le 12.0\text{ seconds}$ | $\le 15.0\text{ seconds}$ |
| **Report Formatting Compliance** | $100\%$ markdown structural compliance | $100\%$ |
| **Insight Actionability Score** | $\ge 4.5 / 5.0$ PM rating | $\ge 4.0 / 5.0$ |

### 4.4 Strict Phase 4 Exit Criteria (Pass/Fail Gate)
- [ ] `pytest tests/test_synthesis.py` passes.
- [ ] Natural Language Query API endpoint (`POST /api/v1/research/query`) returns valid reports within 15 seconds.
- [ ] Generated reports successfully answer all 8 core assignment research questions.
- [ ] Zero solution/feature proposals present in generated qualitative research reports.

---

## Phase 5 Evaluation: Evidence Quality Audit & Traceability Matrix

### 5.1 Objectives & Verification Scope
Guarantee 100% evidence traceability, zero AI hallucinations, and accurate confidence scoring (High/Medium/Low) for every generated insight.

### 5.2 Testing Methodology
* **Hallucination Audit**: Automated NLI (Natural Language Inference) check comparing generated claims against retrieved raw candidate quotes.
* **Citation Traceability Verification**: Script checks every quote ID cited in the report to ensure it exists in raw source databases and links to valid URLs.

### 5.3 Target Benchmarks & Metrics
| Metric | Benchmark Target | Minimum Acceptable Threshold |
| :--- | :--- | :--- |
| **Hallucination Rate** | $0.0\%$ (Zero ungrounded claims) | $0.0\%$ |
| **Citation Traceability Accuracy** | $100.0\%$ quotes trace to valid source IDs | $100.0\%$ |
| **Confidence Score Precision** | $\ge 90.0\%$ score agreement with ground truth | $85.0\%$ |
| **Audit Log Completeness** | $100.0\%$ reports generated have complete audit trails | $100.0\%$ |

### 5.4 Strict Phase 5 Exit Criteria (Pass/Fail Gate)
- [ ] `pytest tests/test_audit.py` passes cleanly.
- [ ] Hallucination audit confirms 0.0% ungrounded assertions across 50 test reports.
- [ ] 100% of cited quotes trace to valid raw customer posts with source metadata.
- [ ] Confidence scoring engine accurately tags high-volume vs. low-volume evidence themes.
- [ ] End-to-end evaluation suite (`python run_eval.py`) passes with 100% exit criteria compliance.
