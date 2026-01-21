"""다국어 지원 모듈"""

from typing import Callable

# 번역 데이터
_TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        # Main Window
        "app_title": "NUL Remover",
        "status": "Status:",
        "stopped": "Stopped",
        "running": "Running",
        "last_scan": "Last scan:",
        "last_scan_none": "Last scan: -",
        "total_deleted": "Total deleted files: {count}",
        "start": "Start",
        "stop": "Stop",
        "scan_now": "Scan Now",
        "settings": "Settings",
        "log": "Log:",
        "scan_started": "Scan started...",
        "scan_completed": "Scan completed - Found: {found}, Deleted: {deleted}",
        "deleted": "Deleted: {path}",
        "delete_failed": "Delete failed: {path} - {error}",
        # Tray Icon
        "open": "Open",
        "quit": "Quit",
        # Settings Dialog
        "settings_title": "Settings",
        "watch_folders": "Watch Folders",
        "exclude_folders": "Exclude Folders",
        "add": "Add",
        "remove": "Remove",
        "general_settings": "General Settings",
        "scan_interval": "Scan interval:",
        "minutes": " min",
        "auto_start": "Start with Windows",
        "start_minimized": "Start minimized to tray",
        "auto_run_scheduler": "Auto-start scheduler on launch",
        "show_notification": "Show toast notifications",
        "log_file": "Log file:",
        "browse": "Browse",
        "ok": "OK",
        "cancel": "Cancel",
        "select_watch_folder": "Select Watch Folder",
        "select_exclude_folder": "Select Exclude Folder",
        "select_log_path": "Select Log File Path",
        "log_file_filter": "Log files (*.log)",
        "language": "Language:",
        # Notification
        "notification_title": "NUL Remover",
        "notification_message": "Found {found} files, deleted {deleted} files",
    },
    "ko": {
        # Main Window
        "app_title": "NUL Remover",
        "status": "상태:",
        "stopped": "중지됨",
        "running": "실행 중",
        "last_scan": "마지막 검사:",
        "last_scan_none": "마지막 검사: -",
        "total_deleted": "총 삭제된 파일: {count}개",
        "start": "시작",
        "stop": "중지",
        "scan_now": "즉시 검사",
        "settings": "설정",
        "log": "로그:",
        "scan_started": "스캔 시작...",
        "scan_completed": "스캔 완료 - 발견: {found}개, 삭제: {deleted}개",
        "deleted": "삭제됨: {path}",
        "delete_failed": "삭제 실패: {path} - {error}",
        # Tray Icon
        "open": "열기",
        "quit": "종료",
        # Settings Dialog
        "settings_title": "설정",
        "watch_folders": "감시 폴더",
        "exclude_folders": "제외 폴더",
        "add": "추가",
        "remove": "삭제",
        "general_settings": "일반 설정",
        "scan_interval": "검사 주기:",
        "minutes": " 분",
        "auto_start": "Windows 시작 시 자동 실행",
        "start_minimized": "시작 시 트레이로 최소화",
        "auto_run_scheduler": "시작 시 스케줄러 자동 실행",
        "show_notification": "토스트 알림 표시",
        "log_file": "로그 파일:",
        "browse": "찾아보기",
        "ok": "확인",
        "cancel": "취소",
        "select_watch_folder": "감시 폴더 선택",
        "select_exclude_folder": "제외 폴더 선택",
        "select_log_path": "로그 파일 경로",
        "log_file_filter": "로그 파일 (*.log)",
        "language": "언어:",
        # Notification
        "notification_title": "NUL Remover",
        "notification_message": "{found}개 발견, {deleted}개 삭제됨",
    },
}

# 지원 언어 목록
SUPPORTED_LANGUAGES = {
    "en": "English",
    "ko": "한국어",
}

# 현재 언어
_current_language = "en"

# 언어 변경 콜백 리스트
_language_change_callbacks: list[Callable[[], None]] = []


def set_language(lang: str) -> None:
    """언어 설정"""
    global _current_language
    if lang in _TRANSLATIONS:
        _current_language = lang
        # 언어 변경 알림
        for callback in _language_change_callbacks:
            callback()


def get_language() -> str:
    """현재 언어 반환"""
    return _current_language


def t(key: str, **kwargs) -> str:
    """번역 문자열 반환"""
    translations = _TRANSLATIONS.get(_current_language, _TRANSLATIONS["en"])
    text = translations.get(key, key)
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            # 포맷 키가 누락된 경우 원본 텍스트 반환
            pass
    return text


def on_language_change(callback: Callable[[], None]) -> None:
    """언어 변경 시 호출될 콜백 등록"""
    _language_change_callbacks.append(callback)


def remove_language_change_callback(callback: Callable[[], None]) -> None:
    """언어 변경 콜백 제거"""
    if callback in _language_change_callbacks:
        _language_change_callbacks.remove(callback)
