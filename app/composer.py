from __future__ import annotations

from typing import Any

from app.models import Action, Opportunity
from app.scoring import choose_opportunity
from app.suppression import is_suppressed, mark_sent
from app.templates import render_action


def compose_tick_actions(triggers: list[dict[str, Any]], merchants: dict[str, dict[str, Any]], customers: dict[str, dict[str, Any]]) -> list[Action]:
    actions: list[Action] = []
    for trigger in sorted(triggers, key=lambda item: item["id"]):
        merchant = merchants.get(trigger.get("merchant_id"))
        if not merchant:
            continue
        customer = customers.get(trigger.get("customer_id")) if trigger.get("customer_id") else None
        opportunity = choose_opportunity(trigger["id"], trigger, merchant, customer)
        if not opportunity or is_suppressed(opportunity.suppression_key):
            continue
        action = render_action(opportunity, merchant, customer)
        mark_sent(opportunity.suppression_key)
        actions.append(action)
    return actions


def compose_reply_action(reply_message: str, merchant: dict[str, Any], customer: dict[str, Any] | None, prior_action: dict[str, Any] | None) -> dict[str, Any]:
    lower = reply_message.lower()
    if prior_action:
        if any(token in lower for token in ("yes", "done", "go ahead", "what's next", "whats next", "ok", "okay")):
            body = next_step_message(prior_action, merchant, customer)
            return {
                "action": "send",
                "body": body,
                "message": body,
                "cta": prior_action.get("cta", "Reply YES"),
                "send_as": prior_action.get("send_as", "vera"),
                "suppression_key": prior_action.get("suppression_key", f"reply:{merchant['merchant_id']}"),
                "rationale": "Merchant showed commitment, so the reply switches from qualification to execution.",
            }
    body = fallback_reply(merchant, customer)
    return {
        "action": "send",
        "body": body,
        "message": body,
        "cta": "Reply YES",
        "send_as": "vera" if not customer else customer.get("preferences", {}).get("channel", "whatsapp"),
        "suppression_key": f"reply:{merchant['merchant_id']}",
        "rationale": "Reply did not match an end-state, so the bot kept the conversation on one concrete next step.",
    }


def next_step_message(prior_action: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> str:
    city = merchant.get("identity", {}).get("city", "your city")
    if customer:
        return f"Use this exact note in {city}: {prior_action['body']} Then send only after confirming the slot or due item. Reply DONE once sent."
    return f"Proceed with this in {city}: {prior_action['body']} Keep the same single CTA and publish it now. Reply DONE once live."


def fallback_reply(merchant: dict[str, Any], customer: dict[str, Any] | None) -> str:
    owner = merchant.get("identity", {}).get("owner_first_name", "there")
    if customer:
        name = customer.get("identity", {}).get("name", "there")
        return f"{name}, I can turn this into one ready-to-send message. Reply YES if you want the final draft."
    return f"{owner}, I can turn this into one ready-to-send message. Reply YES if you want the final draft."

