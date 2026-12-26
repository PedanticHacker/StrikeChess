import os
import platform
import stat
import subprocess
from concurrent.futures import CancelledError
from contextlib import suppress
from functools import partial

from chess import Move
from chess.engine import EngineError, Limit, Score, SimpleEngine
from PySide6.QtCore import QObject, QThreadPool, Signal, Slot
from PySide6.QtWidgets import QApplication

from strikechess.utils import root_path

HashSizeInMegabytes: Final[int] = 512
MaximumVariationLength: Final[int] = 30


class EngineService(QObject):
    """Engine operations using Universal Chess Interface (UCI)."""

    error_occurred: ClassVar[Signal] = Signal()
    move_calculated: ClassVar[Signal] = Signal(Move, str)
    position_analyzed: ClassVar[Signal] = Signal(Move, Score, str)

    def __init__(self, settings: SettingsService) -> None:
        super().__init__()

        self._settings: SettingsService = settings

        self._analysis: SimpleAnalysisResult | None = None
        self._engine: SimpleEngine | None = None

        self.is_analyzing: bool = False
        self.is_thinking: bool = False

        self.load_default_engine()

        self.move_calculated.connect(self.stop_thinking)
        QApplication.instance().aboutToQuit.connect(self.terminate)

    @property
    def name(self) -> str:
        """Engine name, or no text if engine is not loaded."""
        return "" if self._engine is None else self._engine.id["name"]

    def is_loaded(self) -> bool:
        """Return True if engine is loaded."""
        return self._engine is not None

    def load_default_engine(self) -> None:
        """Load default Stockfish engine if possible."""
        with suppress(EngineError):
            self.load_file(_stockfish_engine_file_path())

    def load_file(self, file_path: str) -> None:
        """Load UCI engine from file at `file_path`."""
        file_mode: int | None = None
        new_engine: SimpleEngine | None = None

        try:
            file_mode = os.stat(file_path).st_mode

            _delete_quarantine_attribute(file_path)
            _make_executable(file_path)

            new_engine = SimpleEngine.popen_uci(file_path)
            new_engine.configure(self._engine_options(new_engine.options))

            if "name" not in new_engine.id:
                raise EngineError

        except Exception:
            if new_engine is not None:
                new_engine.close()

            if file_mode is not None:
                with suppress(OSError):
                    os.chmod(file_path, file_mode)

            raise EngineError(
                self.tr(
                    "Cannot load the UCI engine.\n\n"
                    "The engine file might be incompatible.\n"
                    "Ensure the engine matches your platform and CPU architecture."
                )
            )

        self.terminate()
        self._engine = new_engine

    def configure(self) -> None:
        """Configure engine based on settings if loaded."""
        engine: SimpleEngine | None = self._engine

        if engine is None or self.is_thinking or self.is_analyzing:
            return

        try:
            engine.configure(self._engine_options(engine.options))
        except (EngineError, TimeoutError):
            self.error_occurred.emit()

    @Slot()
    def terminate(self) -> None:
        """Terminate engine if loaded."""
        engine: SimpleEngine | None = self._engine

        if engine is None:
            return

        self.is_thinking = False

        self._engine = None
        engine.close()

    def calculate_move(
        self,
        board: Board,
        game_identity: object,
        black_time: float,
        black_increment: float,
        white_time: float,
        white_increment: float,
    ) -> None:
        """Have engine calculate move for `board` and send it."""
        limit: Limit = Limit(
            black_clock=black_time,
            black_inc=black_increment,
            white_clock=white_time,
            white_inc=white_increment,
        )

        self.is_thinking = True
        QThreadPool.globalInstance().start(partial(self._send_move, board, game_identity, limit))

    @Slot()
    def stop_thinking(self) -> None:
        """Stop waiting for move being calculated."""
        self.is_thinking = False

    def start_analysis(self, board: Board, game_identity: object) -> None:
        """Start analyzing position on `board` and sending results."""
        self.is_analyzing = True
        QThreadPool.globalInstance().start(partial(self._send_analysis, board, game_identity))

    def stop_analysis(self) -> None:
        """Stop analyzing current position."""
        self.is_analyzing = False

        if self._analysis is not None:
            with suppress(EngineError):
                self._analysis.stop()

    def stop_ponder(self) -> None:
        """Stop engine from pondering in background."""
        engine: SimpleEngine | None = self._engine

        if engine is None or self.is_thinking or self.is_analyzing:
            return

        try:
            engine.ping()
        except (EngineError, TimeoutError):
            self.error_occurred.emit()

    def _engine_options(self, available_options: Mapping[str, Option]) -> dict[str, int]:
        """Get engine option values limited by `available_options`."""
        detected_threads: int = os.cpu_count() or 1

        options: dict[str, int] = {
            "Hash": HashSizeInMegabytes,
            "Threads": max(1, detected_threads - 1),
            "UCI_Elo": self._settings.value("engine", "elo"),
            "UCI_LimitStrength": self._settings.value("engine", "is_strength_limited"),
        }
        return {
            option: max(
                min(available_options[option].max or value, value),
                available_options[option].min or 0,
            )
            for option, value in options.items()
            if option in available_options
        }

    def _send_move(self, board: Board, game_identity: object, limit: Limit) -> None:
        """Send move calculated for `board` within `limit`."""
        engine: SimpleEngine | None = self._engine

        if engine is None or not self.is_thinking:
            return

        try:
            play_result: PlayResult = engine.play(
                board=board,
                game=game_identity,
                limit=limit,
                ponder=self._settings.value("engine", "is_ponder_enabled"),
            )

        except CancelledError:
            return

        except (EngineError, TimeoutError):
            if engine is self._engine:
                self.error_occurred.emit()

            return

        if engine is not self._engine:
            return

        if play_result.move is None:
            self.is_thinking = False
            return

        self.move_calculated.emit(play_result.move, board.fen())

    def _send_analysis(self, board: Board, game_identity: object) -> None:
        """Send results of analyzing position on `board`."""
        engine: SimpleEngine | None = self._engine

        if engine is None or not self.is_analyzing:
            return

        options: dict[str, bool] = (
            {"UCI_LimitStrength": False} if "UCI_LimitStrength" in engine.options else {}
        )

        try:
            with engine.analysis(board, game=game_identity, options=options) as analysis:
                self._analysis = analysis

                for info in analysis:
                    if not self.is_analyzing:
                        break

                    if "lowerbound" in info or "upperbound" in info:
                        continue

                    if "pv" in info and "score" in info:
                        pv: list[Move] = info["pv"][:MaximumVariationLength]

                        move: Move = pv[0]
                        score: Score = info["score"].white()
                        variation: str = board.variation_san(pv)

                        self.position_analyzed.emit(move, score, variation)

        except CancelledError:
            return

        except (EngineError, TimeoutError):
            if engine is self._engine:
                self.error_occurred.emit()


def _delete_quarantine_attribute(file_path: str) -> None:
    """Delete macOS quarantine attribute from file at `file_path`."""
    if platform.system() == "Darwin":
        subprocess.run(
            ["xattr", "-d", "com.apple.quarantine", file_path],
            stderr=subprocess.DEVNULL,
        )


def _make_executable(file_path: str) -> None:
    """Make file at `file_path` executable."""
    if os.access(file_path, os.X_OK):
        return

    os.chmod(file_path, os.stat(file_path).st_mode | stat.S_IXUSR)


def _stockfish_engine_file_path() -> str:
    """Get path to Stockfish engine file for current platform."""
    system: str = platform.system()
    extension: str = ".exe" if system == "Windows" else ""

    stockfish_directory: Path = root_path() / "assets" / "engines" / "stockfish-19" / system
    file_path: Path = stockfish_directory / f"stockfish{extension}"
    return str(file_path)
