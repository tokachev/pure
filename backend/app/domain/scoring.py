import math
from datetime import datetime, timezone

from app.config import settings


def compute_recency_score(last_incoming_at: datetime | None) -> float:
    if not last_incoming_at:
        return 0.0
    now = datetime.now(timezone.utc)
    hours_ago = (now - last_incoming_at).total_seconds() / 3600
    return max(0.0, min(1.0, math.exp(-0.1 * hours_ago)))


def compute_response_needed_score(
    has_direct_question: bool,
    last_sender_is_them: bool,
    message_effort: float,
) -> float:
    score = 0.0
    if last_sender_is_them:
        score += 0.4
    if has_direct_question:
        score += 0.4
    score += 0.2 * min(1.0, message_effort)
    return min(1.0, score)


def compute_engagement_score(
    avg_message_length: float,
    response_rate: float,
) -> float:
    length_score = min(1.0, avg_message_length / 100)
    return 0.5 * length_score + 0.5 * response_rate


def compute_priority_score(
    recency: float,
    response_needed: float,
    engagement: float,
    compatibility: float,
    meeting_readiness: float,
) -> float:
    return (
        settings.priority_weight_recency * recency
        + settings.priority_weight_response * response_needed
        + settings.priority_weight_engagement * engagement
        + settings.priority_weight_compatibility * compatibility
        + settings.priority_weight_meeting * meeting_readiness
    )
