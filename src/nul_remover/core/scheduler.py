"""스케줄러 모듈"""

from pathlib import Path

from PyQt6.QtCore import QObject, QThread, QTimer, pyqtSignal

from nul_remover.core.deleter import DeleteResult, NulDeleter
from nul_remover.core.scanner import NulScanner


class ScanWorker(QThread):
    """백그라운드 스캔 워커"""

    scan_completed = pyqtSignal(list)  # list[DeleteResult]
    file_deleted = pyqtSignal(Path)
    file_delete_failed = pyqtSignal(Path, str)

    def __init__(
        self,
        watch_folders: list[str],
        exclude_folders: list[str],
        parent=None,
    ):
        super().__init__(parent)
        self._watch_folders = watch_folders
        self._exclude_folders = exclude_folders

    def run(self) -> None:
        """스캔 및 삭제 실행 (백그라운드 스레드)"""
        scanner = NulScanner(self._watch_folders, self._exclude_folders)
        deleter = NulDeleter()

        nul_files = scanner.scan_all()
        results = deleter.delete_files(nul_files)

        for result in results:
            if result.success:
                self.file_deleted.emit(result.path)
            else:
                self.file_delete_failed.emit(result.path, result.error or "알 수 없는 오류")

        self.scan_completed.emit(results)


class ScanScheduler(QObject):
    """주기적 스캔 스케줄러"""

    scan_started = pyqtSignal()
    scan_completed = pyqtSignal(int, int)  # found, deleted
    file_deleted = pyqtSignal(Path)
    file_delete_failed = pyqtSignal(Path, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timeout)
        self._running = False
        self._scanning = False
        self._worker: ScanWorker | None = None
        self._watch_folders: list[str] = []
        self._exclude_folders: list[str] = []
        self._interval_minutes = 5

    @property
    def is_running(self) -> bool:
        """실행 중 여부"""
        return self._running

    @property
    def is_scanning(self) -> bool:
        """스캔 중 여부"""
        return self._scanning

    def set_config(
        self,
        watch_folders: list[str],
        exclude_folders: list[str],
        interval_minutes: int,
    ) -> None:
        """설정 업데이트"""
        self._watch_folders = watch_folders
        self._exclude_folders = exclude_folders
        self._interval_minutes = interval_minutes

        if self._running:
            self._timer.setInterval(interval_minutes * 60 * 1000)

    def start(self) -> None:
        """스케줄러 시작"""
        if self._running:
            return

        self._running = True
        self._timer.start(self._interval_minutes * 60 * 1000)
        self.run_now()

    def stop(self) -> None:
        """스케줄러 중지"""
        self._running = False
        self._timer.stop()

    def run_now(self) -> None:
        """즉시 스캔 실행 (비동기)"""
        # 이미 스캔 중이면 무시
        if self._scanning:
            return

        # 이전 worker가 아직 실행 중이면 무시 (race condition 방지)
        if self._worker is not None and self._worker.isRunning():
            return

        self._scanning = True
        self.scan_started.emit()

        self._worker = ScanWorker(
            self._watch_folders,
            self._exclude_folders,
            self,
        )
        self._worker.file_deleted.connect(self.file_deleted.emit)
        self._worker.file_delete_failed.connect(self.file_delete_failed.emit)
        self._worker.scan_completed.connect(self._on_scan_completed)
        self._worker.finished.connect(self._on_worker_finished)
        self._worker.start()

    def _on_scan_completed(self, results: list[DeleteResult]) -> None:
        """스캔 완료 핸들러"""
        found = len(results)
        deleted = sum(1 for r in results if r.success)
        self.scan_completed.emit(found, deleted)

    def _on_worker_finished(self) -> None:
        """워커 종료 핸들러"""
        if self._worker:
            # 시그널 연결 해제 (중복 호출 방지, 특정 슬롯만 해제)
            signal_slot_pairs = [
                (self._worker.file_deleted, self.file_deleted.emit),
                (self._worker.file_delete_failed, self.file_delete_failed.emit),
                (self._worker.scan_completed, self._on_scan_completed),
                (self._worker.finished, self._on_worker_finished),
            ]
            for signal, slot in signal_slot_pairs:
                try:
                    signal.disconnect(slot)
                except TypeError:
                    pass  # 이미 연결 해제됨
            self._worker.deleteLater()
            self._worker = None
        self._scanning = False

    def _on_timeout(self) -> None:
        """타이머 타임아웃 핸들러"""
        self.run_now()
