"""统一日志：输出时间、级别、内容，方便串起一条用例的执行过程。"""
import logging
import sys

_FORMAT = "%(asctime)s | %(levelname)-5s | %(message)s"
_DATEFMT = "%H:%M:%S"


def get_logger(name: str = "qa") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(_FORMAT, _DATEFMT))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


log = get_logger()
