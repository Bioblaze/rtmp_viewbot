import pytest
import yaml

from rtmp_viewbot.config import Config, load_config


def _write_yaml(tmp_path, data: dict) -> str:
    cfg_file = tmp_path / "config.yml"
    cfg_file.write_text(yaml.dump(data), encoding="utf-8")
    return str(cfg_file)


def test_load_config_valid_yaml(tmp_path):
    path = _write_yaml(tmp_path, {
        "stream_url": "rtmp://example.com/live",
        "poll_interval_sec": 5.0,
        "log_level": "DEBUG",
        "output_dir": "/tmp/out",
    })
    cfg = load_config(path)
    assert isinstance(cfg, Config)
    assert cfg.stream_url == "rtmp://example.com/live"
    assert cfg.poll_interval_sec == 5.0
    assert cfg.log_level == "DEBUG"
    assert cfg.output_dir == "/tmp/out"


def test_load_config_defaults(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("RTMP_VIEWBOT_STREAM_URL", raising=False)
    monkeypatch.delenv("RTMP_VIEWBOT_POLL_INTERVAL", raising=False)
    monkeypatch.delenv("RTMP_VIEWBOT_LOG_LEVEL", raising=False)
    monkeypatch.delenv("RTMP_VIEWBOT_OUTPUT_DIR", raising=False)
    with pytest.raises(ValueError):
        load_config()


def test_load_config_env_overrides(tmp_path, monkeypatch):
    path = _write_yaml(tmp_path, {
        "stream_url": "rtmp://yaml.example.com/live",
        "poll_interval_sec": 5.0,
        "log_level": "DEBUG",
        "output_dir": "/yaml/out",
    })
    monkeypatch.setenv("RTMP_VIEWBOT_STREAM_URL", "rtmp://env.example.com/live")
    monkeypatch.setenv("RTMP_VIEWBOT_POLL_INTERVAL", "10.0")
    monkeypatch.setenv("RTMP_VIEWBOT_LOG_LEVEL", "WARNING")

    cfg = load_config(path)
    assert cfg.stream_url == "rtmp://env.example.com/live"
    assert cfg.poll_interval_sec == 10.0
    assert cfg.log_level == "WARNING"


def test_load_config_missing_stream_url(tmp_path, monkeypatch):
    path = _write_yaml(tmp_path, {
        "poll_interval_sec": 2.0,
        "log_level": "INFO",
    })
    monkeypatch.delenv("RTMP_VIEWBOT_STREAM_URL", raising=False)
    with pytest.raises(ValueError, match="stream_url"):
        load_config(path)


def test_load_config_invalid_poll_interval(tmp_path):
    path = _write_yaml(tmp_path, {
        "stream_url": "rtmp://example.com/live",
        "poll_interval_sec": -1,
    })
    with pytest.raises(ValueError):
        load_config(path)


def test_load_config_invalid_log_level(tmp_path):
    path = _write_yaml(tmp_path, {
        "stream_url": "rtmp://example.com/live",
        "log_level": "TRACE",
    })
    with pytest.raises(ValueError):
        load_config(path)


def test_load_config_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path/config.yml")
