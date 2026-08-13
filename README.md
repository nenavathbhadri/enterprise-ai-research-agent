# Enterprise AI Research Agent

Enterprise AI Research Agent is a fully automated, evidence-grounded research platform that conducts web searches, crawls and extracts article contents, extracts structured facts using Gemini, runs cross-source comparisons, and generates a structured research report with MySQL persistence.

---

## Project Overview

Modern enterprise analysts spend hours compiling research, verifying claims, identifying contradictions, and summarizing findings. This application automates the research lifecycle by:
1. Searching the web for a given research question.
2. Collecting and extracting clean readable content from target web pages.
3. Using Gemini to extract specific claims, corresponding text evidence, and confidence scores.
4. Performing a cross-source comparison to link consistent claims (agreements), supporting data (supports), and incompatible statements (contradictions).
5. Synthesizing an executive summary and final conclusions.
6. Persisting all research runs, sources, findings, comparisons, and reports into a MySQL database.
7. Exposing research data via a FastAPI web API and an interactive Streamlit dashboard.

---

## Problem Statement

Large Language Models (LLMs) are prone to hallucinations when generating information from general knowledge. When analyzing complex business scenarios or emerging technologies, companies require research that is explicitly grounded in verifiable sources. 
This agent addresses these challenges by:
- Enforcing **grounding**: Findings must contain exact verbatim or contextual evidence from the crawled source.
- Enabling **provenance**: Every claim is mapped directly back to its source URL.
- Highlighting **conflicts**: Contradictory statements between different websites are isolated and presented explicitly, rather than averaged out or ignored.

---

## Key Features

- **Automated Web Searching:** Interface-driven search abstractions utilizing DuckDuckGo.
- **Robust Web Collection:** Crawls pages, bypasses boilerplate, and extracts semantic content.
- **Failed-Source Resilience:** Gracefully logs and stores crawler failures (404s, timeouts, blockers) in the database without halting the pipeline.
- **Evidence-Grounded Findings:** Extracts structured tuples of `(claim, evidence, confidence)` with strict instructions prohibiting outside facts.
- **Cross-Source Comparison:** Automatically identifies `agreement`, `support`, and `contradiction` relationships between findings from different URLs.
- **Relational Persistence:** Completely saves all data (projects, sources, findings, comparisons, reports) to MySQL.
- **Streamlit Interface:** Allows users to run new queries, view historic reports, compare source data, inspect individual claims, and download compiled reports.
- **RESTful API:** Exposes endpoints for integration with other enterprise tools.

---

## Architecture & Workflow

The research agent operates in a linear workflow, executing steps sequentially and writing state data to the relational database:

```
Research Question
        ↓
+-----------------------------+
|    SearchProvider (DDGS)    |
+-----------------------------+
        ↓
   Web Search (URLs)
        ↓
+-----------------------------+
|    Web Content Collector    |
+-----------------------------+
        ↓
  HTML Content Extraction (Trafilatura)
        ↓
+-----------------------------+
|     Gemini API Analyzer     |
+-----------------------------+
        ↓
Evidence-Grounded Findings (Claim, Evidence, Confidence)
        ↓
+-----------------------------+
|   Cross-Source Comparator   |
+-----------------------------+
        ↓
Finding Relationships (Agreement, Support, Contradiction)
        ↓
+-----------------------------+
|    Conclusion Generator     |
+-----------------------------+
        ↓
Final Report (Summary, Implications, Conclusions)
        ↓
+-----------------------------+
|         MySQL DB            | <-- (SQLAlchemy ORM)
+-----------------------------+
        ↓
+-----------------------------+
|       FastAPI Service       |
+-----------------------------+
        ↓
+-----------------------------+
|      Streamlit Frontend     |
+-----------------------------+
```

---

## Technology Stack

- **Core Language:** Python 3.10+
- **API Framework:** FastAPI (v0.141.1)
- **Frontend Dashboard:** Streamlit (v1.61.1)
- **LLM SDK:** Google GenAI SDK (v2.17.0) utilizing `gemini-3.6-flash`
- **Database ORM:** SQLAlchemy (v2.0.52) with PyMySQL (v1.2.0) driver
- **Search Provider:** `ddgs` (v9.14.4)
- **Web Crawler & Extraction:** `httpx` (v0.28.1) & `trafilatura` (v2.2.0)
- **Configuration & Validation:** `pydantic` (v2.13.4) & `pydantic-settings` (v2.15.0)

---

## Project Structure

```
├── ai_engine/               # Core AI analysis engine
│   ├── __init__.py
│   ├── llm.py               # GeminiProvider wrapper
│   ├── analyzer.py          # Evidence-based findings extractor
│   ├── comparator.py        # Cross-source relation mapper
│   └── conclusion.py        # Summary and implication generator
│
├── backend/                 # API service
│   ├── __init__.py
│   └── main.py              # FastAPI endpoints and service orchestrator
│
├── frontend/                # Streamlit UI
│   └── app.py               # Streamlit dashboard implementation
│
├── models/                  # Database models and data layer
│   ├── __init__.py
│   ├── database.py          # SQLAlchemy models and connection setup
│   ├── source_repository.py
│   ├── finding_repository.py
│   ├── comparison_repository.py
│   └── report_repository.py
│
├── research/                # Web search and crawl service
│   ├── __init__.py
│   ├── search.py            # SearchProvider & DuckDuckGo provider
│   ├── collector.py         # HTTPX & Trafilatura crawler
│   └── service.py           # ResearchService execution logic
│
├── utils/                   # Shared utilities
│   ├── __init__.py
│   └── config.py            # Pydantic-settings config environment loader
│
├── .env.example             # Template for configuration settings
├── .gitignore               # Ignored files configuration
└── requirements.txt         # Package dependencies
```

---

## Prerequisites

- **Python:** Version 3.10 or higher.
- **Database:** MySQL Server (v8.0+) running and accessible.
- **Gemini API Key:** A valid API Key from Google AI Studio.

---

## Environment Configuration

Create a file named `.env` in the root of the project directory. Use the template below and update the settings with your database and API credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_root_password
DB_NAME=enterprise_research

GEMINI_API_KEY=your_google_studio_gemini_api_key
GEMINI_MODEL=gemini-3.6-flash
```

---

## Database Setup

1. Log into your MySQL server and create the database specified in your `.env` file:
   ```sql
   CREATE DATABASE enterprise_research;
   ```

2. Initialize the tables. The database models are defined in SQLAlchemy. Run this one-liner script from the project root to automatically generate all tables (`research_projects`, `sources`, `findings`, `comparisons`, `research_reports`):
   ```bash
   python -c "from models.database import init_db; init_db()"
   ```

---

## Installation

1. Clone the repository and navigate into the folder:
   ```bash
   cd enterprise-ai-research-agent
   ```

2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. Install the required python packages:
   ```bash
   pip install -r requirements.txt
   ```

---

## Running the Applications

The project split into a FastAPI backend and a Streamlit frontend. For correct functionality, the backend must be running first.

### 1. Running FastAPI

Start the backend API using `uvicorn` from the root directory:
```bash
uvicorn backend.main:app --reload
```
By default, the server runs on `http://127.0.0.1:8000`. You can inspect the interactive Swagger API documentation at `http://127.0.0.1:8000/docs`.

### 2. Running Streamlit

In a separate terminal (with the virtual environment active), start the user interface:
```bash
streamlit run frontend/app.py
```
This will open a local web server (typically at `http://localhost:8501`) displaying the dashboard.

---

## API Endpoints

The backend server exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Returns application status, version, and name. |
| `GET` | `/health` | Simple health check. |
| `POST` | `/research` | Starts a new research run. Compiles search, collections, findings, comparisons, and reports. |
| `GET` | `/research/projects` | Returns a list of all research runs in history (newest first). |
| `GET` | `/research/{project_id}` | Returns complete data for a project (details, sources, findings, comparisons, and report). |
| `GET` | `/research/{project_id}/sources` | Returns crawled sources for a project. |
| `GET` | `/research/{project_id}/findings` | Returns extracted findings for a project. |
| `GET` | `/research/{project_id}/comparisons` | Returns cross-source comparisons for a project. |
| `GET` | `/research/{project_id}/report` | Returns the synthesized final research report. |

### New Research POST Request Body Structure

```json
{
  "question": "What is the timeline of the James Webb Space Telescope's launch?",
  "max_results": 3
}
```

---

## Deep-Dive System Components

### 1. Gemini Integration (`ai_engine/llm.py`)
Utilizes the Google GenAI SDK to interact with Gemini. Structured JSON output is achieved by passing raw prompts along with JSON schemas into the `GenerateContentConfig(response_mime_type="application/json", response_schema=...)` parameter.

### 2. Search Provider Abstraction (`research/search.py`)
Decouples search utilities from the orchestration logic:
- `SearchProvider`: Abstract base class enforcing a `.search(query, max_results)` signature.
- `DuckDuckGoSearchProvider`: Uses the `ddgs` library to execute text queries, retrieving titles, URLs, and snippets.

### 3. Evidence-Grounded Findings (`ai_engine/analyzer.py`)
Restricts text analysis to a specific web page's text (capped at 15,000 characters). The model is strictly instructed:
* No external facts.
* Every finding must map to explicit text evidence.
* Yields a list of findings containing: `claim`, `evidence` (quote), and `confidence` (high, medium, low).

### 4. Cross-Source Comparison (`ai_engine/comparator.py`)
Compares findings across different sources (comparing up to 20 findings to keep prompts within reasonable size). It evaluates pairs of claims from different domains to identify:
- `agreement`: Substantially consistent claims.
- `support`: One finding strengthens or supplies additional data for another.
- `contradiction`: Incompatible claims.

### 5. Report Synthesis (`ai_engine/conclusion.py`)
Compiles all findings and cross-source comparisons into a structured JSON report format containing:
- Executive summary.
- List of key findings.
- Identified agreements & contradictions.
- Uncertainties (unsupported claims).
- Business implications.
- Direct final answer.

---

## Research History & UI Features

The Streamlit dashboard (`frontend/app.py`) provides full visibility of all persisted data:
- **Research History Sidebar:** Fetches past queries from the database. Clicking "Load Selected Research" updates the view state.
- **Evidence Tab:** Groups findings by source URL, showing individual claims, quotes (evidence), and confidence levels.
- **Comparison View Tab:** Displays relationship cards (e.g., Contradictions in red, Agreements in green, Support in blue) explaining how claims correlate.
- **Sources View Tab:** Shows crawler diagnostics, listing successfully scraped domains alongside failed URLs (network timeouts, page blockages, 404 errors) and their error messages.
- **Report Download:** Compiles the complete structured report into a formatted `.txt` file, downloadable directly with a single click.

---

## Failure Handling

- **Duplicate URL Prevention:** Protects against crawling the same URL multiple times within a project run.
- **Network Resilience:** Uses client timeouts in `httpx` and handles Exceptions thrown by unreachable servers.
- **Status Flagging:** When a webpage fails to crawl, a placeholder database entry is written with status `failed` and the exact exception trace, and the pipeline proceeds to the next URL.
- **JSON Validation Robustness:** Captures JSON parsing failures if the LLM output violates standard formats and throws graceful execution exceptions.

---

## Limitations

- **Truncation Boundaries:** Limits source content sizes to 15,000 characters and comparisons to 20 findings to prevent context window bloat.
- **Sequential Crawling:** The scraping process is currently synchronous and single-threaded.
- **Provider Dependencies:** DuckDuckGo scraping library is subject to search rate limits and changes to DuckDuckGo's page layouts.

---

## Future Enhancements

- **Asynchronous Scraping:** Integrate `asyncio` crawling to fetch webpages concurrently, improving performance.
- **Multi-Engine Search:** Combine results from Google Search API, Bing Search, and Exa.
- **File Upload Support:** Allow users to upload PDFs, text files, and spreadsheets directly to research projects.
- **Report Customization:** Enable users to edit, delete, or add claims manually in the Streamlit UI prior to final report generation.
- **Database Migrations:** Implement Alembic migrations for production-ready schema changes.

---

## Project Status

**Stable Prototype:** The application is fully functional. Both the REST API endpoints and Streamlit dashboard are verified and running locally.
