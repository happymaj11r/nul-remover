"""시스템 트레이 아이콘"""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from nul_remover.ui.main_window import MainWindow


class TrayIcon(QSystemTrayIcon):
    """시스템 트레이 아이콘"""

    def __init__(self, main_window: MainWindow, parent=None):
        super().__init__(parent)
        self._main_window = main_window

        self._init_ui()
        self._connect_signals()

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
        self.setToolTip("NUL Remover")

        # 컨텍스트 메뉴
        menu = QMenu()

        self._show_action = QAction("열기", self)
        menu.addAction(self._show_action)

        menu.addSeparator()

        self._start_action = QAction("시작", self)
        menu.addAction(self._start_action)

        self._stop_action = QAction("중지", self)
        self._stop_action.setEnabled(False)
        menu.addAction(self._stop_action)

        menu.addSeparator()

        self._settings_action = QAction("설정", self)
        menu.addAction(self._settings_action)

        menu.addSeparator()

        self._quit_action = QAction("종료", self)
        menu.addAction(self._quit_action)

        self.setContextMenu(menu)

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
        # 리소스 정리 후 종료
        self._main_window.cleanup()
        QApplication.quit()
