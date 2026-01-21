"""설정 다이얼로그"""

from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from nul_remover.utils.config import Config, ConfigManager, _default_log_path
from nul_remover.utils.startup import is_registered, set_auto_start


class SettingsDialog(QDialog):
    """설정 다이얼로그"""

    def __init__(self, config_manager: ConfigManager, parent=None):
        super().__init__(parent)
        self._config_manager = config_manager

        self._init_ui()
        self._load_config()

    def _init_ui(self) -> None:
        """UI 초기화"""
        self.setWindowTitle("설정")
        self.setMinimumSize(450, 500)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # 감시 폴더 그룹
        watch_group = QGroupBox("감시 폴더")
        watch_layout = QVBoxLayout(watch_group)
        self._watch_list = QListWidget()
        watch_layout.addWidget(self._watch_list)
        watch_btn_layout = QHBoxLayout()
        self._add_watch_btn = QPushButton("추가")
        self._remove_watch_btn = QPushButton("삭제")
        watch_btn_layout.addWidget(self._add_watch_btn)
        watch_btn_layout.addWidget(self._remove_watch_btn)
        watch_btn_layout.addStretch()
        watch_layout.addLayout(watch_btn_layout)
        layout.addWidget(watch_group)

        # 제외 폴더 그룹
        exclude_group = QGroupBox("제외 폴더")
        exclude_layout = QVBoxLayout(exclude_group)
        self._exclude_list = QListWidget()
        exclude_layout.addWidget(self._exclude_list)
        exclude_btn_layout = QHBoxLayout()
        self._add_exclude_btn = QPushButton("추가")
        self._remove_exclude_btn = QPushButton("삭제")
        exclude_btn_layout.addWidget(self._add_exclude_btn)
        exclude_btn_layout.addWidget(self._remove_exclude_btn)
        exclude_btn_layout.addStretch()
        exclude_layout.addLayout(exclude_btn_layout)
        layout.addWidget(exclude_group)

        # 일반 설정
        general_group = QGroupBox("일반 설정")
        general_layout = QFormLayout(general_group)

        self._interval_spin = QSpinBox()
        self._interval_spin.setRange(1, 1440)
        self._interval_spin.setSuffix(" 분")
        general_layout.addRow("검사 주기:", self._interval_spin)

        self._auto_start_check = QCheckBox("Windows 시작 시 자동 실행")
        general_layout.addRow(self._auto_start_check)

        self._notification_check = QCheckBox("토스트 알림 표시")
        general_layout.addRow(self._notification_check)

        log_layout = QHBoxLayout()
        self._log_path_edit = QLineEdit()
        self._log_path_btn = QPushButton("찾아보기")
        log_layout.addWidget(self._log_path_edit)
        log_layout.addWidget(self._log_path_btn)
        general_layout.addRow("로그 파일:", log_layout)

        layout.addWidget(general_group)

        # 버튼
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self._ok_btn = QPushButton("확인")
        self._cancel_btn = QPushButton("취소")
        btn_layout.addWidget(self._ok_btn)
        btn_layout.addWidget(self._cancel_btn)
        layout.addLayout(btn_layout)

        # 시그널 연결
        self._add_watch_btn.clicked.connect(self._add_watch_folder)
        self._remove_watch_btn.clicked.connect(self._remove_watch_folder)
        self._add_exclude_btn.clicked.connect(self._add_exclude_folder)
        self._remove_exclude_btn.clicked.connect(self._remove_exclude_folder)
        self._log_path_btn.clicked.connect(self._browse_log_path)
        self._ok_btn.clicked.connect(self._save_and_close)
        self._cancel_btn.clicked.connect(self.reject)

    def _load_config(self) -> None:
        """설정 로드"""
        config = self._config_manager.config

        self._watch_list.clear()
        self._watch_list.addItems(config.watch_folders)

        self._exclude_list.clear()
        self._exclude_list.addItems(config.exclude_folders)

        self._interval_spin.setValue(config.interval_minutes)
        self._auto_start_check.setChecked(is_registered())
        self._notification_check.setChecked(config.show_notification)
        self._log_path_edit.setText(config.log_path)

    def _add_watch_folder(self) -> None:
        """감시 폴더 추가"""
        folder = QFileDialog.getExistingDirectory(self, "감시 폴더 선택")
        if folder:
            self._watch_list.addItem(folder)

    def _remove_watch_folder(self) -> None:
        """감시 폴더 삭제"""
        current = self._watch_list.currentRow()
        if current >= 0:
            self._watch_list.takeItem(current)

    def _add_exclude_folder(self) -> None:
        """제외 폴더 추가"""
        folder = QFileDialog.getExistingDirectory(self, "제외 폴더 선택")
        if folder:
            self._exclude_list.addItem(folder)

    def _remove_exclude_folder(self) -> None:
        """제외 폴더 삭제"""
        current = self._exclude_list.currentRow()
        if current >= 0:
            self._exclude_list.takeItem(current)

    def _browse_log_path(self) -> None:
        """로그 파일 경로 선택"""
        path, _ = QFileDialog.getSaveFileName(
            self,
            "로그 파일 경로",
            self._log_path_edit.text(),
            "로그 파일 (*.log)",
        )
        if path:
            self._log_path_edit.setText(path)

    def _save_and_close(self) -> None:
        """설정 저장 및 닫기"""
        watch_folders = [
            self._watch_list.item(i).text() for i in range(self._watch_list.count())
        ]
        exclude_folders = [
            self._exclude_list.item(i).text() for i in range(self._exclude_list.count())
        ]

        # 로그 경로 검증: 빈 문자열이면 기본값 사용
        log_path = self._log_path_edit.text().strip()
        if not log_path:
            log_path = _default_log_path()

        config = Config(
            watch_folders=watch_folders,
            exclude_folders=exclude_folders,
            interval_minutes=self._interval_spin.value(),
            auto_start=self._auto_start_check.isChecked(),
            show_notification=self._notification_check.isChecked(),
            log_path=log_path,
        )

        self._config_manager.save(config)

        # 자동 시작 설정
        set_auto_start(self._auto_start_check.isChecked())

        self.accept()
