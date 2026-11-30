# -*- coding: utf-8 -*-
"""日志"""
import logging
import os
from logging.handlers import RotatingFileHandler

from config.settings import settings

_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)-12s | %(message)s"


def get_logger(name="autotest"):
    logger = logging.getLogger(name)
    if logger.handlers:  # 避免重复 addHandler 导致日志翻倍
        return logger

    logger.setLevel(logging.DEBUG)

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(_FORMAT))

    os.makedirs(settings.LOG_DIR, exist_ok=True)
    file_handler = RotatingFileHandler(
        filename=os.path.join(settings.LOG_DIR, "api_test.log"),
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(_FORMAT))

    logger.addHandler(console)
    logger.addHandler(file_handler)
    logger.propagate = False
    return logger
