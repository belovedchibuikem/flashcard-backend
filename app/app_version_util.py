"""Parse `X-App-Version` headers (e.g. 1.0.0 or 1.0.0+1)."""

from typing import Optional, Tuple


def parse_app_version(value: Optional[str]) -> Tuple[int, int, int]:
    if not value:
        return (0, 0, 0)
    core = value.strip().split("+", 1)[0]
    parts = core.split(".")
    nums = []
    for p in parts[:3]:
        try:
            nums.append(int(p))
        except ValueError:
            nums.append(0)
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


def version_at_least(client: Optional[str], minimum: str) -> bool:
    return parse_app_version(client) >= parse_app_version(minimum)