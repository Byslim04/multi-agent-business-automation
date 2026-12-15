from dataclasses import dataclass
from enum import Enum
from typing import Any


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class ApprovalRecord:
    proposal_id: str
    status: ApprovalStatus
    comment: str = ""
    payload: dict[str, Any] | None = None


class ApprovalService:
    """Сервис управления статусами согласования предварительных КП."""

    def __init__(self) -> None:
        self._records: dict[str, ApprovalRecord] = {}

    def submit_for_approval(
        self, proposal_id: str, payload: dict[str, Any] | None = None
    ) -> ApprovalRecord:
        record = ApprovalRecord(
            proposal_id=proposal_id,
            status=ApprovalStatus.PENDING,
            comment="Отправлено на проверку и согласование",
            payload=payload or {},
        )
        self._records[proposal_id] = record
        return record

    def approve(self, proposal_id: str, comment: str = "Согласовано") -> ApprovalRecord:
        record = self._get_or_create(proposal_id)
        record.status = ApprovalStatus.APPROVED
        record.comment = comment
        return record

    def reject(self, proposal_id: str, comment: str = "Требует доработки") -> ApprovalRecord:
        record = self._get_or_create(proposal_id)
        record.status = ApprovalStatus.REJECTED
        record.comment = comment
        return record

    def get_status(self, proposal_id: str) -> ApprovalRecord:
        return self._get_or_create(proposal_id)

    def _get_or_create(self, proposal_id: str) -> ApprovalRecord:
        if proposal_id not in self._records:
            self._records[proposal_id] = ApprovalRecord(
                proposal_id=proposal_id,
                status=ApprovalStatus.PENDING,
            )
        return self._records[proposal_id]
