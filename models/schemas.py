from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class TaskStatus(str, Enum):
    PLANNING = "planning"
    IN_PROGRESS = "in_progress"
    NEEDS_REVISION = "needs_revision"
    PENDING_HUMAN_APPROVAL = "pending_human_approval"
    APPROVED = "approved"
    REJECTED = "rejected"


class ClientRequest(BaseModel):
    name: str = Field(..., min_length=1, examples=["Alex"])
    company: str = Field(..., min_length=1, examples=["ABC Ltd"])
    email: EmailStr = Field(..., examples=["alex@example.com"])
    request: str = Field(..., min_length=3, examples=["We need lead automation"])


class ApprovalDecision(BaseModel):
    approved: bool
    reviewer: str = Field(default="Sales Manager")
    comment: Optional[str] = None


class TaskState(BaseModel):
    task_id: str
    status: TaskStatus
    created_at: str
    updated_at: str
    client_request: ClientRequest
    plan: List[str]
    research_data: Dict[str, Any] = {}
    crm_data: Dict[str, Any] = {}
    analysis_data: Dict[str, Any] = {}
    proposal_draft: str = ""
    qa_report: Dict[str, Any] = {}
    revision_count: int = 0
    approval_record: Optional[Dict[str, Any]] = None
```[span_6](start_span)[span_6](end_span)[span_7](start_span)[span_7](end_span)[span_8](start_span)[span_8](end_span)[span_9](start_span)[span_9](end_span)[span_10](start_span)[span_10](end_span)

#### `app/state.py`
```python
from datetime import datetime, timezone
from typing import Dict
from models.schemas import TaskState


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class InMemoryStateStore:
    def __init__(self) -> None:
        self._tasks: Dict[str, TaskState] = {}

    def save(self, task: TaskState) -> TaskState:
        task.updated_at = now_iso()
        self._tasks[task.task_id] = task
        return task

    def get(self, task_id: str) -> TaskState | None:
        return self._tasks.get(task_id)

    def list_all(self) -> Dict[str, TaskState]:
        return dict(self._tasks)
```[span_11](start_span)[span_11](end_span)[span_12](start_span)[span_12](end_span)[span_13](start_span)[span_13](end_span)

#### `app/supervisor.py`
```python
from typing import List
from models.schemas import ClientRequest

ALLOWED_STEPS = {
    "research_company",
    "check_crm",
    "analyze_needs",
    "generate_proposal",
    "review_proposal",
    "human_approval",
}


class SupervisorAgent:
    def create_plan(self, req: ClientRequest) -> List[str]:
        plan = [
            "research_company",
            "check_crm",
            "analyze_needs",
            "generate_proposal",
            "review_proposal",
            "human_approval",
        ]
        for step in plan:
            if step not in ALLOWED_STEPS:
                raise ValueError(f"Operation not allowed: {step}")
        return plan
```[span_14](start_span)[span_14](end_span)[span_15](start_span)[span_15](end_span)[span_16](start_span)[span_16](end_span)

#### `tools/web_search.py`
```python
from typing import Dict, List


class WebSearchTool:
    def search_company(self, company: str, request_text: str) -> Dict[str, object]:
        slug = "".join(ch for ch in company.lower() if ch.isalnum()) or "company"
        domain = f"{slug}.com"
        sources: List[str] = [f"https://{domain}", f"https://{domain}/about"]
        return {
            "company": company,
            "industry": "B2B / Commercial Services",
            "website": f"https://{domain}",
            "research_summary": f"Collected initial profile for {company} regarding '{request_text}'.",
            "sources": sources,
        }
```[span_17](start_span)[span_17](end_span)[span_18](start_span)[span_18](end_span)[span_19](start_span)[span_19](end_span)[span_20](start_span)[span_20](end_span)

#### `tools/crm_api.py`
```python
from typing import Any, Dict


class CRMClient:
    def __init__(self) -> None:
        self._records: Dict[str, Dict[str, Any]] = {
            "abc ltd": {
                "customer_exists": True,
                "active_deals": 1,
                "previous_requests": 2,
                "discussed_services": ["CRM audit", "Webhook intake"],
            }
        }

    def lookup_customer(self, company: str) -> Dict[str, Any]:
        key = company.strip().lower()
        if key in self._records:
            return dict(self._records[key])
        return {
            "customer_exists": False,
            "active_deals": 0,
            "previous_requests": 0,
            "discussed_services": [],
        }

    def update_customer_proposal(self, company: str, summary: str) -> Dict[str, Any]:
        key = company.strip().lower()
        record = self._records.setdefault(
            key,
            {
                "customer_exists": True,
                "active_deals": 1,
                "previous_requests": 1,
                "discussed_services": [],
            },
        )
        record["last_proposal_summary"] = summary
        return {"updated": True, "company": company}
```[span_21](start_span)[span_21](end_span)[span_22](start_span)[span_22](end_span)[span_23](start_span)[span_23](end_span)[span_24](start_span)[span_24](end_span)

#### `tools/document_generator.py`
```python
from typing import Dict, List, Optional
from models.schemas import ClientRequest


class DocumentGenerator:
    def build_proposal_markdown(
        self,
        req: ClientRequest,
        research: Dict[str, object],
        crm: Dict[str, object],
        analysis: Dict[str, object],
        qa_feedback: Optional[Dict[str, object]] = None,
    ) -> str:
        solutions: List[str] = list(analysis.get("recommended_solution", []))
        missing: List[str] = list(analysis.get("missing_information", []))

        solutions_block = "\n".join(f"- {item}" for item in solutions) or "- Workflow automation"
        missing_text = ", ".join(missing) if missing else "None"
        qa_note = ""
        if qa_feedback and qa_feedback.get("reason"):
            qa_note = f"\n> QA revision note: {qa_feedback['reason']}\n"

        return f"""# Preliminary Commercial Proposal — {req.company}
{qa_note}
## 1. Информация о клиенте
- Контакт: {req.name} ({req.email})
- Компания: {req.company} ({research.get("website", "")})
- CRM статус: customer_exists={crm.get("customer_exists")}, active_deals={crm.get("active_deals")}, previous_requests={crm.get("previous_requests")}

## 2. Описание проблемы
- Запрос: {req.request}
- Основная проблема: {analysis.get("main_problem", "")}
- Уточняемые данные: {missing_text}

## 3. Предлагаемое решение
{solutions_block}

## 4. Архитектура автоматизации
- Вход: Web Form / Telegram -> Webhook -> n8n Workflow -> FastAPI Backend
- Агенты: Supervisor -> Research, CRM, Analysis -> Writer -> QA -> Human Approval

## 5. Этапы внедрения
- Этап 1: Сбор требований и доступов (3–5 дней)
- Этап 2: Настройка n8n, агентов и CRM-интеграций (5–7 дней)
- Этап 3: Тестирование и запуск (3–4 дня)

## 6. Предварительная стоимость
- Ориентировочный диапазон: от $1,200 до $3,500 (уточняется после подтверждения объёмов и интеграций).

## 7. Ограничения и допущения
- Оценки предварительные; метрики и объёмы не выдумываются без подтверждения клиента.
- Итоговая отправка возможна только после шага Human Approval.

## 8. Следующие шаги
- Провести короткий созвон для уточнения деталей: {missing_text}.
- Подтвердить КП у менеджера и запустить этап 1.
""".strip()
```[span_25](start_span)[span_25](end_span)[span_26](start_span)[span_26](end_span)[span_27](start_span)[span_27](end_span)[span_28](start_span)[span_28](end_span)[span_29](start_span)[span_29](end_span)

#### `agents/research.py`
```python
from typing import Any, Dict
from models.schemas import ClientRequest
from tools.web_search import WebSearchTool


class ResearchAgent:
    def __init__(self, search_tool: WebSearchTool | None = None) -> None:
        self.search_tool = search_tool or WebSearchTool()

    def run(self, req: ClientRequest) -> Dict[str, Any]:
        info = self.search_tool.search_company(req.company, req.request)
        info["confirmed_facts"] = [
            f"Client name: {req.name}",
            f"Client email: {req.email}",
            f"Request: {req.request}",
        ]
        info["assumptions"] = [
            "Company processes incoming requests manually or across disconnected tools",
        ]
        return info
```[span_30](start_span)[span_30](end_span)[span_31](start_span)[span_31](end_span)[span_32](start_span)[span_32](end_span)[span_33](start_span)[span_33](end_span)

#### `agents/crm.py`
```python
from typing import Any, Dict
from models.schemas import ClientRequest
from tools.crm_api import CRMClient


class CRMAgent:
    def __init__(self, crm_client: CRMClient | None = None) -> None:
        self.crm_client = crm_client or CRMClient()

    def run(self, req: ClientRequest) -> Dict[str, Any]:
        return self.crm_client.lookup_customer(req.company)
```[span_34](start_span)[span_34](end_span)[span_35](start_span)[span_35](end_span)[span_36](start_span)[span_36](end_span)[span_37](start_span)[span_37](end_span)

#### `agents/analysis.py`
```python
from typing import Any, Dict
from models.schemas import ClientRequest


class AnalysisAgent:
    def run(self, req: ClientRequest, research: Dict[str, Any], crm: Dict[str, Any]) -> Dict[str, Any]:
        missing_info = []
        if not any(ch.isdigit() for ch in req.request):
            missing_info.append("Expected monthly lead volume")

        lower_req = req.request.lower()
        if "lead" in lower_req or "лид" in lower_req:
            main_problem = "Manual lead processing"
            recommended_solution = [
                "Lead capture automation",
                "CRM integration",
                "Automatic notifications",
            ]
        else:
            main_problem = f"Manual handling of request: {req.request}"
            recommended_solution = [
                "Automated workflow routing",
                "CRM status synchronization",
                "Proposal draft generation",
            ]

        return {
            "main_problem": main_problem,
            "recommended_solution": recommended_solution,
            "complexity": "medium",
            "missing_information": missing_info,
            "has_existing_crm_history": bool(crm.get("customer_exists")),
        }
```[span_38](start_span)[span_38](end_span)[span_39](start_span)[span_39](end_span)[span_40](start_span)[span_40](end_span)[span_41](start_span)[span_41](end_span)

#### `agents/writer.py`
```python
from typing import Any, Dict, Optional
from models.schemas import ClientRequest
from tools.document_generator import DocumentGenerator


class WriterAgent:
    def __init__(self, doc_gen: DocumentGenerator | None = None) -> None:
        self.doc_gen = doc_gen or DocumentGenerator()

    def run(
        self,
        req: ClientRequest,
        research: Dict[str, Any],
        crm: Dict[str, Any],
        analysis: Dict[str, Any],
        qa_feedback: Optional[Dict[str, Any]] = None,
    ) -> str:
        return self.doc_gen.build_proposal_markdown(
            req=req,
            research=research,
            crm=crm,
            analysis=analysis,
            qa_feedback=qa_feedback,
        )
```[span_42](start_span)[span_42](end_span)[span_43](start_span)[span_43](end_span)[span_44](start_span)[span_44](end_span)[span_45](start_span)[span_45](end_span)[span_46](start_span)[span_46](end_span)

#### `agents/qa.py`
```python
from typing import Any, Dict


class QAAgent:
    def run(self, proposal: str) -> Dict[str, Any]:
        has_customer_info = "1. Информация о клиенте" in proposal
        has_problem_description = "2. Описание проблемы" in proposal
        has_solution = "3. Предлагаемое решение" in proposal
        has_price = "6. Предварительная стоимость" in proposal
        has_assumptions = "7. Ограничения и допущения" in proposal

        approved = all([
            has_customer_info,
            has_problem_description,
            has_solution,
            has_price,
            has_assumptions,
        ])

        return {
            "has_customer_info": has_customer_info,
            "has_problem_description": has_problem_description,
            "has_solution": has_solution,
            "has_price": has_price,
            "has_assumptions": has_assumptions,
            "approved": approved,
            "reason": "All mandatory checks passed" if approved else "Mandatory sections or price missing",
        }
```[span_47](start_span)[span_47](end_span)[span_48](start_span)[span_48](end_span)[span_49](start_span)[span_49](end_span)[span_50](start_span)[span_50](end_span)

#### `services/database.py` и `services/approval.py`
```python
# services/database.py
from app.state import InMemoryStateStore

store = InMemoryStateStore()
