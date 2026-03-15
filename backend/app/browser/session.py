from playwright.async_api import BrowserContext, Page

from app.browser.playwright_factory import get_browser_context
from app.utils.logging import get_logger

logger = get_logger(__name__)

PLATFORM_URLS = {
    "pure": "https://pure.app/",
    "tinder": "https://tinder.com/app/recs",
}

_contexts: dict[str, BrowserContext] = {}
_pages: dict[str, Page] = {}


async def get_page(platform: str) -> Page:
    if platform in _pages:
        page = _pages[platform]
        if not page.is_closed():
            return page

    context = await get_browser_context(platform)
    _contexts[platform] = context

    pages = context.pages
    page = pages[0] if pages else await context.new_page()

    url = PLATFORM_URLS.get(platform, "")
    current_url = page.url
    if url and not current_url.startswith(url.rstrip("/")):
        await page.goto(url, wait_until="domcontentloaded")

    _pages[platform] = page
    return page


async def close_session(platform: str) -> None:
    if platform in _contexts:
        await _contexts[platform].close()
        del _contexts[platform]
    _pages.pop(platform, None)


async def close_all_sessions() -> None:
    for platform in list(_contexts.keys()):
        await close_session(platform)
