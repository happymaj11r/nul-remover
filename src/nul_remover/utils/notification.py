"""토스트 알림 모듈"""

from plyer import notification


APP_NAME = "NUL Remover"


def show_notification(title: str, message: str, timeout: int = 5) -> None:
    """토스트 알림 표시"""
    try:
        notification.notify(
            title=title,
            message=message,
            app_name=APP_NAME,
            timeout=timeout,
        )
    except Exception:
        pass


def notify_scan_complete(found: int, deleted: int) -> None:
    """스캔 완료 알림"""
    if deleted > 0:
        show_notification(
            title="NUL 파일 삭제 완료",
            message=f"발견: {found}개, 삭제: {deleted}개",
        )


def notify_error(message: str) -> None:
    """오류 알림"""
    show_notification(
        title="NUL Remover 오류",
        message=message,
    )
