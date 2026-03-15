from pathlib import Path

from playwright.async_api import BrowserContext, async_playwright

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_playwright = None
_browser = None


async def get_browser_context(platform: str) -> BrowserContext:
    global _playwright, _browser

    profile_dir = Path(settings.browser_profile_root) / platform
    profile_dir.mkdir(parents=True, exist_ok=True)

    if _playwright is None:
        _playwright = await async_playwright().start()

    context = await _playwright.chromium.launch_persistent_context(
        user_data_dir=str(profile_dir),
        headless=False,
        viewport={"width": 1280, "height": 900},
        locale="en-US",
        args=[
            "--disable-blink-features=AutomationControlled",
        ],
    )

    logger.info("Launched browser context for platform=%s", platform)
    return context


async def close_all() -> None:
    global _playwright, _browser
    if _browser:
        await _browser.close()
        _browser = None
    if _playwright:
        await _playwright.stop()
        _playwright = None
