"""Loguru logging. Locally also writes timestamped files under logs/; on Lambda only stdout."""

import os
import sys

from loguru import logger

_configured = False


def get_logger(name: str):  # type: ignore[no-untyped-def]
    global _configured
    if not _configured:
        logger.remove()
        logger.add(sys.stderr, level=os.getenv("IPPT_LOG_LEVEL", "INFO"))
        if not os.getenv("AWS_LAMBDA_FUNCTION_NAME") and os.getenv("IPPT_LOG_FILE", "1") == "1":
            logger.add("logs/ippt_{time:YYYYMMDD_HHmmss}.log", level="DEBUG", rotation="10 MB")
        _configured = True
    return logger.bind(name=name)
