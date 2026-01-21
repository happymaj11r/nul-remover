"""메인 윈도우"""

from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from nul_remover.core.scheduler import ScanScheduler
from nul_remover.ui.settings_dialog import SettingsDialog
from nul_remover.utils.config import ConfigManager
from nul_remover.utils.i18n import on_language_change, remove_language_change_callback, set_language, t
from nul_remover.utils.logger import AppLogger
from nul_remover.utils.notification import notify_scan_complete


class MainWindow(QMainWindow):
    """메인 윈도우"""

    def __init__(self):
        super().__init__()

        self._config_manager = ConfigManager()
        self._logger = AppLogger(self._config_manager.config.log_path)
        self._scheduler = ScanScheduler(self)

        self._total_deleted = 0
        self._last_scan_time: datetime | None = None

        # 언어 설정 적용
        set_language(self._config_manager.config.language)

        self._init_ui()
        self._connect_signals()
        self._apply_config()

        # 언어 변경 콜백 등록
        on_language_change(self._update_texts)

    def _init_ui(self) -> None:
        """UI 초기화"""
        self.setWindowTitle(t("app_title"))
        self.setMinimumSize(500, 400)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # 상태 영역
        status_layout = QHBoxLayout()
        self._status_label = QLabel(t("stopped"))
        self._status_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self._status_prefix_label = QLabel(t("status"))
        status_layout.addWidget(self._status_prefix_label)
        status_layout.addWidget(self._status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)

        # 통계 영역
        stats_layout = QVBoxLayout()
        self._last_scan_label = QLabel(t("last_scan_none"))
        self._deleted_count_label = QLabel(t("total_deleted", count=0))
        stats_layout.addWidget(self._last_scan_label)
        stats_layout.addWidget(self._deleted_count_label)
        layout.addLayout(stats_layout)

        # 버튼 영역
        button_layout = QHBoxLayout()
        self._start_btn = QPushButton(t("start"))
        self._stop_btn = QPushButton(t("stop"))
        self._scan_now_btn = QPushButton(t("scan_now"))
        self._settings_btn = QPushButton(t("settings"))

        self._stop_btn.setEnabled(False)

        button_layout.addWidget(self._start_btn)
        button_layout.addWidget(self._stop_btn)
        button_layout.addWidget(self._scan_now_btn)
        button_layout.addStretch()
        button_layout.addWidget(self._settings_btn)
        layout.addLayout(button_layout)

        # 로그 뷰어
        self._log_label = QLabel(t("log"))
        layout.addWidget(self._log_label)
        self._log_view = QTextEdit()
        self._log_view.setReadOnly(True)
        self._log_view.setStyleSheet("font-family: Consolas, monospace;")
        layout.addWidget(self._log_view)

    def _update_texts(self) -> None:
        """언어 변경 시 텍스트 업데이트"""
        self.setWindowTitle(t("app_title"))
        self._status_prefix_label.setText(t("status"))
        if self._scheduler.is_running:
            self._status_label.setText(t("running"))
        else:
            self._status_label.setText(t("stopped"))

        if self._last_scan_time:
            self._last_scan_label.setText(
                f"{t('last_scan')} {self._last_scan_time.strftime('%Y-%m-%d %H:%M:%S')}"
            )
        else:
            self._last_scan_label.setText(t("last_scan_none"))

        self._deleted_count_label.setText(t("total_deleted", count=self._total_deleted))
        self._start_btn.setText(t("start"))
        self._stop_btn.setText(t("stop"))
        self._scan_now_btn.setText(t("scan_now"))
        self._settings_btn.setText(t("settings"))
        self._log_label.setText(t("log"))

    def _connect_signals(self) -> None:
        """시그널 연결"""
        self._start_btn.clicked.connect(self._on_start)
        self._stop_btn.clicked.connect(self._on_stop)
        self._scan_now_btn.clicked.connect(self._on_scan_now)
        self._settings_btn.clicked.connect(self._on_settings)

        self._scheduler.scan_started.connect(self._on_scan_started)
        self._scheduler.scan_completed.connect(self._on_scan_completed)
        self._scheduler.file_deleted.connect(self._on_file_deleted)
        self._scheduler.file_delete_failed.connect(self._on_file_delete_failed)

    def _apply_config(self) -> None:
        """설정 적용"""
        config = self._config_manager.config
        self._scheduler.set_config(
            config.watch_folders,
            config.exclude_folders,
            config.interval_minutes,
        )
        # 새 인스턴스 생성 대신 기존 로거의 경로만 업데이트
        self._logger.update_log_path(config.log_path)
        # 언어 설정 적용
        set_language(config.language)

    def _on_start(self) -> None:
        """시작 버튼 클릭"""
        self._scheduler.start()
        self._status_label.setText(t("running"))
        self._status_label.setStyleSheet(
            "font-weight: bold; font-size: 14px; color: green;"
        )
        self._start_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)

    def _on_stop(self) -> None:
        """중지 버튼 클릭"""
        self._scheduler.stop()
        self._status_label.setText(t("stopped"))
        self._status_label.setStyleSheet(
            "font-weight: bold; font-size: 14px; color: red;"
        )
        self._start_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)

    def _on_scan_now(self) -> None:
        """즉시 검사 버튼 클릭"""
        self._scheduler.run_now()

    def _on_settings(self) -> None:
        """설정 버튼 클릭"""
        dialog = SettingsDialog(self._config_manager, self)
        if dialog.exec():
            self._apply_config()

    def _on_scan_started(self) -> None:
        """스캔 시작됨"""
        self._logger.log_scan_start()
        self._append_log(t("scan_started"))

    def _on_scan_completed(self, found: int, deleted: int) -> None:
        """스캔 완료됨"""
        self._last_scan_time = datetime.now()
        self._total_deleted += deleted

        self._last_scan_label.setText(
            f"{t('last_scan')} {self._last_scan_time.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        self._deleted_count_label.setText(t("total_deleted", count=self._total_deleted))

        self._logger.log_scan_complete(found, deleted)
        self._append_log(t("scan_completed", found=found, deleted=deleted))

        if self._config_manager.config.show_notification:
            notify_scan_complete(found, deleted)

    def _on_file_deleted(self, path: Path) -> None:
        """파일 삭제됨"""
        self._logger.log_deleted(path)
        self._append_log(t("deleted", path=path))

    def _on_file_delete_failed(self, path: Path, error: str) -> None:
        """파일 삭제 실패"""
        self._logger.log_error(path, error)
        self._append_log(t("delete_failed", path=path, error=error))

    def _append_log(self, message: str) -> None:
        """로그 추가"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._log_view.append(f"[{timestamp}] {message}")

    def closeEvent(self, event) -> None:
        """윈도우 닫기 이벤트 (트레이로 최소화)"""
        event.ignore()
        self.hide()

    # Public API (TrayIcon 등 외부에서 사용)

    def start_scheduler(self) -> None:
        """스케줄러 시작 (public)"""
        self._on_start()

    def stop_scheduler(self) -> None:
        """스케줄러 중지 (public)"""
        self._on_stop()

    def show_settings(self) -> None:
        """설정 다이얼로그 표시 (public)"""
        self._on_settings()

    def is_scheduler_running(self) -> bool:
        """스케줄러 실행 상태 (public)"""
        return self._scheduler.is_running

    def cleanup(self) -> None:
        """리소스 정리 (앱 종료 시 호출)"""
        remove_language_change_callback(self._update_texts)
        self._scheduler.stop()
        self._logger.cleanup()
