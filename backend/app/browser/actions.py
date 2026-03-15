from pathlib import Path
from datetime import datetime, timezone

from playwright.async_api import Page

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def take_screenshot(page: Page, platform: str, label: str = "") -> str:
    artifact_dir = Path(settings.artifact_root) / "screenshots"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{platform}_{label}_{ts}.png" if label else f"{platform}_{ts}.png"
    path = artifact_dir / filename

    await page.screenshot(path=str(path), full_page=True)
    logger.info("Screenshot saved: %s", path)
    return str(path)


async def save_html_snapshot(page: Page, platform: str, label: str = "") -> str:
    artifact_dir = Path(settings.artifact_root) / "html_snapshots"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{platform}_{label}_{ts}.html" if label else f"{platform}_{ts}.html"
    path = artifact_dir / filename

    content = await page.content()
    path.write_text(content, encoding="utf-8")
    logger.info("HTML snapshot saved: %s", path)
    return str(path)
