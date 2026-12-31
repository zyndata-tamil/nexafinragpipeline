# Nexafin AI Assistant — Production-Grade Fintech RAG Architecture

> **Build a real-world, enterprise-ready RAG system from scratch — no toy tutorials.**  
> Designed to handle multi-format fintech documents, enforce strict Role-Based Access Control (RBAC) to prevent HR/confidential data leaks, and cut embedding costs by up to 90% using SHA-256 delta indexing.

⭐ **Star this repository** to follow along as each stage of the 13-stage architecture is released!

---

## 🏗️ 13-Stage Production Architecture

This repository builds the **Nexafin AI Assistant** incrementally across 13 production stages:

| Stage | Module | Component | Status |
| :--- | :--- | :--- | :---: |
| **Stage 1** | `src/ingest.py` | **Multi-Document Ingestion** — Parse `.md`, `.txt`, `.html` + structure-aware section chunking | ✅ Live |
| **Stage 12** | `src/ingest.py` | **Optimizing Cost** — Deterministic IDs & SHA-256 content hashing (skip unchanged docs) | ✅ Live |
| **Stage 5** | `src/vector_store.py` | **Metadata Filtering (RBAC)** — Strict role & department isolation (HR vs. Customer) | 🔜 Next |
| **Stage 2** | `src/retrievers.py` | **Dense & Sparse Retrieval** — Semantic vector embeddings + BM25 keyword search | ⏳ Upcoming |
| **Stage 3** | `src/hybrid.py` | **Hybrid Search** — Reciprocal Rank Fusion (`RRF k=60`) merging dense & sparse hits | ⏳ Upcoming |
| **Stage 4** | `src/reranker.py` | **Re-Ranking** — Cross-encoder scoring to surface top-K relevant policy chunks | ⏳ Upcoming |
| **Stage 6** | `src/agent_workflow.py` | **Query Transformation** — Multi-query expansion (`expand_queries`) & best-score selection | ⏳ Upcoming |
| **Stage 7** | `src/agent_workflow.py` | **Agentic Workflows** — Intent routing & Human-in-the-Loop (HITL) manager approval gates | ⏳ Upcoming |
| **Stage 8** | `src/chatbot.py` | **Orchestrating with LangGraph** — Stateful thread orchestration connecting guardrails & HITL | ⏳ Upcoming |
| **Stage 9** | `tests/eval_gate.py` | **Evaluating with RAGAS** — Automated evaluation gate verifying accuracy & safety | ⏳ Upcoming |
| **Stage 10** | `src/agent_workflow.py` | **Adding Guardrails** — Prompt-injection detection (`is_prompt_injection`) & safe refusal | ⏳ Upcoming |
| **Stage 11** | `src/api.py` | **Monitoring the System** — Structured route statuses, thread tracking & audit logs | ⏳ Upcoming |
| **Stage 13** | `src/api.py` + `frontend` | **Deploying to Production** — Full-stack FastAPI backend, web UI & `pytest` gates | ⏳ Upcoming |

---

## 🔍 What's Live Right Now (Episode 1: Ingestion Layer)

The **5-Layer Ingestion Pipeline** (`src/ingest.py`) is live and tested:

1. **Governance (`Doc Registry`):** Validates files against an allow-list before parsing; raises a `KeyError` on unverified files to block unauthorized data from entering the knowledge base.
2. **Extraction:** Cleans noise from Markdown, TXT, and HTML (`BeautifulSoup`) files so raw tags and headers/footers don't pollute embeddings.
3. **Structure-Aware Splitting:** Splits documents cleanly along `H2` (`##`) headings instead of blind character cuts so business rules never break mid-sentence.
4. **Sliding-Window Chunking:** Uses a `150-word` chunk size with a `25-word` overlap to preserve boundary context without bloating the vector store.
5. **Enrichment & Deduplication:** Prepends `[Document Title > Section Heading]` to every chunk, attaches RBAC (`role` & `department`) metadata, and generates a `SHA-256` hash to avoid re-embedding unchanged files.

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/zyndata-tamil/nexafinragpipeline.git
cd nexafinragpipeline

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the ingestion pipeline and tests
python src/ingest.py
pytest tests/

```
##  13-Stage Production Architecture

### How to Follow the Architecture
* **Start with Episode 1 (Ingestion Layer):** Open `src/ingest.py` to see how Stage 1 (Multi-Document Ingestion) and Stage 12 (SHA-256 Delta Hashing) work together before any embeddings are generated.
* **Follow the sequential build:** Each episode unlocks the next stage in the table below—moving from Ingestion (`src/ingest.py`) -> RBAC Vector Store (`src/vector_store.py`) -> Hybrid Retrieval & Reranking -> LangGraph Orchestration & Guardrails -> RAGAS Evaluation & FastAPI Deployment.
* **Break & test edge cases:** Check `tests/` to see how unverified files, chunk overlap crashes, and RBAC metadata filters are verified automatically.

## 📺 Watch the Step-by-Step Walkthrough

* **Tamil Series:** Follow the full Tamil engineering breakdown, architecture deep-dives, and production failure demos on YouTube: **[ZynData Tamil](https://youtu.be/nLwhPcSpVNo)**
* **English Series:** Follow the full English engineering breakdown, architecture deep-dives, and production failure demos on YouTube: **[Mintprep](https://youtu.be/BmmT8skn8Hs)**
