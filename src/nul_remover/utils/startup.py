"""시작프로그램 등록 모듈"""

import sys
import winreg


APP_NAME = "NulRemover"
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"


def get_executable_path() -> str:
    """실행 파일 경로 반환"""
    return sys.executable


def is_registered() -> bool:
    """시작프로그램 등록 여부 확인"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ)
        try:
            winreg.QueryValueEx(key, APP_NAME)
            return True
        except FileNotFoundError:
            return False
        finally:
            winreg.CloseKey(key)
    except OSError:
        return False


def register() -> bool:
    """시작프로그램 등록"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE
        )
        try:
            exe_path = get_executable_path()
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
            return True
        finally:
            winreg.CloseKey(key)
    except OSError:
        return False


def unregister() -> bool:
    """시작프로그램 등록 해제"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE
        )
        try:
            winreg.DeleteValue(key, APP_NAME)
            return True
        except FileNotFoundError:
            return True
        finally:
            winreg.CloseKey(key)
    except OSError:
        return False


def set_auto_start(enabled: bool) -> bool:
    """자동 시작 설정"""
    if enabled:
        return register()
    else:
        return unregister()
