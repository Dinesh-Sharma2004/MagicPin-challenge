from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request

from app.composer import compose_reply_action, compose_tick_actions
from app.history import detect_reply_mode
from app.rules import parse_context_request, parse_reply_request, parse_tick_request
from app.store import store


app = FastAPI(title="MagicPin Challenge Bot", docs_url=None, redoc_url=None)


@app.get("/v1/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/v1/metadata")
def metadata() -> dict[str, object]:
    return {
        "team_name": "Dinesh Sharma",
        "model": "deterministic-merchant-engine",
        "supports": ["/v1/healthz", "/v1/metadata", "/v1/context", "/v1/tick", "/v1/reply"],
    }


@app.post("/v1/context")
async def context(request: Request) -> dict[str, object]:
    body = await json_body(request)
    try:
        envelope = parse_context_request(body)
        store.save_context(envelope.scope, envelope.context_id, envelope.payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"accepted": True, "scope": envelope.scope, "context_id": envelope.context_id, "version": envelope.version}


@app.post("/v1/tick")
async def tick(request: Request) -> dict[str, object]:
    body = await json_body(request)
    try:
        tick_request = parse_tick_request(body)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    triggers = [store.triggers[trigger_id] for trigger_id in tick_request.available_triggers if trigger_id in store.triggers]
    actions = compose_tick_actions(triggers, store.merchants, store.customers)
    for action in actions:
        store.record_action(f"merchant:{action.merchant_id}", action.as_dict())
        if action.customer_id:
            store.record_action(f"conversation:{action.customer_id}", action.as_dict())
    return {"actions": [action.as_dict() for action in actions]}


@app.post("/v1/reply")
async def reply(request: Request) -> dict[str, object]:
    body = await json_body(request)
    try:
        reply_request = parse_reply_request(body)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    merchant = store.merchants.get(reply_request.merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="merchant context not found")
    customer = store.customers.get(reply_request.customer_id) if reply_request.customer_id else None

    mode = detect_reply_mode(reply_request.message)
    if mode == "auto_reply":
        return {"action": "end", "reason": "detected_auto_reply"}
    if mode == "hostile":
        return {"action": "end", "reason": "merchant_hostile"}

    prior_action = store.fetch_action(f"conversation:{reply_request.customer_id}") if reply_request.customer_id else None
    if not prior_action:
        prior_action = store.fetch_action(f"merchant:{reply_request.merchant_id}")

    action = compose_reply_action(reply_request.message, merchant, customer, prior_action)
    store.record_action(f"conversation:{reply_request.conversation_id}", action)
    return action


async def json_body(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Body must be valid JSON.") from exc
    if not isinstance(body, dict):
        raise HTTPException(status_code=422, detail="Body must be a JSON object.")
    return body

