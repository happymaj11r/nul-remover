"""토스트 알림 모듈"""

import logging

from plyer import notification

from nul_remover.utils.i18n import t


_logger = logging.getLogger("nul_remover")


def show_notification(title: str, message: str, timeout: int = 5) -> None:
    """토스트 알림 표시"""
    try:
        notification.notify(
            title=title,
            message=message,
            app_name=t("app_title"),
            timeout=timeout,
        )
    except Exception as e:
        # 알림 실패는 치명적이지 않으므로 로그만 남기고 계속 진행
        _logger.debug(f"알림 표시 실패: {e}")


def notify_scan_complete(found: int, deleted: int) -> None:
    """스캔 완료 알림"""
    if deleted > 0:
        show_notification(
            title=t("notification_title"),
            message=t("notification_message", found=found, deleted=deleted),
        )


def notify_error(message: str) -> None:
    """오류 알림"""
    show_notification(
        title=t("notification_title"),
        message=message,
    )
