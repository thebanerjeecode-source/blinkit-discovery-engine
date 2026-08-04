# System Architecture Specification: Blinkit AI-Powered Discovery Engine (Part 1)

## 1. System Overview
The **Blinkit AI-Powered Discovery Engine** is an AI-native research system designed to ingest, clean, cluster, synthesize, and validate thousands of unstructured customer feedback items from public platforms (App Store, Play Store, Reddit, X/Twitter, community forums). 

Its sole objective is to serve as an intelligent qualitative research assistant for Growth Product Managers at Blinkit, surfacing evidence-backed behavioral themes and answers to why customers refrain from exploring new product categories.

---

## 2. High-Level System Architecture Diagram

```mermaid
flowchart TD
    subgraph Data Sources Layer
        DS1[Google Play Store API / Scraper]
        DS2[Apple App Store API / Scraper]
        DS3[Reddit API / PRAW Connector]
        DS4[X / Twitter API Connector]
        DS5[Community Forum & Review Scrapers]
    end

    subgraph Ingestion & Preprocessing Pipeline
        DS1 & DS2 & DS3 & DS4 & DS5 --> Ingest[Raw Data Ingestion Engine]
        Ingest --> Cleaner[Data Preprocessing & PII Scrubbing]
        Cleaner --> Chunking[Text Normalization & Semantic Chunking]
    end

    subgraph Storage & Indexing Layer
        Chunking --> Embed[Embedding Generator: text-embedding-3-small]
        Embed --> VDB[(Vector Database: ChromaDB / Qdrant)]
        Cleaner --> RDB[(Document & Metadata Store: SQLite / PostgreSQL)]
    end

    subgraph Core Intelligence Engine
        VDB & RDB --> Retrieval[Hybrid Dense Vector + Sparse BM25 Retriever]
        Retrieval --> Cluster[Hierarchical NLP Topic Clustering & Theme Extractor]
        Cluster --> Contradiction[Cross-Platform Contradiction Detection Engine]
        Contradiction --> Synthesizer[LLM Insight & Behavioral Synthesis Agent]
    end

    subgraph Evidence & Quality Audit Layer
        Synthesizer --> Verifier[Evidence Traceability & Hallucination Guard]
        Verifier --> Confidence[Confidence Scoring Engine: High / Med / Low]
    end

    subgraph PM Research Interface
        Confidence --> QueryAPI[Natural Language Research Query Handler]
        QueryAPI --> ReportGen[Structured Qualitative Intelligence Report Generator]
    end
```

---

## 3. Detailed Component Breakdown

### 3.1 Data Ingestion & Preprocessing Layer
* **Multi-Source Connectors**: Modular Python-based data collectors with rate-limiting, proxy rotation, and retry logic.
* **PII Scrubbing Module**: Regex + spaCy Named Entity Recognition (NER) pipeline to redact user emails, phone numbers, real names, and exact addresses prior to storage.
* **Text Normalizer**: Cleans emoji noise, HTML tags, duplicate posts, and non-English text, standardizing timestamp formats across channels.

### 3.2 Storage & Indexing Layer
* **Vector Store**: Stores semantic embeddings of customer reviews/posts paired with metadata (platform, category mentioned, rating, date, source URL/ID).
* **Metadata Relational Store**: Stores raw document records, ingestion logs, and run histories for complete auditability.

### 3.3 Core Intelligence & Synthesis Engine
* **Hybrid Retriever**: Combines semantic vector similarity search with keyword search (BM25) to pull relevant customer conversations for specific research queries (e.g., *"personal care barriers"*).
* **Topic Modeling & Theme Extractor**: Uses BERTopic / HDBSCAN combined with LLM refinement to group unstructured chunks into distinct, non-overlapping friction themes.
* **Contradiction Engine**: Compares sentiment and claims across platforms (e.g., Play Store vs. Reddit) to highlight conflicting user feedback.
* **Behavioral Synthesis Agent**: Context-prompted LLM (Claude 3.5 / GPT-4o) that transforms theme clusters into structured behavioral insights answering core research questions.

### 3.4 Evidence & Quality Audit Layer
* **Citation & Traceability Matrix**: Maps every synthesized insight back to exact raw customer quotes, review IDs, and source platforms.
* **Confidence Engine**: Dynamically calculates a confidence score (**High**, **Medium**, or **Low**) based on:
  $$\text{Confidence Score} = f(\text{Volume of Quotes}, \text{Cross-Platform Frequency}, \text{Semantic Consistency})$$
* **Hallucination Guard**: Verifies that every claim in the generated report has at least one verbatim quote in the retrieved candidate pool.

---

## 4. Data Schemas & Data Contracts

### 4.1 Raw Ingestion Schema (`RawFeedbackItem`)
```json
{
  "id": "string (UUID)",
  "source_platform": "play_store | app_store | reddit | twitter | forum",
  "external_id": "string",
  "raw_text": "string",
  "author_anonymized": "string",
  "rating": "integer (optional, 1-5)",
  "timestamp": "ISO8601 string",
  "category_tags": ["array of strings"],
  "source_url": "string"
}
```

### 4.2 Theme Taxonomy Schema (`BehavioralTheme`)
```json
{
  "theme_id": "string",
  "theme_name": "string",
  "description": "string",
  "friction_category": "price_perception | trust_deficit | assortment_blindness | ux_friction | habit_lock",
  "document_count": "integer",
  "supporting_quote_ids": ["array of string UUIDs"],
  "platform_distribution": {
    "play_store": "integer",
    "app_store": "integer",
    "reddit": "integer",
    "twitter": "integer"
  }
}
```

### 4.3 Synthesized Insight Schema (`InsightReport`)
```json
{
  "research_question": "string",
  "insight_summary": "string",
  "behavioral_root_cause": "string",
  "confidence_level": "HIGH | MEDIUM | LOW",
  "confidence_rationale": "string",
  "contradictions_found": ["array of strings"],
  "evidence_citations": [
    {
      "quote": "string",
      "source_platform": "string",
      "source_id": "string"
    }
  ]
}
```

---

## 5. Security, Privacy & Performance Constraints
* **PII Compliance**: Zero storage of Personally Identifiable Information (PII) in vector stores or LLM prompt histories.
* **Latency SLA**: Qualitative report generation for a PM research query completed within `< 15 seconds`.
* **Cost Governance**: Token-usage optimization through embedding cache layers and strict candidate retrieval limits ($k \le 50$).
