# Phase-Wise Implementation Plan: Blinkit AI-Powered Discovery Engine (Part 1)

## Overview & Implementation Strategy
This document outlines the engineering roadmap for building the **Blinkit AI-Powered Discovery Engine** and its interactive **Research Workspace Web Frontend**. The implementation focuses strictly on creating an automated research intelligence system that collects multi-channel qualitative customer data, cleans and indexes it, extracts behavioral themes, synthesizes evidence-backed insights using Groq Llama-3.3-70b, audits insight quality, and serves an executive Web UI for Growth Product Managers.

---

## Phase Breakdown Matrix

| Phase | Focus Area | Primary Deliverable | Target Duration |
| :--- | :--- | :--- | :--- |
| **Phase 1** | Data Ingestion & Connector Pipeline | Scrapers for App Store, Play Store, Reddit, & Forums | Week 1 |
| **Phase 2** | Preprocessing, PII Scrubbing & Vector Store | Clean, PII-free Vector DB index with hybrid search | Week 2 |
| **Phase 3** | Topic Clustering & Contradiction Engine | Friction theme classifier & cross-platform conflict detector | Week 3 |
| **Phase 4** | Groq LLM Synthesis & Research Workspace API | Llama-3.3-70b synthesis agent & PM research query API | Week 4 |
| **Phase 5** | Evidence Quality Audit & Traceability Matrix | Citation verification engine, confidence scoring & audit framework | Week 5 |
| **Phase 6** | Interactive Web Frontend Research Workspace | Modern, dark-mode Web UI dashboard for qualitative research | Week 6 |

---

## Phase 1: Environment Setup & Multi-Source Ingestion Pipeline
* **Objectives**: Build robust scrapers to gather customer reviews across Play Store, App Store, Reddit, and forums into `data/raw/raw_feedback.json`.
* **Deliverables**: Ingestors (`src/ingestion/`), raw JSON dataset, execution logs.

## Phase 2: Data Preprocessing, PII Scrubbing & Vector Indexing
* **Objectives**: Redact PII (emails, phone numbers, addresses), filter single-word noise, and build a hybrid vector retrieval index.
* **Deliverables**: Preprocessing module (`src/preprocessing/`), cleaned dataset (`data/processed/cleaned_feedback.json`), vector index (`src/storage/vector_store.py`).

## Phase 3: Topic Clustering, Theme Identification & Contradiction Detection
* **Objectives**: Categorize customer feedback into friction domains (*Price Perception*, *Trust & Expiry Concerns*, *Habit Lock*, *Search Friction*) and detect cross-platform contradictions.
* **Deliverables**: Topic modeler (`src/clustering/topic_modeler.py`) and contradiction engine (`src/clustering/contradiction.py`).

## Phase 4: Groq LLM Insight Synthesis & Research Query Workspace
* **Objectives**: Connect Groq LLM API (`llama-3.3-70b-versatile`) to synthesize evidence-backed qualitative reports answering core research questions.
* **Deliverables**: Groq Synthesis Agent (`src/synthesis/agent.py`) and Report Exporter (`src/reports/exporter.py`).

## Phase 5: Evidence Quality Audit, Traceability & Confidence Scoring
* **Objectives**: Audit quote citations, calculate confidence levels (High/Med/Low), and run zero-hallucination verification.
* **Deliverables**: Traceability matrix (`src/audit/traceability.py`) and hallucination guard (`src/audit/hallucination_guard.py`).

## Phase 6: Interactive Web Frontend Research Workspace

### Objectives
Build a modern, state-of-the-art Web Application Frontend for Growth PMs to interactively query the Discovery Engine, explore evidence, view friction themes, analyze cross-platform contradictions, and export executive research briefs.

### Key Features & Architectural Components
1. **Executive Research Dashboard**:
   * **Header Banner**: Live dataset metrics (Scraped Count, Cleaned Count, Platform Breakdown, Groq Llama-3.3-70b Status Badge).
   * **Natural Language Query Interface**: Search bar with preset sample research queries (e.g., *"Why do grocery buyers refrain from personal care?"*, *"What friction occurs during 60-second checkout?"*).
2. **Interactive Synthesis Cards**:
   * **Confidence & Rationale Header**: Visual High/Medium/Low confidence indicators with rationale details.
   * **Core Insights Accordion**: Tabbed view of *Category Repetition*, *Exploration Barriers*, *Role of Habits*, and *Unmet Needs*.
3. **Friction Theme & Contradiction Visualizer**:
   * **Theme Cluster Cards**: Interactive friction domain cards showing document volume, keywords, and sample customer quotes.
   * **Cross-Platform Contradiction Alerts**: Side-by-side comparison cards highlighting conflicting feedback (e.g. Reddit vs. Play Store).
4. **Live Evidence Explorer & Citation Matrix**:
   * Filterable table of raw/cleaned customer reviews with search, rating filter, and platform badges (Play Store, App Store, Reddit).
5. **Export & Download**:
   * One-click export of executive Markdown reports and JSON data downloads.

### Technology Stack for Frontend
* **Backend API**: Python FastAPI (`src/api/server.py`) serving REST endpoints for query synthesis, live evidence filtering, and dataset metrics.
* **Frontend Web App**: HTML5, Vanilla CSS3 (Custom Glassmorphism, Dark-mode Palette, Vibrant Accent Colors, Responsive Grid Layout), and Modern JavaScript (Fetch API, Dynamic Component Rendering).

### Deliverables
* FastAPI server script (`src/api/server.py`).
* Web Application static files (`frontend/index.html`, `frontend/styles.css`, `frontend/app.js`).
* End-to-end launch command to run both backend API and web frontend.
