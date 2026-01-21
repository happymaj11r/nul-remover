"""시스템 트레이 아이콘"""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from nul_remover.ui.main_window import MainWindow
from nul_remover.utils.i18n import on_language_change, remove_language_change_callback, t


class TrayIcon(QSystemTrayIcon):
    """시스템 트레이 아이콘"""

    def __init__(self, main_window: MainWindow, parent=None):
        super().__init__(parent)
        self._main_window = main_window

        self._init_ui()
        self._connect_signals()

        # 언어 변경 콜백 등록
        on_language_change(self._update_texts)

    def _create_default_icon(self) -> QIcon:
        """기본 트레이 아이콘 생성"""
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#4a90d9"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(2, 2, 28, 28)
        painter.setPen(QColor("white"))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "N")
        painter.end()

        return QIcon(pixmap)

    def _init_ui(self) -> None:
        """UI 초기화"""
        # 기본 아이콘 설정
        self.setIcon(self._create_default_icon())
        self.setToolTip(t("app_title"))

        # 컨텍스트 메뉴
        self._menu = QMenu()

        self._show_action = QAction(t("open"), self)
        self._menu.addAction(self._show_action)

        self._menu.addSeparator()

        self._start_action = QAction(t("start"), self)
        self._menu.addAction(self._start_action)

        self._stop_action = QAction(t("stop"), self)
        self._stop_action.setEnabled(False)
        self._menu.addAction(self._stop_action)

        self._menu.addSeparator()

        self._settings_action = QAction(t("settings"), self)
        self._menu.addAction(self._settings_action)

        self._menu.addSeparator()

        self._quit_action = QAction(t("quit"), self)
        self._menu.addAction(self._quit_action)

        self.setContextMenu(self._menu)

    def _update_texts(self) -> None:
        """언어 변경 시 텍스트 업데이트"""
        self.setToolTip(t("app_title"))
        self._show_action.setText(t("open"))
        self._start_action.setText(t("start"))
        self._stop_action.setText(t("stop"))
        self._settings_action.setText(t("settings"))
        self._quit_action.setText(t("quit"))

    def _connect_signals(self) -> None:
        """시그널 연결"""
        self.activated.connect(self._on_activated)
        self._show_action.triggered.connect(self._show_main_window)
        self._start_action.triggered.connect(self._on_start)
        self._stop_action.triggered.connect(self._on_stop)
        self._settings_action.triggered.connect(self._on_settings)
        self._quit_action.triggered.connect(self._on_quit)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """트레이 아이콘 활성화"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_main_window()

    def _show_main_window(self) -> None:
        """메인 윈도우 표시"""
        self._main_window.show()
        self._main_window.activateWindow()

    def _on_start(self) -> None:
        """시작"""
        self._main_window.start_scheduler()
        self._update_menu_state()

    def _on_stop(self) -> None:
        """중지"""
        self._main_window.stop_scheduler()
        self._update_menu_state()

    def _on_settings(self) -> None:
        """설정"""
        self._main_window.show_settings()

    def _update_menu_state(self) -> None:
        """메뉴 상태 업데이트"""
        is_running = self._main_window.is_scheduler_running()
        self._start_action.setEnabled(not is_running)
        self._stop_action.setEnabled(is_running)

    def _on_quit(self) -> None:
        """종료"""
        # 콜백 제거
        remove_language_change_callback(self._update_texts)
        # 리소스 정리 후 종료
        self._main_window.cleanup()
        QApplication.quit()
