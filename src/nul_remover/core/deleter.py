"""파일 삭제 로직"""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DeleteResult:
    """삭제 결과"""

    path: Path
    success: bool
    error: str | None = None


class NulDeleter:
    """NUL 파일 삭제 클래스"""

    def _get_extended_path(self, path: Path) -> str:
        r"""Windows 예약 장치 삭제를 위한 확장 경로 반환 (\\?\ 접두사)"""
        abs_path = str(path.resolve())
        if not abs_path.startswith("\\\\?\\"):
            return f"\\\\?\\{abs_path}"
        return abs_path

    def delete_file(self, path: Path) -> DeleteResult:
        """단일 파일 삭제"""
        if not path.exists():
            return DeleteResult(path=path, success=False, error="파일이 존재하지 않음")

        # 삭제 전 NUL 파일인지 재확인 (방어적 프로그래밍)
        if path.name.lower() != "nul":
            return DeleteResult(path=path, success=False, error="NUL 파일이 아님")

        # 심볼릭 링크 검사 (보안: 다른 파일 삭제 방지)
        if path.is_symlink():
            return DeleteResult(path=path, success=False, error="심볼릭 링크 삭제 불가")

        # 디렉토리인지 확인 (디렉토리 삭제 방지)
        # Windows NUL은 예약 장치라 is_file()이 False 반환하므로 is_dir()로 체크
        if path.is_dir():
            return DeleteResult(path=path, success=False, error="디렉토리는 삭제 불가")

        try:
            # Windows 예약 장치 파일은 \\?\ 접두사 경로로 삭제
            extended_path = self._get_extended_path(path)
            os.remove(extended_path)
            return DeleteResult(path=path, success=True)
        except PermissionError:
            return DeleteResult(path=path, success=False, error="권한 없음")
        except OSError as e:
            return DeleteResult(path=path, success=False, error=str(e))

    def delete_files(self, paths: list[Path]) -> list[DeleteResult]:
        """여러 파일 삭제"""
        results = []
        for path in paths:
            result = self.delete_file(path)
            results.append(result)
        return results
