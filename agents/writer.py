from typing import Any


class WriterAgent:
    """Формирование структурированного черновика коммерческого предложения."""

    def run(
        self,
        crm_out: dict[str, Any],
        research_out: dict[str, Any],
        analysis_out: dict[str, Any],
    ) -> dict[str, Any]:
        scope_lines = "\n".join(f"- {item}" for item in analysis_out.get("scope", []))
        proposal_text = (
            f"Предварительное коммерческое предложение для {crm_out.get('client_name')}\n\n"
            f"Контекст: {research_out.get('market_context')}\n\n"
            f"Состав работ:\n{scope_lines}\n\n"
            f"Ориентировочный срок: {analysis_out.get('estimated_weeks')} нед.\n"
            f"Предварительная оценка бюджета: {analysis_out.get('estimated_cost_rub')} руб."
        )
        return {
            "agent": "writer",
            "draft_text": proposal_text,
        }
