from __future__ import annotations


AUTO_REPLY_MARKERS = (
    "thank you for contacting us",
    "respond shortly",
    "our team will respond",
    "we will get back",
    "auto reply",
)
HOSTILE_MARKERS = ("stop messaging", "useless spam", "don't message", "do not message", "spam")
COMMITMENT_MARKERS = ("ok lets do it", "okay lets do it", "what's next", "whats next", "go ahead", "yes", "done")


def detect_reply_mode(message: str) -> str:
    lowered = " ".join(message.lower().split())
    if any(marker in lowered for marker in AUTO_REPLY_MARKERS):
        return "auto_reply"
    if any(marker in lowered for marker in HOSTILE_MARKERS):
        return "hostile"
    if any(marker in lowered for marker in COMMITMENT_MARKERS):
        return "commitment"
    return "conversation"

