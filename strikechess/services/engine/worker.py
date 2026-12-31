from concurrent.futures import CancelledError
from dataclasses import dataclass
from functools import partial

from chess.engine import EngineError
from PySide6.QtCore import QObject, QThreadPool, Signal, Slot


@dataclass(frozen=True)
class EngineTask:
    """Task for engine to analyze position or calculate move."""

    game_identity: object
    position: Position
    limit: Limit | None = None

    @classmethod
    def from_game(cls, game: CurrentGame, limit: Limit | None = None) -> Self:
        """Create task for current position of `game` within `limit`."""
        return cls(game.identity, game.position.copy(), limit)


class EngineWorker(QObject):
    """Worker for engine tasks in background."""

    started: ClassVar[Signal] = Signal()
    stopped: ClassVar[Signal] = Signal()

    def __init__(self, engine: LoadedEngine) -> None:
        super().__init__()

        self._engine: LoadedEngine = engine

        self.is_active: bool = False

        self._engine.unloaded.connect(self.stop)

    def start(self, engine_task: EngineTask) -> None:
        """Start working on `engine_task` in background."""
        self.is_active = True
        QThreadPool.globalInstance().start(partial(self._run, engine_task))
        self.started.emit()

    @Slot()
    def stop(self) -> None:
        """Stop working if active."""
        if not self.is_active:
            return

        self.is_active = False
        self.stopped.emit()

    def _run(self, engine_task: EngineTask) -> None:
        """Run work on `engine_task` and report any engine error."""
        uci_engine: SimpleEngine | None = self._engine.uci_engine

        if uci_engine is None or not self.is_active:
            return

        try:
            self._work(uci_engine, engine_task)

        except CancelledError:
            return

        except (EngineError, TimeoutError):
            self._engine.report_failure(uci_engine)

    def _work(self, uci_engine: SimpleEngine, engine_task: EngineTask) -> None:
        """Have `uci_engine` work on `engine_task`."""
        raise NotImplementedError
