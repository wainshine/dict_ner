import os
from core.types import SegType

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DICT_DIR = os.path.join(BASE_DIR, "dicts")

VERSION = "v1.5.0"


def _system_version() -> str:
    """代码版本唯一源 = 根 ``VERSION``（``X.Y.Z``，不带 ``v``）。

    运行时统一补 ``v`` 前缀后对外（CLI ``info`` / ``/health`` / ``app.version``）。
    文件缺失或为空时 fail-fast：不允许再用硬编码副本兜底，否则"唯一源"失效。
    """
    path = os.path.join(BASE_DIR, "VERSION")
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read().strip()
    except OSError as exc:
        raise RuntimeError(f"代码版本唯一源不可读：{path}（{exc}）") from exc
    if not raw:
        raise RuntimeError(f"代码版本唯一源为空：{path}")
    return raw if raw.startswith("v") else f"v{raw}"


SYSTEM_VERSION = _system_version()
NUM_CHUNKS = 16

ADDR_TYPES = {
    SegType.PROVINCE, SegType.CITY, SegType.DISTRICT,
    SegType.TOWN, SegType.VILLAGE, SegType.COMMUNITY, SegType.ROAD,
}
