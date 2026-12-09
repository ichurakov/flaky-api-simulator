import asyncio

from app.util.sleep_util import SleepUtil


class RandomDelayService:

    def __init__(self, max_delay_sec: float):
        self._max_delay_sec = max_delay_sec

    async def do_random_delay(self) -> None:
        delay = SleepUtil.get_random_sleep_time_in_sec(self._max_delay_sec)
        await asyncio.sleep(delay)
