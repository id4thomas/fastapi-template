import json
import logging
from datetime import datetime
from typing import Any, Literal

from config import get_settings


CONSOLE_LOG_FORMAT = "%(asctime)s - %(levelname)s - [%(pathname)s:%(lineno)s - %(funcName)s] - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# LogRecord 기본 속성들. 이 외의 속성은 logger.xxx(..., extra={...}) 로 들어온 필드로 간주한다.
_RESERVED_ATTRS = set(vars(logging.LogRecord("", 0, "", 0, "", None, None))) | {"message", "asctime", "taskName"}


def _get_extra(record: logging.LogRecord) -> dict[str, Any]:
    return {k: v for k, v in record.__dict__.items() if k not in _RESERVED_ATTRS and not k.startswith("_")}


class ConsoleFormatter(logging.Formatter):
    _COLORS = {
        "DEBUG": "\033[36m",  # CYAN
        "INFO": "\033[32m",  # GREEN
        "WARNING": "\033[33m",  # YELLOW
        "ERROR": "\033[31m",  # RED
        "CRITICAL": "\033[1;31m",  # BOLD RED
    }
    _RESET = "\033[0m"

    def __init__(self, datefmt: str | None = None):
        super().__init__(fmt=CONSOLE_LOG_FORMAT, datefmt=datefmt)

    def formatMessage(self, record: logging.LogRecord) -> str:
        color = self._COLORS.get(record.levelname, self._RESET)
        message = record.message
        extra = _get_extra(record)
        if extra:
            message += " | " + " ".join(f"{k}={v}" for k, v in extra.items())
        values = {**record.__dict__, "levelname": f"{color}{record.levelname}{self._RESET}"}
        values["message"] = f"{color}{message}{self._RESET}"
        return self._style._fmt % values


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "timestamp": datetime.fromtimestamp(record.created).astimezone().isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "name": record.name,
            "module": record.module,
            "functionName": record.funcName,
            "lineNo": record.lineno,
            "data": record.getMessage(),
        }
        # extra={...} 로 넘긴 필드는 top-level 로 병합 (필드 단위 검색 가능)
        log_record.update(_get_extra(record))
        if record.exc_info:
            log_record["exc_type"] = record.exc_info[0].__name__
            log_record["traceback"] = self.formatException(record.exc_info)
        return json.dumps(log_record, ensure_ascii=False, default=str)


def get_logger(
    name: str,
    log_level: Literal["debug", "info", "warning", "error", "critical"] | None = None,
    format: Literal["console", "json"] | None = None,
) -> logging.Logger:
    settings = get_settings()
    log_level = log_level or settings.logging.log_level
    format = format or settings.logging.format
    formatter = JsonFormatter() if format == "json" else ConsoleFormatter(datefmt=DATE_FORMAT)

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    if not logger.handlers:  # 같은 name 으로 여러 번 호출돼도 handler 중복 추가 방지
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.propagate = False
    return logger
