"""로그 기록 모듈"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class AppLogger:
    """앱 로거"""

    def __init__(self, log_path: str | Path):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

        self.logger = logging.getLogger("nul_remover")
        self.logger.setLevel(logging.INFO)

        # 기존 핸들러 모두 제거 (설정 변경 시 핸들러 교체를 위해)
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)

        # 새 핸들러 추가
        handler = RotatingFileHandler(
            self.log_path,
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=5,
            encoding="utf-8",
        )
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

    def log_deleted(self, path: Path) -> None:
        """삭제된 파일 기록"""
        self.logger.info(f"삭제됨: {path}")

    def log_error(self, path: Path, error: str) -> None:
        """삭제 실패 기록"""
        self.logger.error(f"삭제 실패: {path} - {error}")

    def log_scan_start(self) -> None:
        """스캔 시작 기록"""
        self.logger.info("스캔 시작")

    def log_scan_complete(self, found: int, deleted: int) -> None:
        """스캔 완료 기록"""
        self.logger.info(f"스캔 완료 - 발견: {found}개, 삭제: {deleted}개")

    def get_recent_logs(self, count: int = 100) -> list[str]:
        """최근 로그 읽기"""
        if not self.log_path.exists():
            return []

        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            return lines[-count:]
        except OSError:
            return []

    def update_log_path(self, new_log_path: str | Path) -> None:
        """로그 경로 변경 (기존 핸들러 정리 후 새 핸들러 설정)"""
        new_path = Path(new_log_path)

        # 경로가 동일하면 아무것도 하지 않음
        if new_path == self.log_path:
            return

        self.log_path = new_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

        # 기존 핸들러 모두 정리
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)

        # 새 핸들러 추가
        handler = RotatingFileHandler(
            self.log_path,
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=5,
            encoding="utf-8",
        )
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

    def cleanup(self) -> None:
        """로거 핸들러 정리"""
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)
