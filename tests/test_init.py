import rtmp_viewbot
from rtmp_viewbot import ViewbotError, __version__


def test_version():
    assert __version__ == "0.1.0"


def test_version_is_string():
    assert isinstance(__version__, str)


def test_import_package():
    assert hasattr(rtmp_viewbot, "__version__")
    assert hasattr(rtmp_viewbot, "ViewbotError")


def test_viewbot_error_is_exception_subclass():
    assert issubclass(ViewbotError, Exception)


def test_viewbot_error_can_be_raised():
    try:
        raise ViewbotError("test error")
    except ViewbotError as exc:
        assert str(exc) == "test error"


def test_viewbot_error_caught_by_exception():
    try:
        raise ViewbotError("caught by Exception")
    except Exception as exc:
        assert isinstance(exc, ViewbotError)
