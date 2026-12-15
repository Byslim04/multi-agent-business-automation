from typing import Any


class ResearchAgent:
    """Сбор отраслевого контекста и вводных данных по задаче клиента."""

    def run(self, request_data: dict[str, Any]) -> dict[str, Any]:
        industry = request_data.get("industry", "B2B")
        goal = request_data.get("goal", "Автоматизация бизнес-процессов")
        return {
            "agent": "research",
            "industry": industry,
            "market_context": f"Типовые сценарии внедрения в сегменте {industry} для задачи: {goal}",
            "key_risks": [
                "Неполные исходные требования на старте",
                "Необходимость интеграции с текущими учётными системами",
            ],
        }
