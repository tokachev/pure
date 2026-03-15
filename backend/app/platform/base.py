from typing import Protocol

from playwright.async_api import Page

from app.domain.entities import PlatformHealth, RawProfile, RawThread, RawThreadDetail


class PlatformAdapter(Protocol):
    platform_name: str

    async def healthcheck(self, page: Page) -> PlatformHealth: ...

    async def list_chat_threads(self, page: Page) -> list[RawThread]: ...

    async def read_thread(
        self, page: Page, external_thread_id: str
    ) -> RawThreadDetail: ...

    async def extract_profile(
        self, page: Page, external_thread_id: str
    ) -> RawProfile | None: ...

    async def prefill_reply(
        self, page: Page, external_thread_id: str, text: str
    ) -> None: ...
