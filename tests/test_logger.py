import logging
import logging.handlers
import os
import tempfile

import pytest

from rtmp_viewbot.logger import setup_logger


def _close_and_remove_handlers(logger: logging.Logger) -> None:
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)


@pytest.fixture(autouse=True)
def _cleanup_loggers():
    """Remove test loggers after each test to avoid cross-test pollution."""
    yield
    for name in list(logging.Logger.manager.loggerDict):
        if name.startswith("test_"):
            _close_and_remove_handlers(logging.getLogger(name))


class TestSetupLoggerBasic:
    def test_returns_logger_instance(self):
        logger = setup_logger("test_basic", "DEBUG")
        assert isinstance(logger, logging.Logger)

    def test_logger_has_correct_name(self):
        logger = setup_logger("test_name", "INFO")
        assert logger.name == "test_name"

    def test_logger_level_info(self):
        logger = setup_logger("test_level_info", "INFO")
        assert logger.level == logging.INFO

    def test_logger_level_debug(self):
        logger = setup_logger("test_level_debug", "DEBUG")
        assert logger.level == logging.DEBUG

    def test_logger_level_warning(self):
        logger = setup_logger("test_level_warning", "WARNING")
        assert logger.level == logging.WARNING

    def test_logger_level_error(self):
        logger = setup_logger("test_level_error", "ERROR")
        assert logger.level == logging.ERROR


class TestConsoleHandler:
    def test_has_stream_handler(self):
        logger = setup_logger("test_stream", "INFO")
        stream_handlers = [
            h for h in logger.handlers if isinstance(h, logging.StreamHandler)
            and not isinstance(h, logging.handlers.RotatingFileHandler)
        ]
        assert len(stream_handlers) == 1

    def test_stream_handler_format(self):
        expected = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        logger = setup_logger("test_format", "INFO")
        handler = logger.handlers[0]
        assert handler.formatter._fmt == expected


class TestRotatingFileHandler:
    def test_no_file_handler_without_log_file(self):
        logger = setup_logger("test_no_file", "INFO")
        file_handlers = [
            h for h in logger.handlers
            if isinstance(h, logging.handlers.RotatingFileHandler)
        ]
        assert len(file_handlers) == 0

    def test_has_file_handler_with_log_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "test.log")
            logger = setup_logger("test_with_file", "INFO", log_file=log_path)
            file_handlers = [
                h for h in logger.handlers
                if isinstance(h, logging.handlers.RotatingFileHandler)
            ]
            assert len(file_handlers) == 1
            _close_and_remove_handlers(logger)

    def test_file_handler_max_bytes(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "test.log")
            logger = setup_logger("test_max_bytes", "INFO", log_file=log_path)
            file_handler = [
                h for h in logger.handlers
                if isinstance(h, logging.handlers.RotatingFileHandler)
            ][0]
            assert file_handler.maxBytes == 5_000_000
            _close_and_remove_handlers(logger)

    def test_file_handler_backup_count(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "test.log")
            logger = setup_logger("test_backup", "INFO", log_file=log_path)
            file_handler = [
                h for h in logger.handlers
                if isinstance(h, logging.handlers.RotatingFileHandler)
            ][0]
            assert file_handler.backupCount == 3
            _close_and_remove_handlers(logger)

    def test_file_handler_format(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "test.log")
            logger = setup_logger("test_file_fmt", "INFO", log_file=log_path)
            file_handler = [
                h for h in logger.handlers
                if isinstance(h, logging.handlers.RotatingFileHandler)
            ][0]
            expected = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
            assert file_handler.formatter._fmt == expected
            _close_and_remove_handlers(logger)

    def test_writes_to_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "test.log")
            logger = setup_logger("test_write_file", "INFO", log_file=log_path)
            logger.info("hello file")
            for h in logger.handlers:
                h.flush()
            with open(log_path) as f:
                contents = f.read()
            assert "hello file" in contents
            _close_and_remove_handlers(logger)


class TestDuplicateHandlerPrevention:
    def test_no_duplicate_handlers(self):
        logger1 = setup_logger("test_dup", "INFO")
        handler_count = len(logger1.handlers)
        logger2 = setup_logger("test_dup", "INFO")
        assert len(logger2.handlers) == handler_count
        assert logger1 is logger2

    def test_no_duplicate_handlers_with_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "test.log")
            logger1 = setup_logger("test_dup_file", "INFO", log_file=log_path)
            handler_count = len(logger1.handlers)
            logger2 = setup_logger("test_dup_file", "INFO", log_file=log_path)
            assert len(logger2.handlers) == handler_count
            _close_and_remove_handlers(logger1)
