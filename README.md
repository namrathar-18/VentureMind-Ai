# VentureMind AI

AI-powered startup due diligence and investment intelligence platform for venture capital firms, angel investors, accelerators, incubators, and founders.

## What It Does

VentureMind AI lets users upload startup documents such as pitch decks, business plans, financial statements, and market research. The platform extracts startup signals and generates an investor-style due diligence report with competitor, founder, risk, and funding-success insights.

## Core Modules

- Startup document upload center for PDF, PPT/PPTX, DOC/DOCX, XLS/XLSX, CSV, and text files
- AI startup analyzer for industry, business model, revenue streams, market segment, target customers, and funding stage
- Competitor intelligence engine with strength, market position, and innovation scores
- Founder evaluation module with credibility scoring
- Investment risk engine for financial, market, regulatory, and technology risks
- AI VC report generator with executive summary, strengths, weaknesses, opportunity, risks, and recommendation
- Startup improvement coach for pricing, revenue, market expansion, and product suggestions
- VC Copilot chat prompts for investment questions
- Funding success predictor for Seed, Series A, and Series B probability

## Tech Stack

- Frontend: Streamlit
- Backend: FastAPI
- Database: MongoDB, with local JSON fallback for development
- AI: OpenAI or Gemini adapters, with deterministic local analysis fallback
- Retrieval: LangChain, FAISS, Sentence Transformers ready
- Deployment: Docker and Docker Compose

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn backend.main:app --reload --port 8000
```

Start the Streamlit app in another terminal:

```bash
streamlit run frontend/app.py
```

Open `http://localhost:8501`.

## Environment Variables

Create a `.env` file from `.env.example`.

```bash
OPENAI_API_KEY=
GEMINI_API_KEY=
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=venturemind
VENTUREMIND_STORAGE=storage
```

If no AI key is configured, VentureMind AI uses a transparent local scoring engine so the demo remains fully usable.

## Docker

```bash
docker compose up --build
```

Frontend: `http://localhost:8501`

Backend: `http://localhost:8000/docs`

## Project Structure

```text
backend/       FastAPI API and service layer
frontend/      Streamlit user interface
storage/       Local generated reports and JSON fallback data
tests/         Unit tests
```

## API Highlights

- `POST /analyze` uploads startup files and returns a full VC analysis
- `POST /chat` asks the VC Copilot questions about an analysis
- `GET /analyses` lists previous analyses
- `GET /reports/{analysis_id}/pdf` downloads a PDF report
- `GET /reports/{analysis_id}/excel` downloads an Excel workbook

