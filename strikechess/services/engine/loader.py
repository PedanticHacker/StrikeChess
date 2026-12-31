import os
import platform
import stat
import subprocess
from contextlib import contextmanager, suppress
from dataclasses import dataclass

from chess.engine import EngineError, SimpleEngine
from PySide6.QtCore import QObject, Signal, Slot

from strikechess.paths import assets_path


@dataclass(frozen=True)
class EngineExecutable:
    """Executable file for running UCI engine."""

    file_path: str

    @classmethod
    def stockfish(cls) -> Self:
        """Get Stockfish executable for current platform."""
        system: str = platform.system()
        extension: str = ".exe" if system == "Windows" else ""

        stockfish_directory: Path = assets_path() / "engines" / "stockfish-19" / system
        return cls(str(stockfish_directory / f"stockfish{extension}"))

    @contextmanager
    def allowed_to_run(self) -> Iterator[None]:
        """Allow file to run, undoing it if any error occurs."""
        file_mode: int = os.stat(self.file_path).st_mode

        try:
            self._delete_quarantine_attribute()
            self._make_executable()
            yield

        except Exception:
            with suppress(OSError):
                os.chmod(self.file_path, file_mode)

            raise

    def _delete_quarantine_attribute(self) -> None:
        """Delete macOS quarantine attribute from file."""
        if platform.system() == "Darwin":
            subprocess.run(
                ["xattr", "-d", "com.apple.quarantine", self.file_path],
                stderr=subprocess.DEVNULL,
            )

    def _make_executable(self) -> None:
        """Make file executable for its owner."""
        if not os.access(self.file_path, os.X_OK):
            os.chmod(self.file_path, os.stat(self.file_path).st_mode | stat.S_IXUSR)


class EngineLoader:
    """Loader for executable files of UCI engines."""

    def __init__(self, engine_options: EngineOptions) -> None:
        self._engine_options: EngineOptions = engine_options

    def load(self, engine_executable: EngineExecutable) -> SimpleEngine:
        """Load UCI engine from `engine_executable`."""
        try:
            with engine_executable.allowed_to_run():
                return self._start(engine_executable.file_path)
        except Exception as error:
            raise EngineError from error

    def _start(self, file_path: str) -> SimpleEngine:
        """Start UCI engine from file at `file_path`."""
        uci_engine: SimpleEngine = SimpleEngine.popen_uci(file_path)

        try:
            self._engine_options.apply_to(uci_engine)

            if "name" not in uci_engine.id:
                raise EngineError

        except Exception:
            uci_engine.close()
            raise

        return uci_engine


class LoadedEngine(QObject):
    """Loaded engine for playing and analyzing, if any."""

    failed: ClassVar[Signal] = Signal()
    loaded: ClassVar[Signal] = Signal()
    unloaded: ClassVar[Signal] = Signal()

    def __init__(self, engine_options: EngineOptions) -> None:
        super().__init__()

        self._engine_options: EngineOptions = engine_options

        self.name: str = ""
        self.uci_engine: SimpleEngine | None = None

    def is_loaded(self) -> bool:
        """Return True if engine is loaded."""
        return self.uci_engine is not None

    def use(self, uci_engine: SimpleEngine) -> None:
        """Use `uci_engine` in place of any loaded one."""
        self.unload()

        self.name = uci_engine.id["name"]
        self.uci_engine = uci_engine
        self.loaded.emit()

    @Slot()
    def unload(self) -> None:
        """Unload engine if loaded."""
        if self.uci_engine is None:
            return

        uci_engine: SimpleEngine = self.uci_engine

        self.name = ""
        self.uci_engine = None
        uci_engine.close()
        self.unloaded.emit()

    @Slot()
    def configure(self) -> None:
        """Configure engine based on settings if loaded."""
        if self.uci_engine is None:
            return

        try:
            self._engine_options.apply_to(self.uci_engine)
        except (EngineError, TimeoutError):
            self.failed.emit()

    def stop_ponder(self) -> None:
        """Stop engine from pondering in background."""
        if self.uci_engine is None:
            return

        try:
            self.uci_engine.ping()
        except (EngineError, TimeoutError):
            self.failed.emit()

    def report_failure(self, uci_engine: SimpleEngine) -> None:
        """Report failure of `uci_engine` unless already replaced."""
        if uci_engine is self.uci_engine:
            self.failed.emit()
