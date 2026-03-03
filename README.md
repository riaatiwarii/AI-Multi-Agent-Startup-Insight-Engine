# AI Autonomous Business Builder

AI Autonomous Business Builder is a modular multi-agent system designed to explore and validate startup ideas using public data signals and structured business modeling.

The system orchestrates several specialized agents that simulate the early stages of building a startup — from identifying market pain points to projecting financial outcomes.

This project focuses on building a repeatable framework for evaluating opportunities rather than automatically generating businesses.

---

## Overview

The system coordinates multiple agents that work together in a pipeline:

- **Market Research Agent** – Extracts demand signals from public discussions.
- **Product Generator Agent** – Proposes potential product concepts and feature sets.
- **Marketing Agent** – Generates a go-to-market strategy and channel plan.
- **Analytics Agent** – Simulates funnel performance using benchmark assumptions.
- **Financial Planning Agent** – Produces MRR projections, operational cost estimates, and runway calculations.

Each pipeline run analyzes a topic and generates structured insights that can be reviewed through the UI or API.

---

## How the System Works

1. A topic is provided by the user.
2. The Market Research Agent collects signals from public sources.
3. Problems and opportunities are ranked by demand indicators.
4. The Product Agent proposes a potential solution direction.
5. The Marketing Agent generates a go-to-market strategy.
6. The Analytics Agent estimates funnel performance.
7. The Financial Agent models revenue and cost projections.
8. Results are stored in SQLite for future reference.

---

## Data Sources

The system uses free public endpoints for early validation:

- Reddit public JSON endpoints
- Hacker News Algolia API

If sufficient signals are not found, the system returns:

`validation_status: insufficient_evidence`

This prevents the generation of synthetic or fabricated market demand.

---

## Optional GenAI Support

The system can optionally use LLMs to improve summarization and idea generation.

### Local Models (Recommended)

Using Ollama:

- No API key required
- Runs fully local

### Cloud Fallback

Hugging Face Inference API (free tier supported)

If no LLM is configured, the system runs using deterministic logic only.

---

## Tech Stack

- Python
- FastAPI
- SQLite
- Uvicorn
- Pydantic
- Requests

---

## Project Structure

app/
agents/
services/
models/
api/
data/
runs.db
.env.example
requirements.txt


---

## Quick Start

Create a virtual environment and install dependencies:

cd "d:\agentic ai project"
python -m venv .venv
..venv\Scripts\activate
pip install -r requirements.txt

Start the server:


uvicorn app.main:app --reload


Open in browser:

UI  
http://127.0.0.1:8000/

API Documentation  
http://127.0.0.1:8000/docs

---

## API Endpoints

Health check:

GET /health

Run the pipeline:

POST /pipeline/run


View previous runs:


GET /pipeline/runs?limit=20


View configuration requirements:


GET /config/requirements


---

## Example Request


{
"topic": "ai sales automation for clinics",
"budget_usd": 1200,
"target_region": "US",
"use_llm": false
}


---

## Environment Configuration

Copy `.env.example` and update if you want to enable LLM support.

### Ollama Example


LLM_PROVIDER=ollama
LLM_MODEL=llama3.1:8b
OLLAMA_URL=http://localhost:11434


### Hugging Face Example


LLM_PROVIDER=huggingface
LLM_MODEL=<hf-model-id>
HUGGINGFACE_API_TOKEN=<token>


---

## Design Principles

- Deterministic analysis before generative AI
- Avoid synthetic or fabricated market signals
- Maintain transparent modeling assumptions
- Ensure runs are reproducible
- Store results for comparison and analysis

---

## Current Limitations

- Public data sources can be rate-limited
- Niche markets may not appear in Reddit or Hacker News discussions
- Funnel simulations rely on benchmark assumptions
- Marketing plans are structural simulations and do not execute real ad campaigns

---

## Purpose

This project is intended as an experimental framework for:

- Studying multi-agent orchestration
- Exploring automated market research workflows
- Rapidly evaluating startup hypotheses
- Learning practical AI system architecture

It is not intended to function as a fully autonomous startup generator.

---

## License

This project is provided for educational and experimental purposes.