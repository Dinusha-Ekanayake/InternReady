"""HTTP routes: a thin layer over the stateless consultation entry point."""

from fastapi import APIRouter, HTTPException

from api.schemas import (
    ActivityOut,
    ConsultStepRequest,
    DemoCaseOut,
    GapFrameOut,
    KnowledgeOut,
    QuestionSummaryOut,
    RuleDocOut,
    StepResponse,
)
from engine.engine import run_consultation
from engine.questions import InvalidAnswer
from knowledge.loader import load_knowledge_base

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/consult/step", response_model=StepResponse)
def consult_step(request: ConsultStepRequest) -> dict:
    """Run the engine on all answers so far; return the next question or the result."""
    try:
        return run_consultation(request.answers)
    except InvalidAnswer as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@router.get("/demo-cases", response_model=list[DemoCaseOut])
def demo_cases() -> list[dict]:
    return list(load_knowledge_base().demo_cases)


@router.get("/knowledge", response_model=KnowledgeOut)
def knowledge() -> KnowledgeOut:
    """Rules, frames and question metadata for the Knowledge Base viewer."""
    kb = load_knowledge_base()
    return KnowledgeOut(
        rules=[RuleDocOut(**doc) for doc in kb.rule_docs.values()],
        activities=[ActivityOut(id=k, **v) for k, v in kb.activities.items()],
        gaps=[GapFrameOut(id=k, title=v["title"], area=v["area"]) for k, v in kb.gaps.items()],
        questions=[
            QuestionSummaryOut(
                id=q["id"], stage=q["stage"], kind=q["kind"], role=q["role"], text=q["text"]
            )
            for q in kb.questions.values()
        ],
        areas={k: v["title"] for k, v in kb.areas.items()},
    )
