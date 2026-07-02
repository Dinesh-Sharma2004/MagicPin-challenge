from __future__ import annotations


TRIGGER_FAMILIES = {
    "research_digest": "research",
    "cde_opportunity": "research",
    "regulation_change": "compliance",
    "supply_alert": "compliance",
    "perf_dip": "performance",
    "seasonal_perf_dip": "performance",
    "perf_spike": "performance",
    "review_theme_emerged": "review",
    "festival_upcoming": "festival",
    "ipl_match_today": "festival",
    "category_seasonal": "seasonal",
    "renewal_due": "retention",
    "winback_eligible": "retention",
    "dormant_with_vera": "retention",
    "gbp_unverified": "performance",
    "competitor_opened": "performance",
    "milestone_reached": "performance",
    "active_planning_intent": "planning",
    "curious_ask_due": "planning",
    "customer_lapsed_soft": "retention",
    "customer_lapsed_hard": "retention",
    "recall_due": "retention",
    "trial_followup": "retention",
    "wedding_package_followup": "retention",
    "appointment_tomorrow": "retention",
    "chronic_refill_due": "retention",
}


def family_for(trigger_kind: str) -> str:
    return TRIGGER_FAMILIES.get(trigger_kind, "performance")

