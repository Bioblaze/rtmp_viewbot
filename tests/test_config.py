import pytest

from rtmp_viewbot.config import Config, load_config


def _write_yaml(tmp_path, content: str) -> str:
    cfg_file = tmp_path / "config.yml"
    cfg_file.write_text(content, encoding="utf-8")
    return str(cfg_file)


def test_load_config_valid_yaml(tmp_path):
    path = _write_yaml(
        tmp_path,
        "stream_url: rtmp://example.com/live\n"
        "poll_interval_sec: 5.0\n"
        "log_level: DEBUG\n"
        "output_dir: /tmp/out\n",
    )
    cfg = load_config(path)
    assert isinstance(cfg, Config)
    assert cfg.stream_url == "rtmp://example.com/live"
    assert cfg.poll_interval_sec == 5.0
    assert cfg.log_level == "DEBUG"
    assert cfg.output_dir == "/tmp/out"


def test_load_config_defaults(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("RTMP_VIEWBOT_STREAM_URL", raising=False)
    with pytest.raises(ValueError, match="stream_url"):
        load_config()


def test_load_config_env_overrides(tmp_path, monkeypatch):
    path = _write_yaml(
        tmp_path,
        "stream_url: rtmp://yaml.example.com/live\n"
        "poll_interval_sec: 5.0\n"
        "log_level: DEBUG\n"
        "output_dir: /yaml/out\n",
    )
    monkeypatch.setenv("RTMP_VIEWBOT_STREAM_URL", "rtmp://env.example.com/live")
    monkeypatch.setenv("RTMP_VIEWBOT_POLL_INTERVAL", "10.0")
    monkeypatch.setenv("RTMP_VIEWBOT_LOG_LEVEL", "WARNING")

    cfg = load_config(path)
    assert cfg.stream_url == "rtmp://env.example.com/live"
    assert cfg.poll_interval_sec == 10.0
    assert cfg.log_level == "WARNING"


def test_load_config_missing_stream_url(tmp_path, monkeypatch):
    path = _write_yaml(
        tmp_path,
        "poll_interval_sec: 2.0\nlog_level: INFO\n",
    )
    monkeypatch.delenv("RTMP_VIEWBOT_STREAM_URL", raising=False)
    with pytest.raises(ValueError, match="stream_url"):
        load_config(path)


def test_load_config_invalid_poll_interval(tmp_path):
    path = _write_yaml(
        tmp_path,
        "stream_url: rtmp://example.com/live\npoll_interval_sec: -1\n",
    )
    with pytest.raises(ValueError):
        load_config(path)


def test_load_config_invalid_log_level(tmp_path):
    path = _write_yaml(
        tmp_path,
        "stream_url: rtmp://example.com/live\nlog_level: TRACE\n",
    )
    with pytest.raises(ValueError):
        load_config(path)


def test_load_config_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path/config.yml")


def test_load_config_empty_yaml(tmp_path):
    path = _write_yaml(tmp_path, "")
    with pytest.raises(ValueError, match="stream_url"):
        load_config(path)


def test_load_config_env_only(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("RTMP_VIEWBOT_STREAM_URL", "rtmp://env-only.example.com/live")
    monkeypatch.setenv("RTMP_VIEWBOT_POLL_INTERVAL", "3.5")
    monkeypatch.setenv("RTMP_VIEWBOT_LOG_LEVEL", "ERROR")
    monkeypatch.setenv("RTMP_VIEWBOT_OUTPUT_DIR", "/env/out")
    cfg = load_config()
    assert cfg.stream_url == "rtmp://env-only.example.com/live"
    assert cfg.poll_interval_sec == 3.5
    assert cfg.log_level == "ERROR"
    assert cfg.output_dir == "/env/out"


def test_load_config_default_yml_in_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("RTMP_VIEWBOT_STREAM_URL", raising=False)
    (tmp_path / "config.yml").write_text(
        "stream_url: rtmp://cwd.example.com/live\n", encoding="utf-8"
    )
    cfg = load_config()
    assert cfg.stream_url == "rtmp://cwd.example.com/live"
    assert cfg.poll_interval_sec == 2.0
    assert cfg.log_level == "INFO"
    assert cfg.output_dir == "./output"


def test_load_config_invalid_poll_interval_env(tmp_path, monkeypatch):
    path = _write_yaml(tmp_path, "stream_url: rtmp://example.com/live\n")
    monkeypatch.setenv("RTMP_VIEWBOT_POLL_INTERVAL", "not_a_number")
    with pytest.raises(ValueError, match="cannot convert"):
        load_config(path)


def test_load_config_zero_poll_interval(tmp_path):
    path = _write_yaml(
        tmp_path, "stream_url: rtmp://example.com/live\npoll_interval_sec: 0\n"
    )
    with pytest.raises(ValueError):
        load_config(path)


def test_config_dataclass_no_default_stream_url():
    with pytest.raises(TypeError):
        Config()  # type: ignore[call-arg]
