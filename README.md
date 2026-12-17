# HPMO — HPC Memory Optimization Platform

**An AI-powered platform for intelligent memory allocation optimization in High-Performance Computing (HPC) environments.**

HPMO helps HPC cluster operators and Slurm users determine appropriate memory allocations for incoming jobs by analyzing historical workload behavior. It combines structured similarity-based retrieval, historical memory consumption analysis, and Large Language Model (LLM) reasoning to generate evidence-based memory recommendations.

The platform aims to balance two key challenges: reducing unnecessary memory reservations and minimizing Out-Of-Memory (OOM) failures.

## Key Features

- **Historical Job Retrieval:** Reuses an existing ChromaDB knowledge base containing 1,000 indexed HPC jobs.
- **Leakage-Free Retrieval:** Uses six submission-time features to identify similar historical workloads without exposing execution outcomes during matching.
- **Diversity-Aware Ranking:** Applies configurable feature weights and limits repeated job configurations in Top-K results.
- **Memory Analysis:** Evaluates historical memory consumption using P50, P75, P90, and maximum observed values.
- **OOM Risk Awareness:** Incorporates historical failure signals into recommendation generation.
- **LLM-Powered Recommendations:** Uses configurable Gemini, OpenAI, or OpenAI-compatible models to interpret retrieved evidence.
- **Interactive Dashboard:** Provides workload statistics, recommendation history, memory utilization, and analytical insights.

## System Architecture

HPMO follows a five-stage Retrieval-Augmented Generation (RAG) pipeline:

1. **Historical Knowledge Base:** Connects to the existing ChromaDB collection `hpmo_jobs_pilot_1000` and processed HPC workload datasets without modifying research artifacts.
2. **Job Representation:** Extracts six submission-time features: `alloccpus`, `allocgpus`, `allocmem`, `timelimit`, `partition`, and `nsteps`.
3. **Similarity-Based Retrieval:** Performs local weighted feature ranking, grouping identical configurations and limiting each configuration to three records. Default Top-K: 20.
4. **Evidence Construction:** Aggregates retrieved job information, completed-job memory percentiles, and historical OOM signals.
5. **LLM Reasoning & Validation:** Generates structured recommendations and validates outputs using Pydantic, memory bounds, and supporting-record checks.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| Backend | Python, FastAPI |
| RAG & Vector Database | LangChain, ChromaDB |
| LLM Integration | Google Gemini, OpenAI |
| Data Processing | Pandas, NumPy |
| Validation | Pydantic |
| Database | SQLite |
| Testing | Pytest |
| Deployment | Docker, Docker Compose, Nginx |

## Project Structure

```text
Minor Project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── vector_store_service.py
│   │   │   ├── retriever_service.py
│   │   │   ├── context_builder.py
│   │   │   ├── llm_service.py
│   │   │   ├── recommendation_service.py
│   │   │   ├── history_store.py
│   │   │   └── analytics_service.py
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   └── pages/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git
- Existing HPMO ChromaDB persistence directory
- API key for the selected LLM provider

### 1. Clone the Repository

```bash
git clone <repository-url>
cd "Minor Project"
```

### 2. Configure the Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

Create your environment configuration:

```powershell
Copy-Item .env.example .env
```

Configure your LLM credentials and ChromaDB paths in `.env`.

### 3. Start the Backend

```bash
uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
```

### 4. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### Running with Docker

```bash
docker compose up --build -d
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/api/health |

Stop containers using:

```bash
docker compose down
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | System and service health |
| GET | `/api/dashboard` | Dashboard metrics and statistics |
| GET | `/api/partitions` | Available Slurm partitions |
| GET | `/api/jobs` | Search and filter historical jobs |
| GET | `/api/jobs/{record_id}` | Historical job details |
| POST | `/api/recommend` | Generate memory recommendations |
| GET | `/api/recommendations` | Recommendation history |
| GET | `/api/recommendations/{id}` | Recommendation details |
| GET | `/api/analytics` | Memory utilization and validation metrics |

Interactive API documentation is available at `/docs`.

## Evaluation

HPMO evaluates recommendation performance using:

- **MAE:** Mean Absolute Error.
- **MedAE:** Median Absolute Error.
- **RMSE:** Root Mean Squared Error.
- **Memory Wastage:** Unused reserved memory.
- **OOM Frequency:** Incidence of memory-related job failures.

The research also investigates retrieval-based recommendations against conventional heuristic allocation approaches using held-out workload data.

## Data Integrity & Security

- Existing ChromaDB collections and research datasets are reused without overwriting or unnecessary re-indexing.
- Historical execution outcomes are separated from submission-time retrieval features.
- Recommendation history is stored independently in SQLite.
- API credentials are managed through environment variables.
- `.env` files and private credentials must never be committed to Git.

## Research Foundation

HPMO builds upon research in Retrieval-Augmented Generation, HPC workload prediction, job failure analysis, and memory resource optimization. Its central research objective is to investigate whether historical workload retrieval and evidence-based LLM reasoning can improve memory allocation decisions.

## Future Scope

- Live Slurm integration.
- Automated memory recommendations during job submission.
- Larger historical knowledge bases.
- Improved OOM risk estimation.
- Adaptive similarity weighting.
- Online learning from newly completed HPC jobs.

---

**HPMO — Towards efficient, reliable, and intelligent memory allocation in High-Performance Computing.**
