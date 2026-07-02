from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


JsonDict = dict[str, Any]


@dataclass(frozen=True)
class ContextEnvelope:
    scope: str
    context_id: str
    version: int
    payload: JsonDict


@dataclass(frozen=True)
class TickRequest:
    now: str | None
    available_triggers: list[str]


@dataclass(frozen=True)
class ReplyRequest:
    conversation_id: str
    merchant_id: str
    customer_id: str | None
    from_role: str
    message: str
    received_at: str | None
    turn_number: int | None


@dataclass(frozen=True)
class Opportunity:
    kind: str
    score: float
    merchant_id: str
    customer_id: str | None
    trigger_id: str
    trigger_kind: str
    suppression_key: str
    reason: str
    facts: JsonDict = field(default_factory=dict)


@dataclass(frozen=True)
class Action:
    merchant_id: str
    customer_id: str | None
    trigger_id: str
    body: str
    cta: str
    send_as: str
    suppression_key: str
    rationale: str

    def as_dict(self) -> JsonDict:
        return {
            "merchant_id": self.merchant_id,
            "customer_id": self.customer_id,
            "trigger_id": self.trigger_id,
            "body": self.body,
            "message": self.body,
            "cta": self.cta,
            "send_as": self.send_as,
            "suppression_key": self.suppression_key,
            "rationale": self.rationale,
        }

