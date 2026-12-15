from typing import Any


class CRMAgent:
    """Извлечение и нормализация профиля клиента и истории взаимодействий."""

    def run(self, request_data: dict[str, Any]) -> dict[str, Any]:
        client_name = request_data.get("client_name", "Новый клиент")
        budget_tier = request_data.get("budget_tier", "medium")
        return {
            "agent": "crm",
            "client_name": client_name,
            "budget_tier": budget_tier,
            "decision_makers": request_data.get(
                "decision_makers", ["Руководитель проекта", "Финансовый директор"]
            ),
        }
