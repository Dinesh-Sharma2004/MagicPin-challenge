from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from typing import Any


class MemoryStore:
    def __init__(self) -> None:
        self.categories: dict[str, dict[str, Any]] = {}
        self.merchants: dict[str, dict[str, Any]] = {}
        self.customers: dict[str, dict[str, Any]] = {}
        self.triggers: dict[str, dict[str, Any]] = {}
        self.suppression_hits: defaultdict[str, int] = defaultdict(int)
        self.last_actions: dict[str, dict[str, Any]] = {}

    def save_context(self, scope: str, context_id: str, payload: dict[str, Any]) -> None:
        if scope == "category":
            self.categories[context_id] = deepcopy(payload)
        elif scope == "merchant":
            self.merchants[context_id] = deepcopy(payload)
        elif scope == "customer":
            self.customers[context_id] = deepcopy(payload)
        elif scope == "trigger":
            self.triggers[context_id] = deepcopy(payload)
        else:
            raise ValueError(f"Unsupported scope: {scope}")

    def record_action(self, conversation_key: str, action: dict[str, Any]) -> None:
        self.last_actions[conversation_key] = deepcopy(action)

    def fetch_action(self, conversation_key: str) -> dict[str, Any] | None:
        action = self.last_actions.get(conversation_key)
        return deepcopy(action) if action else None


store = MemoryStore()

