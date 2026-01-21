"""설정 관리 모듈"""

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


def _default_log_path() -> str:
    """기본 로그 경로 반환"""
    return str(Path.home() / ".nul_remover" / "logs" / "nul_remover.log")


@dataclass
class Config:
    """앱 설정"""

    watch_folders: list[str] = field(default_factory=list)
    exclude_folders: list[str] = field(default_factory=list)
    interval_minutes: int = 5
    auto_start: bool = False
    show_notification: bool = True
    log_path: str = field(default_factory=_default_log_path)

    def to_dict(self) -> dict:
        """설정을 딕셔너리로 변환"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        """딕셔너리에서 설정 생성"""
        return cls(
            watch_folders=data.get("watch_folders", []),
            exclude_folders=data.get("exclude_folders", []),
            interval_minutes=data.get("interval_minutes", 5),
            auto_start=data.get("auto_start", False),
            show_notification=data.get("show_notification", True),
            log_path=data.get("log_path", _default_log_path()),
        )


class ConfigManager:
    """설정 파일 관리"""

    def __init__(self, config_path: Optional[Path] = None):
        if config_path is None:
            config_path = Path.home() / ".nul_remover" / "config.json"
        self.config_path = config_path
        self._config: Optional[Config] = None

    @property
    def config(self) -> Config:
        """현재 설정 반환 (없으면 로드)"""
        if self._config is None:
            self._config = self.load()
        return self._config

    def load(self) -> Config:
        """설정 파일 로드"""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return Config.from_dict(data)
            except (json.JSONDecodeError, OSError):
                return Config()
        return Config()

    def save(self, config: Optional[Config] = None) -> None:
        """설정 파일 저장"""
        if config is not None:
            self._config = config

        if self._config is None:
            self._config = Config()

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self._config.to_dict(), f, indent=2, ensure_ascii=False)

    def update(self, **kwargs) -> None:
        """설정 업데이트"""
        config = self.config
        for key, value in kwargs.items():
            if hasattr(config, key):
                setattr(config, key, value)
        self.save()
