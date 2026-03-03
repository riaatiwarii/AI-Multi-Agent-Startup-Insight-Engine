from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import PipelineRequest, PipelineResult, RunListItem
from app.orchestrator import Orchestrator
from app.services.storage import StorageService

app = FastAPI(title="AI Autonomous Business Builder", version="0.1.0")
orchestrator = Orchestrator(artifacts_root=Path("artifacts"))
storage = StorageService(db_path=Path("data") / "runs.db")
web_dir = Path(__file__).parent / "web"
Path("artifacts").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=web_dir), name="static")
app.mount("/artifacts", StaticFiles(directory=Path("artifacts")), name="artifacts")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(web_dir / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/pipeline/run", response_model=PipelineResult)
def run_pipeline(payload: PipelineRequest) -> PipelineResult:
    result = orchestrator.run(payload)
    run_id = storage.save_run(
        created_at=result.created_at,
        topic=payload.topic,
        budget_usd=payload.budget_usd,
        target_region=payload.target_region,
        result=result.model_dump(),
    )
    return result.model_copy(update={"run_id": run_id})


@app.get("/pipeline/runs", response_model=list[RunListItem])
def list_runs(limit: int = 20) -> list[RunListItem]:
    return storage.list_runs(limit=max(1, min(limit, 100)))


@app.get("/config/requirements")
def config_requirements() -> dict[str, object]:
    return {
        "required_credentials": [],
        "optional_credentials": [
            {
                "name": "Ollama local model",
                "cost": "free/local",
                "use_case": "Improves wording and idea generation with local GenAI.",
            },
            {
                "name": "Hugging Face Inference token",
                "cost": "free tier available",
                "use_case": "Cloud fallback for GenAI when no local model is running.",
            },
        ],
        "free_data_sources_in_use": ["Reddit public JSON", "Hacker News Algolia API"],
        "analysis_components": [
            "Signal extraction from public discussions",
            "Problem prioritization by demand score and mentions",
            "Go-to-market channel and budget planning",
            "Conversion funnel projection",
            "12-month financial model",
        ],
    }
