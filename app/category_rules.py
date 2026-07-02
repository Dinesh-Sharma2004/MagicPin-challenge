from __future__ import annotations


CATEGORY_RULES = {
    "dentists": {
        "merchant_openers": [
            "Dr. {owner}, {signal}.",
            "Dr. {owner}, this is the sharpest move now: {signal}.",
        ],
        "customer_openers": [
            "{customer}, {signal}.",
            "{customer}, quick reminder: {signal}.",
        ],
        "cta": {
            "merchant": "Approve campaign",
            "customer": "Reply YES",
        },
        "focus_terms": {
            "offer": "your active dental offer",
            "retention": "preventive recall",
            "performance": "trust-led acquisition",
            "compliance": "compliance prep",
            "research": "clinical insight",
        },
    },
    "restaurants": {
        "merchant_openers": [
            "{owner}, {signal}.",
            "{owner}, this is your best traffic move right now: {signal}.",
        ],
        "customer_openers": [
            "{customer}, {signal}.",
            "{customer}, your usual slot is live: {signal}.",
        ],
        "cta": {
            "merchant": "Start promotion",
            "customer": "Reply YES",
        },
        "focus_terms": {
            "offer": "the live food offer",
            "retention": "repeat order recovery",
            "performance": "demand recovery",
            "festival": "occasion-led demand",
            "review": "service recovery",
        },
    },
    "salons": {
        "merchant_openers": [
            "{owner}, {signal}.",
            "{owner}, this is the one push worth making now: {signal}.",
        ],
        "customer_openers": [
            "{customer}, {signal}.",
            "{customer}, your next beauty slot is ready: {signal}.",
        ],
        "cta": {
            "merchant": "Approve campaign",
            "customer": "Reply YES",
        },
        "focus_terms": {
            "offer": "the service-led offer",
            "retention": "repeat visit recovery",
            "festival": "occasion prep",
            "performance": "appointment recovery",
            "planning": "service launch planning",
        },
    },
    "gyms": {
        "merchant_openers": [
            "{owner}, {signal}.",
            "{owner}, the cleanest next move is this: {signal}.",
        ],
        "customer_openers": [
            "{customer}, {signal}.",
            "{customer}, here is the easiest next step: {signal}.",
        ],
        "cta": {
            "merchant": "Start promotion",
            "customer": "Reply YES",
        },
        "focus_terms": {
            "offer": "trial conversion",
            "retention": "consistency recovery",
            "performance": "lead recovery",
            "planning": "program launch",
        },
    },
    "pharmacies": {
        "merchant_openers": [
            "{owner}, {signal}.",
            "{owner}, this is the highest-urgency item right now: {signal}.",
        ],
        "customer_openers": [
            "{customer}, {signal}.",
            "{customer}, refill timing matters here: {signal}.",
        ],
        "cta": {
            "merchant": "View insights",
            "customer": "Reply YES",
        },
        "focus_terms": {
            "offer": "repeat basket growth",
            "retention": "refill recovery",
            "performance": "trust and discovery",
            "compliance": "patient safety",
            "seasonal": "seasonal stocking",
        },
    },
}


def category_rule(category_slug: str) -> dict:
    return CATEGORY_RULES.get(category_slug, CATEGORY_RULES["restaurants"])

