from __future__ import annotations

from typing import Any

from app.models import Opportunity
from app.trigger_rules import family_for


def choose_opportunity(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    family = family_for(trigger.get("kind", ""))
    scores = [
        score_offer(trigger_id, trigger, merchant, customer),
        score_retention(trigger_id, trigger, merchant, customer),
        score_performance(trigger_id, trigger, merchant, customer),
        score_research(trigger_id, trigger, merchant, customer),
        score_review(trigger_id, trigger, merchant, customer),
        score_planning(trigger_id, trigger, merchant, customer),
        score_compliance(trigger_id, trigger, merchant, customer),
        score_festival(trigger_id, trigger, merchant, customer),
    ]
    candidates = [item for item in scores if item and item.score > 0]
    if not candidates:
        return None
    return sorted(
        candidates,
        key=lambda item: (
            -item.score,
            0 if item.kind == family else 1,
            item.trigger_kind,
            item.merchant_id,
        ),
    )[0]


def score_offer(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    offers = [offer for offer in merchant.get("offers", []) if offer.get("status") == "active"]
    if not offers:
        return None
    perf = merchant.get("performance", {})
    trigger_kind = trigger.get("kind", "")
    score = 34.0 + min(len(offers), 3) * 5
    if trigger_kind in {"ipl_match_today", "festival_upcoming", "active_planning_intent", "perf_dip"}:
        score += 14
    if perf.get("views", 0) >= 1500 and perf.get("ctr", 0) < 0.03:
        score += 10
    if customer:
        score += 6
    lead_offer = sorted(offers, key=lambda item: item.get("title", ""))[0]
    return Opportunity(
        kind="offer",
        score=score,
        merchant_id=merchant["merchant_id"],
        customer_id=customer.get("customer_id") if customer else None,
        trigger_id=trigger_id,
        trigger_kind=trigger_kind,
        suppression_key=trigger.get("suppression_key", f"offer:{merchant['merchant_id']}"),
        reason="active offer is the strongest usable lever",
        facts={"offer": lead_offer, "performance": perf, "trigger": trigger.get("payload", {})},
    )


def score_retention(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    trigger_kind = trigger.get("kind", "")
    customer_aggregate = merchant.get("customer_aggregate", {})
    score = 0.0
    if customer and trigger_kind in {"recall_due", "trial_followup", "customer_lapsed_soft", "customer_lapsed_hard", "wedding_package_followup", "appointment_tomorrow", "chronic_refill_due"}:
        score = 60.0
    elif trigger_kind in {"renewal_due", "winback_eligible", "dormant_with_vera"}:
        score = 48.0
    elif customer_aggregate.get("lapsed_180d_plus") or customer_aggregate.get("lapsed_90d_plus"):
        score = 32.0
    if not score:
        return None
    score += min(int(trigger.get("urgency", 0)), 5) * 3
    return Opportunity(
        kind="retention",
        score=score,
        merchant_id=merchant["merchant_id"],
        customer_id=customer.get("customer_id") if customer else None,
        trigger_id=trigger_id,
        trigger_kind=trigger_kind,
        suppression_key=trigger.get("suppression_key", f"retention:{merchant['merchant_id']}"),
        reason="customer retention or reactivation is the top reason",
        facts={"trigger": trigger.get("payload", {}), "customer": customer, "customer_aggregate": customer_aggregate},
    )


def score_performance(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    trigger_kind = trigger.get("kind", "")
    perf = merchant.get("performance", {})
    signals = merchant.get("signals", [])
    score = 0.0
    if trigger_kind in {"perf_dip", "seasonal_perf_dip", "gbp_unverified", "competitor_opened", "milestone_reached", "perf_spike"}:
        score = 52.0
    elif perf.get("delta_7d", {}).get("views_pct", 0) < -0.1 or "perf_dip_severe" in signals:
        score = 38.0
    if not score:
        return None
    score += min(int(trigger.get("urgency", 0)), 5) * 2
    return Opportunity(
        kind="performance",
        score=score,
        merchant_id=merchant["merchant_id"],
        customer_id=None,
        trigger_id=trigger_id,
        trigger_kind=trigger_kind,
        suppression_key=trigger.get("suppression_key", f"performance:{merchant['merchant_id']}"),
        reason="merchant performance signal is strongest",
        facts={"performance": perf, "trigger": trigger.get("payload", {}), "signals": signals},
    )


def score_research(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    trigger_kind = trigger.get("kind", "")
    if trigger_kind not in {"research_digest", "cde_opportunity"}:
        return None
    return Opportunity(
        kind="research",
        score=43.0 + min(int(trigger.get("urgency", 0)), 5),
        merchant_id=merchant["merchant_id"],
        customer_id=None,
        trigger_id=trigger_id,
        trigger_kind=trigger_kind,
        suppression_key=trigger.get("suppression_key", f"research:{merchant['merchant_id']}"),
        reason="research or education insight is timely",
        facts={"trigger": trigger.get("payload", {}), "signals": merchant.get("signals", [])},
    )


def score_review(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    if trigger.get("kind") != "review_theme_emerged":
        return None
    return Opportunity(
        kind="review",
        score=51.0,
        merchant_id=merchant["merchant_id"],
        customer_id=None,
        trigger_id=trigger_id,
        trigger_kind=trigger["kind"],
        suppression_key=trigger.get("suppression_key", f"review:{merchant['merchant_id']}"),
        reason="review trend is actionable now",
        facts={"trigger": trigger.get("payload", {}), "reviews": merchant.get("review_themes", [])},
    )


def score_planning(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    if trigger.get("kind") not in {"active_planning_intent", "curious_ask_due"}:
        return None
    return Opportunity(
        kind="planning",
        score=57.0,
        merchant_id=merchant["merchant_id"],
        customer_id=None,
        trigger_id=trigger_id,
        trigger_kind=trigger["kind"],
        suppression_key=trigger.get("suppression_key", f"planning:{merchant['merchant_id']}"),
        reason="merchant asked for help and intent is hot",
        facts={"trigger": trigger.get("payload", {}), "history": merchant.get("conversation_history", [])},
    )


def score_compliance(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    if trigger.get("kind") not in {"regulation_change", "supply_alert"}:
        return None
    return Opportunity(
        kind="compliance",
        score=65.0,
        merchant_id=merchant["merchant_id"],
        customer_id=None,
        trigger_id=trigger_id,
        trigger_kind=trigger["kind"],
        suppression_key=trigger.get("suppression_key", f"compliance:{merchant['merchant_id']}"),
        reason="compliance or patient-safety item outranks growth",
        facts={"trigger": trigger.get("payload", {}), "signals": merchant.get("signals", [])},
    )


def score_festival(trigger_id: str, trigger: dict[str, Any], merchant: dict[str, Any], customer: dict[str, Any] | None) -> Opportunity | None:
    if trigger.get("kind") not in {"festival_upcoming", "ipl_match_today", "category_seasonal"}:
        return None
    return Opportunity(
        kind="festival",
        score=45.0 + min(int(trigger.get("urgency", 0)), 5) * 2,
        merchant_id=merchant["merchant_id"],
        customer_id=None,
        trigger_id=trigger_id,
        trigger_kind=trigger["kind"],
        suppression_key=trigger.get("suppression_key", f"festival:{merchant['merchant_id']}"),
        reason="timing window makes this relevant now",
        facts={"trigger": trigger.get("payload", {}), "offers": merchant.get("offers", [])},
    )

