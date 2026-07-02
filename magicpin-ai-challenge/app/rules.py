from __future__ import annotations

from typing import Any

from app.models import ContextEnvelope, ReplyRequest, TickRequest


def parse_context_request(body: dict[str, Any]) -> ContextEnvelope:
    required = ("scope", "context_id", "version", "payload")
    missing = [key for key in required if key not in body]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")
    if not isinstance(body["payload"], dict):
        raise ValueError("payload must be a JSON object")
    return ContextEnvelope(
        scope=str(body["scope"]),
        context_id=str(body["context_id"]),
        version=int(body["version"]),
        payload=body["payload"],
    )


def parse_tick_request(body: dict[str, Any]) -> TickRequest:
    trigger_ids = body.get("available_triggers")
    if not isinstance(trigger_ids, list) or not all(isinstance(item, str) for item in trigger_ids):
        raise ValueError("available_triggers must be a list of trigger ids")
    return TickRequest(now=body.get("now"), available_triggers=sorted(trigger_ids))


def parse_reply_request(body: dict[str, Any]) -> ReplyRequest:
    required = ("conversation_id", "merchant_id", "from_role", "message")
    missing = [key for key in required if key not in body]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")
    return ReplyRequest(
        conversation_id=str(body["conversation_id"]),
        merchant_id=str(body["merchant_id"]),
        customer_id=str(body["customer_id"]) if body.get("customer_id") else None,
        from_role=str(body["from_role"]),
        message=str(body["message"]).strip(),
        received_at=str(body["received_at"]) if body.get("received_at") else None,
        turn_number=int(body["turn_number"]) if body.get("turn_number") is not None else None,
    )

