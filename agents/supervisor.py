from typing import Any

from .analysis import AnalysisAgent
from .crm import CRMAgent
from .qa import QAAgent
from .research import ResearchAgent
from .writer import WriterAgent


class SupervisorAgent:
    """Оркестратор мультиагентного пайплайна подготовки КП."""

    def __init__(self) -> None:
        self.research = ResearchAgent()
        self.crm = CRMAgent()
        self.analysis = AnalysisAgent()
        self.writer = WriterAgent()
        self.qa = QAAgent()

    def execute(self, request_data: dict[str, Any]) -> dict[str, Any]:
        research_out = self.research.run(request_data)
        crm_out = self.crm.run(request_data)
        analysis_out = self.analysis.run(request_data, research_out, crm_out)
        writer_out = self.writer.run(crm_out, research_out, analysis_out)
        qa_out = self.qa.run(writer_out, analysis_out)

        return {
            "status": "ready_for_approval" if qa_out["passed"] else "needs_revision",
            "proposal_draft": writer_out["draft_text"],
            "estimate": {
                "weeks": analysis_out["estimated_weeks"],
                "cost_rub": analysis_out["estimated_cost_rub"],
            },
            "qa": qa_out,
            "trace": {
                "research": research_out,
                "crm": crm_out,
                "analysis": analysis_out,
            },
        }
