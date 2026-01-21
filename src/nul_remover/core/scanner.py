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
        self.exclude_folders = set(exclude_folders or [])

    def _is_excluded(self, path: Path) -> bool:
        """경로가 제외 폴더에 포함되는지 확인"""
        path_str = str(path).lower()
        for exclude in self.exclude_folders:
            if exclude.lower() in path_str:
                return True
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
                if item.is_file() and self._is_nul_file(item):
                    if not self._is_excluded(item):
                        nul_files.append(item)
        except PermissionError:
            pass
        except OSError:
            pass

        return nul_files

    def scan_all(self) -> list[Path]:
        """모든 감시 폴더 스캔"""
        all_nul_files = []

        for folder in self.watch_folders:
            nul_files = self.scan_folder(folder)
            all_nul_files.extend(nul_files)

        return all_nul_files
