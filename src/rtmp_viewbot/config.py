from __future__ import annotations

import os
from dataclasses import dataclass

import yaml

_VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

_ENV_MAP = {
    "RTMP_VIEWBOT_STREAM_URL": "stream_url",
    "RTMP_VIEWBOT_POLL_INTERVAL": "poll_interval_sec",
    "RTMP_VIEWBOT_LOG_LEVEL": "log_level",
    "RTMP_VIEWBOT_OUTPUT_DIR": "output_dir",
}


@dataclass
class Config:
    stream_url: str
    poll_interval_sec: float = 2.0
    log_level: str = "INFO"
    output_dir: str = "./output"


def _validate(cfg: Config) -> None:
    if not cfg.stream_url:
        raise ValueError("stream_url is required")
    if cfg.poll_interval_sec <= 0:
        raise ValueError("poll_interval_sec must be positive")
    if cfg.log_level not in _VALID_LOG_LEVELS:
        raise ValueError(
            f"log_level must be one of {', '.join(sorted(_VALID_LOG_LEVELS))}"
        )


def load_config(path: str | None = None) -> Config:
    data: dict = {}

    if path is not None:
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
    else:
        default_path = os.path.join(os.getcwd(), "config.yml")
        if os.path.isfile(default_path):
            with open(default_path, encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}

    kwargs: dict = {}
    for key in ("stream_url", "poll_interval_sec", "log_level", "output_dir"):
        if key in data:
            kwargs[key] = data[key]

    for env_var, cfg_key in _ENV_MAP.items():
        val = os.environ.get(env_var)
        if val is not None:
            if cfg_key == "poll_interval_sec":
                try:
                    kwargs[cfg_key] = float(val)
                except ValueError:
                    raise ValueError(
                        f"Invalid value for {env_var}: cannot convert {val!r} to float"
                    ) from None
            else:
                kwargs[cfg_key] = val

    kwargs.setdefault("stream_url", "")
    cfg = Config(**kwargs)
    _validate(cfg)
    return cfg
