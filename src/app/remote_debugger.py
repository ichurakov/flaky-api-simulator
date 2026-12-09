import logging
import os

logger = logging.getLogger(__name__)


def activate_remote_debug_if_possible() -> bool:
    remote_debug = os.getenv("APP_REMOTE_DEBUG") == "1"
    if remote_debug:
        print("Remote debugging enabled")
        import pydevd_pycharm
        pydevd_pycharm.settrace(
            "host.docker.internal",
            port=12345,
            stdoutToServer=True,
            stderrToServer=True,
            suspend=False,
        )
    else:
        print("Remote debugging disabled")

    return remote_debug
