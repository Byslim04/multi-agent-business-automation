from typing import Any


class QAAgent:
    """Проверка полноты, логики и отсутствия критических пробелов в черновике КП."""

    def run(self, draft_out: dict[str, Any], analysis_out: dict[str, Any]) -> dict[str, Any]:
        draft_text = draft_out.get("draft_text", "")
        issues: list[str] = []

        if not draft_text.strip():
            issues.append("Пустой текст коммерческого предложения")
        if analysis_out.get("estimated_cost_rub", 0) <= 0:
            issues.append("Не рассчитана предварительная стоимость")
        if not analysis_out.get("scope"):
            issues.append("Не указан состав работ")

        return {
            "agent": "qa",
            "passed": len(issues) == 0,
            "issues": issues,
        }
