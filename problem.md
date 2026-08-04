# Problem Statement: AI-Powered Discovery Engine for Blinkit Cross-Category Growth

## 1. Executive Summary & Context
As a Product Manager on the Growth Team at **Blinkit**, the core strategic objective is to **increase the percentage of Monthly Active Customers (MACs) who purchase products from at least one new category every month** (e.g., converting grocery or snack buyers into personal care, pet supplies, household essentials, or baby product buyers).

Currently, user shopping behavior on Blinkit becomes highly repetitive over time. Users develop habitual purchase patterns, buying the same set of routine products repeatedly while rarely exploring or discovering the broader range of categories available on the platform.

Before proposing or building any product features or solutions, a foundational **AI-Powered Discovery Engine** must be built to ingest and analyze customer feedback at scale across public platforms, app stores, and community channels.

---

## 2. Strategic Goal & Core Objective

### Primary Strategic Goal
Increase the percentage of Monthly Active Customers purchasing products from at least one new category every month.

### Objective of the AI-Powered Discovery Engine
Design and build an automated AI-powered discovery engine and intelligence workflow that collects, cleans, clusters, and analyzes thousands of customer conversations from disparate online channels to uncover the root behavioral, psychological, trust, and structural barriers behind low cross-category exploration.

---

## 3. Scope & Target Sources

### Data Ingestion Scope
The Discovery Engine must aggregate and process unstructured qualitative data from multiple external and public feedback channels:
* **App Store Reviews**: Apple App Store reviews & ratings
* **Play Store Reviews**: Google Play Store reviews & ratings
* **Social Media & Forums**: Reddit discussions (e.g., r/india, r/bangalore, quick-commerce threads), X (Twitter) posts & replies
* **Community & Review Platforms**: Product review sites, consumer forums, and online quick-commerce discussions

### Strict Scope Boundary (Part 1 Only)
* **IN SCOPE**: The AI-powered research pipeline, multi-source data ingestion, NLP clustering, theme identification, insight generation, and validation of insight quality.
* **OUT OF SCOPE (NO SOLUTIONS/FEATURES)**: This problem statement explicitly excludes any user-facing product solutions, UI features, recommendation algorithms, cart widgets, search modifications, or app UI redesigns. The focus is strictly on building the research & intelligence discovery engine.

---

## 4. Key Questions the Discovery Engine Must Answer

The AI-Powered Discovery Engine must analyze unstructured data at scale to synthesize evidence-backed answers to the following core questions:

1. **Category Repetition & Habitual Behavior**:
   * Why do users repeatedly buy from the same familiar categories (e.g., groceries, snacks)?
   * What role do habits, mental models, and quick-commerce time constraints play in user shopping behavior?
2. **Barriers to Exploration**:
   * What friction points, hesitations, or perceived risks prevent users from exploring new categories (e.g., personal care, pet supplies, baby products)?
   * What information, assurances, or cues do users require before attempting a purchase in an unfamiliar category?
3. **Current Discovery Mechanisms & Frustrations**:
   * How do users currently discover products on Blinkit, and where does discovery break down?
   * What recurring frustrations emerge across customer feedback regarding non-grocery categories?
4. **Segmentation & Unmet Needs**:
   * Which user segments or cohorts exhibit a higher propensity to experiment across categories?
   * What consistent, unmet customer needs emerge across discussions that represent high-potential growth opportunities?

---

## 5. Required Workflow Capabilities of the Discovery Engine

To fulfill its objective, the Discovery Engine must demonstrate four primary operational capabilities:

```mermaid
flowchart TD
    A[Multi-Source Data Gathering] --> B[Data Preprocessing & Normalization]
    B --> C[Theme Identification & Clustering]
    C --> D[Insight & Behavioral Synthesis]
    D --> E[Insight Quality & Evidence Validation]
```

### 1. Data Gathering & Aggregation Workflow
* Automated collection of raw qualitative feedback from Play Store, App Store, Reddit, X (Twitter), and community forums.
* Deduplication, noise filtering, and structured parsing into clean text fields (text content, platform, date, rating, user metadata).

### 2. Theme Identification & Clustering
* Natural Language Processing (NLP) and LLM-driven topic modeling to group thousands of qualitative posts into recurring behavioral themes.
* Identification of friction clusters (e.g., price perception, trust deficit, lack of category awareness, search friction).

### 3. Insight Generation & Behavioral Synthesis
* Transformation of raw themes into actionable behavioral insights regarding category adoption barriers.
* Mapping of insights directly to customer mental models, habits, and decision-making triggers.

### 4. Quality Validation & Evidence Auditing
* Rigorous verification of AI-generated insights against ground-truth evidence.
* Transparent confidence scoring (High / Medium / Low) based on evidence volume, source diversity, and cross-channel consistency.
* Traceability mechanism linking every insight back to exact raw customer quotes and source URLs/IDs.

---

## 6. Deliverables & Validation Criteria
The output of the Discovery Engine (Part 1) will produce a structured qualitative intelligence report detailing:
* **Gathering Pipeline Specification**: Demonstration of how data was gathered, scraped, and preprocessed.
* **Identified Theme Taxonomies**: Categorized map of recurring customer friction points and discovery habits.
* **Evidence-Backed Insights**: Deep-dive qualitative insights answering the core research questions.
* **Insight Quality Validation Matrix**: Audit trail proving the accuracy, frequency, and cross-channel validity of every generated insight.
