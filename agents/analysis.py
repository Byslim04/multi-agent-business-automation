from typing import Any


class AnalysisAgent:
    """Декомпозиция объёма работ, оценка сроков и предварительного бюджета."""

    def run(
        self,
        request_data: dict[str, Any],
        research_out: dict[str, Any],
        crm_out: dict[str, Any],
    ) -> dict[str, Any]:
        modules = request_data.get(
            "modules",
            ["Аналитика и проектирование", "Разработка ядра", "Интеграции и тестирование"],
        )
        estimated_weeks = max(2, len(modules) * 2)
        estimated_cost = len(modules) * 150_000
        return {
            "agent": "analysis",
            "scope": modules,
            "estimated_weeks": estimated_weeks,
            "estimated_cost_rub": estimated_cost,
            "notes": f"Учтён сегмент {research_out.get('industry')} и профиль клиента {crm_out.get('client_name')}",
        }
