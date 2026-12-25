import gc
import time
import asyncio
from typing import Any, Dict

from gsuid_core.logger import logger

FIRST_DELAY = 180
FREEZE_GAP = 1800
SLOW_SECONDS = 0.1

_begin = 0.0
_slow = True


def _watch(phase: str, info: Dict[str, Any]) -> None:
    global _begin, _slow
    if info["generation"] != 2:
        return
    if phase == "start":
        _begin = time.perf_counter()
    elif time.perf_counter() - _begin > SLOW_SECONDS:
        _slow = True


async def freeze_loop() -> None:
    global _slow
    gc.callbacks.append(_watch)
    await asyncio.sleep(FIRST_DELAY)
    while True:
        if _slow:
            begin = time.perf_counter()
            gc.unfreeze()
            gc.collect()
            gc.freeze()
            _slow = False
            logger.info(f"[GC] 已冻结 {gc.get_freeze_count()} 个对象, 用时 {time.perf_counter() - begin:.2f}s")
        await asyncio.sleep(FREEZE_GAP)
