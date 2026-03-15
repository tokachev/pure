from playwright.async_api import Page

from app.domain.entities import PlatformHealth, RawProfile, RawThread, RawThreadDetail
from app.platform.tinder import selectors
from app.platform.tinder.parser import parse_message_element, parse_thread_item
from app.utils.logging import get_logger

logger = get_logger(__name__)


class TinderAdapter:
    platform_name = "tinder"

    async def healthcheck(self, page: Page) -> PlatformHealth:
        try:
            login_el = await page.query_selector(selectors.LOGIN_INDICATOR)
            is_logged_in = login_el is not None
            return PlatformHealth(
                is_logged_in=is_logged_in,
                session_valid=is_logged_in,
            )
        except Exception as e:
            return PlatformHealth(
                is_logged_in=False, session_valid=False, error=str(e)
            )

    async def list_chat_threads(self, page: Page) -> list[RawThread]:
        threads: list[RawThread] = []
        try:
            await page.wait_for_selector(
                selectors.CHAT_LIST_CONTAINER, timeout=10000
            )
            items = await page.query_selector_all(selectors.CHAT_LIST_ITEM)
            for item in items:
                thread = await parse_thread_item(item)
                if thread:
                    threads.append(thread)
        except Exception:
            logger.exception("Failed to list chat threads for Tinder")
        return threads

    async def read_thread(
        self, page: Page, external_thread_id: str
    ) -> RawThreadDetail:
        detail = RawThreadDetail(external_thread_id=external_thread_id)
        try:
            items = await page.query_selector_all(selectors.CHAT_LIST_ITEM)
            for item in items:
                tid = await item.get_attribute("data-thread-id")
                if not tid:
                    link = await item.query_selector("a")
                    if link:
                        href = await link.get_attribute("href") or ""
                        parts = href.strip("/").split("/")
                        tid = parts[-1] if parts else ""
                if tid == external_thread_id:
                    await item.click()
                    break

            await page.wait_for_selector(
                selectors.MESSAGE_LIST_CONTAINER, timeout=10000
            )
            messages = await page.query_selector_all(selectors.MESSAGE_ITEM)
            for msg_el in messages:
                is_mine = await msg_el.evaluate(
                    f'(el) => el.matches("{selectors.MESSAGE_SENDER_ME}")'
                )
                msg = await parse_message_element(msg_el, is_mine)
                if msg:
                    detail.messages.append(msg)
        except Exception:
            logger.exception(
                "Failed to read thread %s for Tinder", external_thread_id
            )
        return detail

    async def extract_profile(
        self, page: Page, external_thread_id: str
    ) -> RawProfile | None:
        try:
            name_el = await page.query_selector(selectors.PROFILE_NAME)
            age_el = await page.query_selector(selectors.PROFILE_AGE)
            bio_el = await page.query_selector(selectors.PROFILE_BIO)
            city_el = await page.query_selector(selectors.PROFILE_CITY)

            name = await name_el.inner_text() if name_el else None
            age_text = await age_el.inner_text() if age_el else None
            bio = await bio_el.inner_text() if bio_el else None
            city = await city_el.inner_text() if city_el else None

            age = None
            if age_text:
                try:
                    age = int(age_text.strip().rstrip(","))
                except ValueError:
                    pass

            return RawProfile(name=name, age=age, bio=bio, city=city)
        except Exception:
            logger.exception("Failed to extract Tinder profile")
            return None

    async def prefill_reply(
        self, page: Page, external_thread_id: str, text: str
    ) -> None:
        try:
            input_el = await page.query_selector(selectors.REPLY_INPUT)
            if input_el:
                await input_el.fill(text)
                logger.info(
                    "Prefilled reply for Tinder thread %s", external_thread_id
                )
        except Exception:
            logger.exception(
                "Failed to prefill reply for Tinder thread %s",
                external_thread_id,
            )
