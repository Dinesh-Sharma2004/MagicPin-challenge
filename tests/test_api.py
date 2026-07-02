from fastapi.testclient import TestClient

from app.api import app


client = TestClient(app)


def push_context(scope: str, context_id: str, payload: dict) -> None:
    response = client.post(
        "/v1/context",
        json={"scope": scope, "context_id": context_id, "version": 1, "payload": payload},
    )
    assert response.status_code == 200
    assert response.json()["accepted"] is True


def test_healthz_and_metadata():
    assert client.get("/v1/healthz").json() == {"status": "ok"}
    metadata = client.get("/v1/metadata").json()
    assert metadata["model"] == "deterministic-merchant-engine"


def test_tick_returns_offer_action():
    merchant = {
        "merchant_id": "m_rest_1",
        "category_slug": "restaurants",
        "identity": {"name": "Pizza Port", "city": "Delhi", "owner_first_name": "Suresh"},
        "performance": {"views": 2200, "calls": 12, "ctr": 0.02, "delta_7d": {"views_pct": 0.08}},
        "offers": [{"id": "o1", "title": "Buy 1 Pizza Get 1 Free", "status": "active"}],
        "customer_aggregate": {"total_unique_ytd": 300},
        "signals": ["trial_ending_soon"],
        "review_themes": [],
    }
    trigger = {
        "id": "trg_rest_1",
        "kind": "ipl_match_today",
        "merchant_id": merchant["merchant_id"],
        "customer_id": None,
        "payload": {"match": "DC vs MI", "city": "Delhi"},
        "urgency": 3,
        "suppression_key": "ipl:m_rest_1:2026-04-26",
    }
    push_context("merchant", merchant["merchant_id"], merchant)
    push_context("trigger", trigger["id"], trigger)

    response = client.post("/v1/tick", json={"available_triggers": [trigger["id"]], "now": "2026-07-02T00:00:00Z"})
    assert response.status_code == 200
    data = response.json()
    assert len(data["actions"]) == 1
    action = data["actions"][0]
    assert action["cta"] == "Start promotion"
    assert "Buy 1 Pizza Get 1 Free" in action["body"]
    assert action["merchant_id"] == merchant["merchant_id"]


def test_suppression_blocks_duplicate_send():
    merchant = {
        "merchant_id": "m_dent_1",
        "category_slug": "dentists",
        "identity": {"name": "Smile Clinic", "city": "Delhi", "owner_first_name": "Meera"},
        "performance": {"views": 900, "calls": 4, "ctr": 0.018, "delta_7d": {"calls_pct": -0.5}},
        "offers": [],
        "customer_aggregate": {"lapsed_180d_plus": 95},
        "signals": ["perf_dip_severe"],
        "review_themes": [],
    }
    trigger = {
        "id": "trg_dent_1",
        "kind": "renewal_due",
        "merchant_id": merchant["merchant_id"],
        "customer_id": None,
        "payload": {"days_remaining": 12, "renewal_amount": 4999},
        "urgency": 4,
        "suppression_key": "renewal:m_dent_1:2026-q2",
    }
    push_context("merchant", merchant["merchant_id"], merchant)
    push_context("trigger", trigger["id"], trigger)

    first = client.post("/v1/tick", json={"available_triggers": [trigger["id"]], "now": "2026-07-02T00:00:00Z"}).json()
    second = client.post("/v1/tick", json={"available_triggers": [trigger["id"]], "now": "2026-07-02T00:05:00Z"}).json()
    assert len(first["actions"]) == 1
    assert second["actions"] == []


def test_customer_trigger_prefers_retention():
    merchant = {
        "merchant_id": "m_gym_1",
        "category_slug": "gyms",
        "identity": {"name": "Power Gym", "city": "Bangalore", "owner_first_name": "Karthik"},
        "performance": {"views": 1400, "calls": 22, "ctr": 0.05, "delta_7d": {"views_pct": -0.3}},
        "offers": [{"id": "o1", "title": "3 FREE Trial Classes", "status": "active"}],
        "customer_aggregate": {"total_active_members": 245},
        "signals": ["seasonal_dip_apr_may"],
        "review_themes": [],
    }
    customer = {
        "customer_id": "c_gym_1",
        "merchant_id": merchant["merchant_id"],
        "identity": {"name": "Rashmi"},
        "relationship": {"visits_total": 22},
        "preferences": {"channel": "whatsapp"},
        "consent": {"scope": ["winback_offers"]},
    }
    trigger = {
        "id": "trg_gym_1",
        "kind": "customer_lapsed_hard",
        "merchant_id": merchant["merchant_id"],
        "customer_id": customer["customer_id"],
        "payload": {"days_since_last_visit": 57, "previous_focus": "weight_loss"},
        "urgency": 3,
        "suppression_key": "winback:c_gym_1",
    }
    push_context("merchant", merchant["merchant_id"], merchant)
    push_context("customer", customer["customer_id"], customer)
    push_context("trigger", trigger["id"], trigger)

    response = client.post("/v1/tick", json={"available_triggers": [trigger["id"]]})
    action = response.json()["actions"][0]
    assert action["customer_id"] == customer["customer_id"]
    assert action["cta"] == "Reply YES"
    assert "22 past visits" in action["body"]


def test_reply_modes():
    merchant = {
        "merchant_id": "m_reply_1",
        "category_slug": "pharmacies",
        "identity": {"name": "Sunrise Medicos", "city": "Lucknow", "owner_first_name": "Vikas"},
        "performance": {"views": 700, "calls": 14, "ctr": 0.04, "delta_7d": {"views_pct": 0.02}},
        "offers": [],
        "customer_aggregate": {"repeat_customer_pct": 0.45},
        "signals": [],
        "review_themes": [],
    }
    push_context("merchant", merchant["merchant_id"], merchant)
    client.post("/v1/tick", json={"available_triggers": []})

    hostile = client.post(
        "/v1/reply",
        json={"conversation_id": "conv1", "merchant_id": merchant["merchant_id"], "from_role": "merchant", "message": "Stop messaging me. This is useless spam."},
    )
    assert hostile.json()["action"] == "end"

    auto = client.post(
        "/v1/reply",
        json={"conversation_id": "conv2", "merchant_id": merchant["merchant_id"], "from_role": "merchant", "message": "Thank you for contacting us! Our team will respond shortly."},
    )
    assert auto.json()["action"] == "end"

