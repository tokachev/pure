from app.platform.base import PlatformAdapter
from app.platform.pure.adapter import PureAdapter
from app.platform.tinder.adapter import TinderAdapter

_adapters: dict[str, PlatformAdapter] = {
    "pure": PureAdapter(),
    "tinder": TinderAdapter(),
}


def get_adapter(platform: str) -> PlatformAdapter:
    adapter = _adapters.get(platform)
    if not adapter:
        raise ValueError(f"Unknown platform: {platform}")
    return adapter


def list_platforms() -> list[str]:
    return list(_adapters.keys())
