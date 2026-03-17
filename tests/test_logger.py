import logging
import logging.handlers

from rtmp_viewbot.logger import setup_logger


def test_setup_logger_returns_logger():
    logger = setup_logger("test_ret", "INFO")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_ret"


def test_setup_logger_correct_level():
    logger_debug = setup_logger("test_lvl_debug", "DEBUG")
    assert logger_debug.level == logging.DEBUG

    logger_warning = setup_logger("test_lvl_warning", "WARNING")
    assert logger_warning.level == logging.WARNING

    logger_error = setup_logger("test_lvl_error", "ERROR")
    assert logger_error.level == logging.ERROR


def test_setup_logger_has_console_handler():
    logger = setup_logger("test_console", "INFO")
    stream_handlers = [
        h
        for h in logger.handlers
        if isinstance(h, logging.StreamHandler)
        and not isinstance(h, logging.handlers.RotatingFileHandler)
    ]
    assert len(stream_handlers) >= 1


def test_setup_logger_format():
    logger = setup_logger("test_fmt", "INFO")
    stream_handler = next(
        h
        for h in logger.handlers
        if isinstance(h, logging.StreamHandler)
        and not isinstance(h, logging.handlers.RotatingFileHandler)
    )
    fmt_string = stream_handler.formatter._fmt
    assert "%(asctime)s" in fmt_string
    assert "%(levelname)s" in fmt_string
    assert "%(name)s" in fmt_string


def test_setup_logger_file_handler(tmp_path):
    log_file = str(tmp_path / "test.log")
    logger = setup_logger("test_file", "INFO", log_file=log_file)
    file_handlers = [
        h
        for h in logger.handlers
        if isinstance(h, logging.handlers.RotatingFileHandler)
    ]
    assert len(file_handlers) == 1


def test_setup_logger_no_duplicate_handlers():
    logger = setup_logger("mylogger", "INFO")
    handler_count = len(logger.handlers)
    logger2 = setup_logger("mylogger", "INFO")
    assert len(logger2.handlers) == handler_count
