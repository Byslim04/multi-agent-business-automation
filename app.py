from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from agents import SupervisorAgent
from services.approval import ApprovalService

app = FastAPI(
    title="Multi-Agent Business Automation System",
    version="0.1.0",
    description="Автоматизация подготовки предварительных коммерческих предложений на базе мультиагентного подхода.",
)

supervisor = SupervisorAgent()
approval_service = ApprovalService()


class ProposalRequest(BaseModel):
    client_name: str = Field(..., min_length=1, examples=["ООО «Вектор»"])
    industry: str = Field(default="B2B", examples=["Логистика"])
    goal: str = Field(
        default="Автоматизация бизнес-процессов",
        examples=["Сократить время подготовки КП и согласования заявок"],
    )
    budget_tier: str = Field(default="medium", examples=["medium"])
    modules: list[str] = Field(
        default_factory=lambda: [
            "Аналитика и проектирование",
            "Разработка ядра",
            "Интеграции и тестирование",
        ]
    )
    decision_makers: list[str] = Field(
        default_factory=lambda: ["Руководитель проекта", "Финансовый директор"]
    )


class ApprovalActionRequest(BaseModel):
    comment: str = Field(default="", max_length=500)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/proposals/generate")
def generate_proposal(payload: ProposalRequest) -> dict[str, Any]:
    result = supervisor.execute(payload.model_dump())
    proposal_id = f"prop-{abs(hash(payload.client_name + payload.goal)) % 100000}"
    approval = approval_service.submit_for_approval(proposal_id=proposal_id, payload=result)
    return {
        "proposal_id": proposal_id,
        "approval_status": approval.status,
        **result,
    }


@app.get("/proposals/{proposal_id}/approval")
def get_approval_status(proposal_id: str) -> dict[str, Any]:
    record = approval_service.get_status(proposal_id)
    return {
        "proposal_id": record.proposal_id,
        "status": record.status,
        "comment": record.comment,
    }


@app.post("/proposals/{proposal_id}/approve")
def approve_proposal(proposal_id: str, body: ApprovalActionRequest) -> dict[str, Any]:
    record = approval_service.approve(proposal_id, comment=body.comment or "Согласовано")
    return {
        "proposal_id": record.proposal_id,
        "status": record.status,
        "comment": record.comment,
    }


@app.post("/proposals/{proposal_id}/reject")
def reject_proposal(proposal_id: str, body: ApprovalActionRequest) -> dict[str, Any]:
    record = approval_service.reject(proposal_id, comment=body.comment or "Требует доработки")
    return {
        "proposal_id": record.proposal_id,
        "status": record.status,
        "comment": record.comment,
    }
