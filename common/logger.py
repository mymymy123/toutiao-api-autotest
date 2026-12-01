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
    file_handler = logging.handlers.TimedRotatingFileHandler(
        filename=os.path.join(settings.LOG_DIR, "api_test.log"),
        when="midnight",       # 日志归档时间
        interval=1,            # 每天归档一次
        backupCount=3,         # 保留3天日志
        encoding="utf-8",      # 日志编码格式
    )

    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(_FORMAT))

    logger.addHandler(console)
    logger.addHandler(file_handler)
    logger.propagate = False
    return logger
