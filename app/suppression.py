from __future__ import annotations

from app.store import store


def is_suppressed(key: str) -> bool:
    return store.suppression_hits[key] > 0


def mark_sent(key: str) -> None:
    store.suppression_hits[key] += 1

