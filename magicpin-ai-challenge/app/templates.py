from __future__ import annotations

from typing import Any

from app.category_rules import category_rule
from app.models import Action, Opportunity


def render_action(opportunity: Opportunity, merchant: dict[str, Any], customer: dict[str, Any] | None) -> Action:
    category = merchant.get("category_slug", "restaurants")
    rules = category_rule(category)
    target = "customer" if customer else "merchant"
    opener = rules[f"{target}_openers"][0 if opportunity.kind in {"compliance", "planning"} else 1 % len(rules[f"{target}_openers"])]
    signal = lead_signal(opportunity, merchant, customer)
    owner = merchant.get("identity", {}).get("owner_first_name", merchant.get("identity", {}).get("name", "there"))
    customer_name = (customer or {}).get("identity", {}).get("name", "there")
    first_line = opener.format(owner=owner, customer=customer_name, signal=signal)
    body = fill_body(opportunity, merchant, customer, rules)
    cta = rules["cta"][target]
    send_as = send_channel(customer)
    rationale = fill_rationale(opportunity, merchant, customer)
    return Action(
        merchant_id=opportunity.merchant_id,
        customer_id=opportunity.customer_id,
        trigger_id=opportunity.trigger_id,
        body=f"{first_line} {body}".strip(),
        cta=cta,
        send_as=send_as,
        suppression_key=opportunity.suppression_key,
        rationale=rationale,
    )


def lead_signal(opportunity: Opportunity, merchant: dict[str, Any], customer: dict[str, Any] | None) -> str:
    perf = merchant.get("performance", {})
    payload = opportunity.facts.get("trigger", {})
    if opportunity.kind == "compliance":
        if "molecule" in payload:
            return f"{payload['molecule']} has an active recall alert"
        return f"the compliance deadline is {payload.get('deadline_iso', 'near')}"
    if opportunity.kind == "planning":
        return payload.get("merchant_last_message", "you already opened this planning thread")
    if opportunity.kind == "review":
        return f"{payload.get('occurrences_30d', 0)} recent reviews mention {payload.get('theme', 'a service issue')}"
    if opportunity.kind == "research":
        return f"{payload.get('top_item_id', 'the latest category insight')} is relevant to your current cohort"
    if opportunity.kind == "festival":
        if "match" in payload:
            return f"{payload['match']} is on tonight in {payload.get('city', merchant.get('identity', {}).get('city', 'your city'))}"
        return f"{payload.get('festival', payload.get('season', 'the seasonal window'))} is approaching"
    if opportunity.kind == "retention":
        if customer:
            return customer.get("relationship", {}).get("visits_total", 0) and f"your last relevant touchpoint is already due"
        return f"{merchant.get('customer_aggregate', {}).get('lapsed_180d_plus', merchant.get('customer_aggregate', {}).get('lapsed_90d_plus', 0))} customers are at risk of dropping out"
    if opportunity.kind == "offer":
        offer = opportunity.facts["offer"]
        return f"{offer.get('title', 'your active offer')} is live while CTR is {fmt_pct(perf.get('ctr'))}"
    return f"{perf.get('views', 0)} views and {perf.get('calls', 0)} calls are the clearest merchant signal"


def fill_body(opportunity: Opportunity, merchant: dict[str, Any], customer: dict[str, Any] | None, rules: dict[str, Any]) -> str:
    city = merchant.get("identity", {}).get("city", "")
    category_focus = rules["focus_terms"].get(opportunity.kind, "the strongest next move")
    payload = opportunity.facts.get("trigger", {})
    perf = merchant.get("performance", {})
    if opportunity.kind == "offer":
        offer = opportunity.facts["offer"]
        return f"Push {offer.get('title')} first; {perf.get('views', 0)} views with {perf.get('calls', 0)} calls says {category_focus} is still underused in {city}."
    if opportunity.kind == "retention":
        if customer:
            visits = customer.get("relationship", {}).get("visits_total", 0)
            return f"Use one specific reminder tied to {visits} past visits and the due item in the trigger, then stop at one ask."
        return f"Use a short winback around {category_focus} before spending on fresh reach."
    if opportunity.kind == "performance":
        metric = payload.get("metric", "visibility")
        delta = payload.get("delta_pct", perf.get("delta_7d", {}).get("views_pct"))
        return f"{metric} moved {fmt_pct(delta)} in the current window, so the message should fix discovery before anything else."
    if opportunity.kind == "research":
        return f"Frame it as a practical takeaway, not a lecture, and tie it back to {category_focus}."
    if opportunity.kind == "review":
        quote = payload.get("common_quote")
        quote_part = f' Quote to anchor on: "{quote}".' if quote else ""
        return f"Acknowledge the exact issue and suggest one repair message for the next 7 days.{quote_part}"
    if opportunity.kind == "planning":
        topic = payload.get("intent_topic", "the active plan")
        return f"Answer the planning ask directly for {topic} and move them to execution, not another qualifying loop."
    if opportunity.kind == "compliance":
        if "affected_batches" in payload:
            return f"List the affected batches and recommend a patient-safe next step before any growth message."
        return f"Tell them what needs audit action before {payload.get('deadline_iso', 'the deadline')}."
    if opportunity.kind == "festival":
        return f"Use the timing window in {city} and keep the message anchored to one concrete promotion."
    return f"Keep the note specific to {category_focus}."


def fill_rationale(opportunity: Opportunity, merchant: dict[str, Any], customer: dict[str, Any] | None) -> str:
    payload = opportunity.facts.get("trigger", {})
    perf = merchant.get("performance", {})
    if opportunity.kind == "compliance":
        return f"Trigger {opportunity.trigger_kind} has the highest priority because patient safety or compliance outranks growth. Merchant is {merchant['merchant_id']} and trigger facts are {safe_json_bits(payload)}."
    if opportunity.kind == "planning":
        return f"Merchant signaled active intent in recent conversation, so planning support outranks generic marketing. Trigger facts are {safe_json_bits(payload)}."
    if opportunity.kind == "retention":
        if customer:
            return f"Customer context exists and trigger {opportunity.trigger_kind} points to a due or lapsed journey, so retention beats broad merchant messaging. Trigger facts are {safe_json_bits(payload)}."
        return f"Merchant aggregate retention signal is stronger than acquisition right now. Trigger facts are {safe_json_bits(payload)}."
    if opportunity.kind == "offer":
        return f"Merchant has an active offer and current performance leaves conversion room. Views={perf.get('views')}, calls={perf.get('calls')}, ctr={perf.get('ctr')}."
    return f"Trigger {opportunity.trigger_kind} won because it is the most time-sensitive merchant signal. Trigger facts are {safe_json_bits(payload)}."


def send_channel(customer: dict[str, Any] | None) -> str:
    if not customer:
        return "vera"
    return customer.get("preferences", {}).get("channel", "whatsapp")


def safe_json_bits(payload: dict[str, Any]) -> str:
    keys = sorted(payload)[:3]
    parts = [f"{key}={payload[key]}" for key in keys]
    return ", ".join(parts)


def fmt_pct(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, (int, float)) and -1 <= value <= 1:
        return f"{value * 100:.0f}%"
    return f"{value}%"

