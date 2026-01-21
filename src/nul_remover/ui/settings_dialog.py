"""설정 다이얼로그"""

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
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
from nul_remover.utils.i18n import SUPPORTED_LANGUAGES, get_language, t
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
        self.setWindowTitle(t("settings_title"))
        self.setMinimumSize(450, 550)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # 감시 폴더 그룹
        self._watch_group = QGroupBox(t("watch_folders"))
        watch_layout = QVBoxLayout(self._watch_group)
        self._watch_list = QListWidget()
        watch_layout.addWidget(self._watch_list)
        watch_btn_layout = QHBoxLayout()
        self._add_watch_btn = QPushButton(t("add"))
        self._remove_watch_btn = QPushButton(t("remove"))
        watch_btn_layout.addWidget(self._add_watch_btn)
        watch_btn_layout.addWidget(self._remove_watch_btn)
        watch_btn_layout.addStretch()
        watch_layout.addLayout(watch_btn_layout)
        layout.addWidget(self._watch_group)

        # 제외 폴더 그룹
        self._exclude_group = QGroupBox(t("exclude_folders"))
        exclude_layout = QVBoxLayout(self._exclude_group)
        self._exclude_list = QListWidget()
        exclude_layout.addWidget(self._exclude_list)
        exclude_btn_layout = QHBoxLayout()
        self._add_exclude_btn = QPushButton(t("add"))
        self._remove_exclude_btn = QPushButton(t("remove"))
        exclude_btn_layout.addWidget(self._add_exclude_btn)
        exclude_btn_layout.addWidget(self._remove_exclude_btn)
        exclude_btn_layout.addStretch()
        exclude_layout.addLayout(exclude_btn_layout)
        layout.addWidget(self._exclude_group)

        # 일반 설정
        self._general_group = QGroupBox(t("general_settings"))
        general_layout = QFormLayout(self._general_group)

        # 언어 선택
        self._language_combo = QComboBox()
        for lang_code, lang_name in SUPPORTED_LANGUAGES.items():
            self._language_combo.addItem(lang_name, lang_code)
        self._language_label_text = t("language")
        general_layout.addRow(self._language_label_text, self._language_combo)

        self._interval_spin = QSpinBox()
        self._interval_spin.setRange(1, 1440)
        self._interval_spin.setSuffix(t("minutes"))
        self._interval_label_text = t("scan_interval")
        general_layout.addRow(self._interval_label_text, self._interval_spin)

        self._auto_start_check = QCheckBox(t("auto_start"))
        general_layout.addRow(self._auto_start_check)

        self._start_minimized_check = QCheckBox(t("start_minimized"))
        general_layout.addRow(self._start_minimized_check)

        self._auto_run_scheduler_check = QCheckBox(t("auto_run_scheduler"))
        general_layout.addRow(self._auto_run_scheduler_check)

        self._notification_check = QCheckBox(t("show_notification"))
        general_layout.addRow(self._notification_check)

        log_layout = QHBoxLayout()
        self._log_path_edit = QLineEdit()
        self._log_path_btn = QPushButton(t("browse"))
        log_layout.addWidget(self._log_path_edit)
        log_layout.addWidget(self._log_path_btn)
        self._log_label_text = t("log_file")
        general_layout.addRow(self._log_label_text, log_layout)

        layout.addWidget(self._general_group)

        # 버튼
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self._ok_btn = QPushButton(t("ok"))
        self._cancel_btn = QPushButton(t("cancel"))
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

        # 언어 설정
        current_lang = get_language()
        for i in range(self._language_combo.count()):
            if self._language_combo.itemData(i) == current_lang:
                self._language_combo.setCurrentIndex(i)
                break

        self._interval_spin.setValue(config.interval_minutes)
        self._auto_start_check.setChecked(is_registered())
        self._start_minimized_check.setChecked(config.start_minimized)
        self._auto_run_scheduler_check.setChecked(config.auto_run_scheduler)
        self._notification_check.setChecked(config.show_notification)
        self._log_path_edit.setText(config.log_path)

    def _add_watch_folder(self) -> None:
        """감시 폴더 추가"""
        folder = QFileDialog.getExistingDirectory(self, t("select_watch_folder"))
        if folder:
            self._watch_list.addItem(folder)

    def _remove_watch_folder(self) -> None:
        """감시 폴더 삭제"""
        current = self._watch_list.currentRow()
        if current >= 0:
            self._watch_list.takeItem(current)

    def _add_exclude_folder(self) -> None:
        """제외 폴더 추가"""
        folder = QFileDialog.getExistingDirectory(self, t("select_exclude_folder"))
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
            t("select_log_path"),
            self._log_path_edit.text(),
            t("log_file_filter"),
        )
        if path:
            self._log_path_edit.setText(path)

    def _get_list_items(self, list_widget: QListWidget) -> list[str]:
        """QListWidget에서 모든 아이템 텍스트 추출"""
        return [
            item.text()
            for i in range(list_widget.count())
            if (item := list_widget.item(i)) is not None
        ]

    def _save_and_close(self) -> None:
        """설정 저장 및 닫기"""
        watch_folders = self._get_list_items(self._watch_list)
        exclude_folders = self._get_list_items(self._exclude_list)

        # 로그 경로 검증: 빈 문자열이면 기본값 사용
        log_path = self._log_path_edit.text().strip()
        if not log_path:
            log_path = _default_log_path()

        # 선택된 언어
        selected_language = self._language_combo.currentData()

        config = Config(
            watch_folders=watch_folders,
            exclude_folders=exclude_folders,
            interval_minutes=self._interval_spin.value(),
            auto_start=self._auto_start_check.isChecked(),
            start_minimized=self._start_minimized_check.isChecked(),
            auto_run_scheduler=self._auto_run_scheduler_check.isChecked(),
            show_notification=self._notification_check.isChecked(),
            log_path=log_path,
            language=selected_language,
        )

        self._config_manager.save(config)

        # 자동 시작 설정
        set_auto_start(self._auto_start_check.isChecked())

        self.accept()
