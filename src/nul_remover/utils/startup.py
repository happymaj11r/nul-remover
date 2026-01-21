"""시작프로그램 등록 모듈"""

import sys
import winreg
from pathlib import Path


APP_NAME = "NulRemover"
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"


def get_executable_path() -> str:
    """실행 파일 경로 반환

    PyInstaller 등으로 패키징된 경우 실행 파일 경로를,
    개발 환경에서는 메인 스크립트 경로를 반환합니다.
    """
    # PyInstaller로 패키징된 경우
    if getattr(sys, "frozen", False):
        return sys.executable

    # 개발 환경: 메인 스크립트 경로 사용
    # python.exe 대신 실제 스크립트 경로를 반환
    main_script = Path(__file__).parent.parent / "main.py"
    if main_script.exists():
        return f'"{sys.executable}" "{main_script}"'

    # 폴백: sys.executable 반환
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
            # 개발 환경에서는 이미 따옴표가 포함되어 있으므로 추가하지 않음
            if exe_path.startswith('"'):
                reg_value = exe_path
            else:
                reg_value = f'"{exe_path}"'
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, reg_value)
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
