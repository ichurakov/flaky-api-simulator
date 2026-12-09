import random


class SleepUtil:

    @staticmethod
    def get_random_sleep_time_in_sec(max_delay: float) -> float:
        return random.uniform(0, max_delay)
