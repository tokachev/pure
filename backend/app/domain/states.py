from enum import StrEnum


class ChatState(StrEnum):
    NEW_MATCH = "new_match"
    AWAITING_MY_REPLY = "awaiting_my_reply"
    AWAITING_THEIR_REPLY = "awaiting_their_reply"
    NEED_HUMAN = "need_human"
    DRAFT_READY = "draft_ready"
    STALE = "stale"
    LOW_PRIORITY = "low_priority"
    ARCHIVED = "archived"
    IGNORED = "ignored"
    MEETING_DISCUSSION = "meeting_discussion"
    UNSAFE_TOPIC = "unsafe_topic"


class ChatEvent(StrEnum):
    INCOMING_MESSAGE = "incoming_message"
    OUTGOING_MESSAGE_DETECTED = "outgoing_message_detected"
    NEW_MATCH_DETECTED = "new_match_detected"
    MANUAL_IGNORE = "manual_ignore"
    MANUAL_SNOOZE = "manual_snooze"
    DRAFT_GENERATED = "draft_generated"
    MEETING_KEYWORDS_DETECTED = "meeting_keywords_detected"
    HUMAN_REVIEW_REQUIRED = "human_review_required"
    TIMEOUT_ELAPSED = "timeout_elapsed"


class DraftStatus(StrEnum):
    READY = "ready"
    USED = "used"
    DISMISSED = "dismissed"
    EXPIRED = "expired"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class NotificationStatus(StrEnum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class SessionStatus(StrEnum):
    UNKNOWN = "unknown"
    ACTIVE = "active"
    EXPIRED = "expired"
    ERROR = "error"
