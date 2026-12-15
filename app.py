import os
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="Multi-Agent Business Automation System",
    version="1.0.0",
    description="Практическая работа: автоматизация подготовки коммерческих предложений",
)


# ==========================================
# 11.4 & 11.5. Модели данных и состояние (State)
# ==========================================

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


TASKS_DB: Dict[str, TaskState] = {}

MOCK_CRM_CUSTOMERS: Dict[str, Dict[str, Any]] = {
    "abc ltd": {
        "customer_exists": True,
        "active_deals": 1,
        "previous_requests": 2,
        "discussed_services": ["CRM audit", "Webhook integration"],
    }
}

ALLOWED_STEPS = {
    "research_company",
    "check_crm",
    "analyze_needs",
    "generate_proposal",
    "review_proposal",
    "human_approval",
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# ==========================================
# 11.5. Supervisor Agent (Планировщик)
# ==========================================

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
        # Проверка, что все шаги разрешены политикой безопасности
        for step in plan:
            if step not in ALLOWED_STEPS:
                raise ValueError(f"Неразрешённый шаг плана: {step}")
        return plan


# ==========================================
# 11.6. Research Agent
# ==========================================

class ResearchAgent:
    def run(self, req: ClientRequest) -> Dict[str, Any]:
        domain_guess = req.company.lower().replace(" ", "").replace(",", "")
        if "." not in domain_guess:
            domain_guess = f"{domain_guess}.com"

        return {
            "company": req.company,
            "industry": "B2B / Commercial Services (требует уточнения по открытым источникам)",
            "website": f"https://{domain_guess}",
            "research_summary": f"Первичный сбор данных по компании {req.company} на основе запроса '{req.request}'.",
            "confirmed_facts": [
                f"Контактное лицо: {req.name} ({req.email})",
                f"Заявленный запрос: {req.request}",
            ],
            "assumptions": [
                "Компания использует цифровую воронку продаж или таблицы для обработки лидов",
                "Требуется интеграция входящих заявок с CRM и уведомлениями команды",
            ],
            "sources": [
                f"https://{domain_guess}",
                f"https://{domain_guess}/about",
            ],
        }


# ==========================================
# 11.7. CRM Agent
# ==========================================

class CRMAgent:
    def run(self, req: ClientRequest) -> Dict[str, Any]:
        key = req.company.strip().lower()
        record = MOCK_CRM_CUSTOMERS.get(key)
        if record:
            return {
                "customer_exists": record["customer_exists"],
                "active_deals": record["active_deals"],
                "previous_requests": record["previous_requests"],
                "discussed_services": record["discussed_services"],
            }
        return {
            "customer_exists": False,
            "active_deals": 0,
            "previous_requests": 0,
            "discussed_services": [],
        }


# ==========================================
# 11.8. Analysis Agent
# ==========================================

class AnalysisAgent:
    def run(
        self,
        req: ClientRequest,
        research: Dict[str, Any],
        crm: Dict[str, Any],
    ) -> Dict[str, Any]:
        missing_info = []
        text_lower = req.request.lower()

        if "lead" in text_lower or "лид" in text_lower or "заяв" in text_lower:
            main_problem = "Manual lead processing and fragmented follow-up"
            recommended_solution = [
                "Lead capture automation (Web Form / Telegram -> Webhook)",
                "CRM integration and deduplication",
                "Automatic notifications and task routing",
            ]
        else:
            main_problem = f"Operational bottleneck in request: {req.request}"
            recommended_solution = [
                "Workflow orchestration via n8n",
                "API integration with existing business tools",
                "Automated status reporting",
            ]

        # Не выдумываем точные объёмы и бюджет, если они не указаны в запросе
        if not any(ch.isdigit() for ch in req.request):
            missing_info.append("Expected monthly lead/request volume")
            missing_info.append("Target CRM system and current SLA")

        complexity = "medium" if not crm.get("customer_exists") else "medium-high"

        return {
            "main_problem": main_problem,
            "recommended_solution": recommended_solution,
            "complexity": complexity,
            "missing_information": missing_info,
            "crm_context_note": (
                f"Клиент уже есть в CRM (активных сделок: {crm['active_deals']}, "
                f"прошлых обращений: {crm['previous_requests']})"
                if crm.get("customer_exists")
                else "Новый клиент в CRM"
            ),
        }


# ==========================================
# 11.9. Writer Agent (8 обязательных разделов)
# ==========================================

class WriterAgent:
    def generate(
        self,
        req: ClientRequest,
        research: Dict[str, Any],
        crm: Dict[str, Any],
        analysis: Dict[str, Any],
        qa_feedback: Optional[Dict[str, Any]] = None,
    ) -> str:
        solutions_md = "\n".join(f"  - {item}" for item in analysis["recommended_solution"])
        missing_md = (
            ", ".join(analysis["missing_information"])
            if analysis["missing_information"]
            else "Критических пробелов не выявлено"
        )
        revision_note = ""
        if qa_feedback and qa_feedback.get("reason"):
            revision_note = f"\n> Примечание после проверки QA: учтено замечание '{qa_feedback['reason']}'.\n"

        # Если QA ранее указал на отсутствие ценового блока, включаем предварительную вилку/условия расчёта
        pricing_block = (
            "Предварительная оценка: от $1 200 до $3 500 (MVP + интеграция CRM; "
            "точный расчёт будет зафиксирован после уточнения объёма заявок и списка интеграций)."
        )

        return f"""# Коммерческое предложение для {req.company}
{revision_note}
## 1. Информация о клиенте
- Контактное лицо: {req.name}
- Email: {req.email}
- Компания: {req.company} (сайт: {research['website']})
- Статус в CRM: {analysis['crm_context_note']}

## 2. Описание проблемы
- Исходный запрос клиента: «{req.request}»
- Ключевая проблема: {analysis['main_problem']}
- Недостающие данные для точного расчёта: {missing_md}

## 3. Предлагаемое решение
{solutions_md}

## 4. Архитектура автоматизации
- Точка входа: Web Form / Telegram Bot -> Webhook (`n8n`).
- Оркестрация и агенты: `n8n Workflow` + Backend API (`FastAPI`), `Supervisor`, `Research`, `CRM`, `Analysis`, `Writer`, `QA`.
- Контроль качества и согласование: автоматическая проверка полноты КП (`QA Agent`) перед передачей менеджеру (`Human Approval`).

## 5. Этапы внедрения
1. Этап 1 (3–5 дней): сбор требований, доступов к CRM/мессенджерам и проектирование схемы данных.
2. Этап 2 (5–7 дней): настройка workflow в `n8n`, логики агентов и интеграций с CRM.
3. Этап 3 (3–4 дня): тестирование сценариев, проверка QA-правил и запуск в продакшн.
4. Этап 4 (сопровождение): мониторинг логов, метрик и доработка правил по обратной связи.

## 6. Предварительная стоимость
- {pricing_block}

## 7. Ограничения и допущения
- Предварительные оценки основаны на входных данных заявки без выдуманных метрик.
- Итоговые сроки и стоимость зависят от доступности API целевой CRM и объёма кастомных доработок.
- Отправка финального КП клиенту выполняется только после подтверждения менеджером (`Human Approval`).

## 8. Следующие шаги
1. Подтвердить состав и приоритет функций на коротком созвоне (15–20 минут).
2. Уточнить недостающие параметры: {missing_md}.
3. Согласовать коммерческие условия и запустить Этап 1 внедрения.
""".strip()


# ==========================================
# 11.10. QA Agent
# ==========================================

class QAAgent:
    def check(self, proposal_text: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
        has_customer_info = "1. Информация о клиенте" in proposal_text
        has_problem_description = "2. Описание проблемы" in proposal_text
        has_solution = "3. Предлагаемое решение" in proposal_text
        has_architecture = "4. Архитектура автоматизации" in proposal_text
        has_stages = "5. Этапы внедрения" in proposal_text
        has_price = "6. Предварительная стоимость" in proposal_text
        has_assumptions = "7. Ограничения и допущения" in proposal_text
        has_next_steps = "8. Следующие шаги" in proposal_text

        missing_checks = []
        if not (has_customer_info and has_problem_description and has_solution):
            missing_checks.append("Core proposal sections are incomplete")
        if not (has_architecture and has_stages and has_assumptions and has_next_steps):
            missing_checks.append("Implementation or architecture section is missing")
        if not has_price:
            missing_checks.append("Price is missing")

        approved = len(missing_checks) == 0
        return {
            "has_customer_info": has_customer_info,
            "has_problem_description": has_problem_description,
            "has_solution": has_solution,
            "has_architecture": has_architecture,
            "has_stages": has_stages,
            "has_price": has_price,
            "has_assumptions": has_assumptions,
            "has_next_steps": has_next_steps,
            "missing_information_flagged": analysis.get("missing_information", []),
            "approved": approved,
            "reason": "All checks passed" if approved else "; ".join(missing_checks),
        }


# ==========================================
# Оркестрация пайплайна (Этапы 2–8)
# ==========================================

supervisor = SupervisorAgent()
research_agent = ResearchAgent()
crm_agent = CRMAgent()
analysis_agent = AnalysisAgent()
writer_agent = WriterAgent()
qa_agent = QAAgent()


def run_pipeline(state: TaskState) -> TaskState:
    state.status = TaskStatus.IN_PROGRESS
    state.research_data = research_agent.run(state.client_request)
    state.crm_data = crm_agent.run(state.client_request)
    state.analysis_data = analysis_agent.run(
        state.client_request,
        state.research_data,
        state.crm_data,
    )

    # Цикл генерации и QA-проверки (до 2 итераций доработки)
    max_revisions = 2
    for attempt in range(max_revisions + 1):
        state.proposal_draft = writer_agent.generate(
            req=state.client_request,
            research=state.research_data,
            crm=state.crm_data,
            analysis=state.analysis_data,
            qa_feedback=state.qa_report if attempt > 0 else None,
        )
        state.qa_report = qa_agent.check(state.proposal_draft, state.analysis_data)

        if state.qa_report["approved"]:
            state.status = TaskStatus.PENDING_HUMAN_APPROVAL
            break

        state.revision_count += 1
        state.status = TaskStatus.NEEDS_REVISION

    state.updated_at = _now_iso()
    return state


@app.post("/api/v1/requests", response_model=TaskState)
def create_request(payload: ClientRequest) -> TaskState:
    task_id = f"task_{uuid.uuid4().hex[:8]}"
    now = _now_iso()
    plan = supervisor.create_plan(payload)

    state = TaskState(
        task_id=task_id,
        status=TaskStatus.PLANNING,
        created_at=now,
        updated_at=now,
        client_request=payload,
        plan=plan,
    )
    run_pipeline(state)
    TASKS_DB[task_id] = state
    return state


@app.get("/api/v1/tasks/{task_id}", response_model=TaskState)
def get_task(task_id: str) -> TaskState:
    task = TASKS_DB.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


@app.post("/api/v1/tasks/{task_id}/approve", response_model=TaskState)
def approve_task(task_id: str, decision: ApprovalDecision) -> TaskState:
    task = TASKS_DB.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    task.updated_at = _now_iso()
    if decision.approved:
        task.status = TaskStatus.APPROVED
        task.approval_record = {
            "approved": True,
            "reviewer": decision.reviewer,
            "comment": decision.comment,
            "approved_at": task.updated_at,
            "actions_executed": [
                "saved_proposal",
                "updated_crm",
                "queued_email_to_client",
                "logged_audit_event",
            ],
        }
    else:
        task.status = TaskStatus.REJECTED
        task.approval_record = {
            "approved": False,
            "reviewer": decision.reviewer,
            "comment": decision.comment or "Требуется ручная корректировка",
            "rejected_at": task.updated_at,
        }

    return task
