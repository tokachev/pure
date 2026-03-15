import hashlib


def content_hash(text: str | None, sender: str, sent_at: str | None = None) -> str:
    raw = f"{sender}:{text or ''}:{sent_at or ''}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]
