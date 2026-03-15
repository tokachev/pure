from tenacity import retry, stop_after_attempt, wait_exponential


def with_retry(max_attempts: int = 3, min_wait: float = 1, max_wait: float = 30):
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=1, min=min_wait, max=max_wait),
        reraise=True,
    )
