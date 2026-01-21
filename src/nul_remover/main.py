"""앱 진입점"""

import sys

from PyQt6.QtWidgets import QApplication

from nul_remover.ui.main_window import MainWindow
from nul_remover.ui.tray_icon import TrayIcon
from nul_remover.utils.config import ConfigManager


def main() -> int:
    """메인 함수"""
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # 트레이로 숨길 때 종료 방지

    # 설정 로드
    config_manager = ConfigManager()
    config = config_manager.config

    # 메인 윈도우 생성
    main_window = MainWindow()

    # 시스템 트레이 생성
    tray_icon = TrayIcon(main_window)
    tray_icon.show()

    # 시작 시 트레이로 최소화 옵션
    if config.start_minimized:
        main_window.hide()
    else:
        main_window.show()

    # 시작 시 스케줄러 자동 실행 옵션
    if config.auto_run_scheduler:
        main_window.start_scheduler()

    # 앱 실행
    result = app.exec()

    # 리소스 정리
    main_window.cleanup()

    return result


if __name__ == "__main__":
    sys.exit(main())
