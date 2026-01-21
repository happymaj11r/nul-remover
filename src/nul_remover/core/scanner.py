"""NUL 파일 스캐너"""

from pathlib import Path


class NulScanner:
    """NUL 파일 탐지 클래스"""

    def __init__(
        self,
        watch_folders: list[str],
        exclude_folders: list[str] | None = None,
    ):
        self.watch_folders = [Path(f) for f in watch_folders]
        # 제외 폴더를 Path 객체로 변환하여 저장
        self.exclude_folders = [Path(f) for f in (exclude_folders or [])]

    def _is_excluded(self, path: Path) -> bool:
        """경로가 제외 폴더에 포함되는지 확인 (경로 기반 비교)"""
        try:
            resolved_path = path.resolve()
            for exclude_folder in self.exclude_folders:
                try:
                    resolved_exclude = exclude_folder.resolve()
                    # 파일이 제외 폴더 내부에 있는지 확인
                    if resolved_path.is_relative_to(resolved_exclude):
                        return True
                except (OSError, ValueError):
                    continue
        except (OSError, ValueError):
            pass
        return False

    def _is_nul_file(self, path: Path) -> bool:
        """NUL 파일인지 확인 (파일명이 'nul'인 경우)"""
        return path.name.lower() == "nul"

    def scan_folder(self, folder: Path) -> list[Path]:
        """단일 폴더 스캔"""
        nul_files = []

        if not folder.exists() or not folder.is_dir():
            return nul_files

        try:
            for item in folder.rglob("*"):
                # 개별 항목 처리 시 예외 발생해도 다른 파일은 계속 탐지
                try:
                    # Windows NUL은 예약 장치라 is_file()이 False 반환
                    # 따라서 디렉토리가 아니면서 nul 이름인 항목을 탐지
                    if not item.is_dir() and self._is_nul_file(item):
                        if not self._is_excluded(item):
                            nul_files.append(item)
                except (PermissionError, OSError):
                    # 개별 파일 접근 실패는 무시하고 계속 진행
                    continue
        except (PermissionError, OSError):
            # rglob 자체 실패 시 현재까지 찾은 파일 반환
            pass

        return nul_files

    def scan_all(self) -> list[Path]:
        """모든 감시 폴더 스캔"""
        all_nul_files = []

        for folder in self.watch_folders:
            nul_files = self.scan_folder(folder)
            all_nul_files.extend(nul_files)

        return all_nul_files
