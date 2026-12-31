from chess.engine import EngineError
from PySide6.QtCore import QObject, Signal, Slot

from strikechess.services.engine.loader import EngineExecutable


class EngineRecovery(QObject):
    """Recovery for failed engine by replacing it with Stockfish."""

    failed: ClassVar[Signal] = Signal()
    succeeded: ClassVar[Signal] = Signal()

    def __init__(self, engine: LoadedEngine, engine_loader: EngineLoader) -> None:
        super().__init__()

        self._engine: LoadedEngine = engine
        self._engine_loader: EngineLoader = engine_loader

        self._engine.failed.connect(self.recover)

    @Slot()
    def recover(self) -> None:
        """Recover by replacing failed engine with Stockfish."""
        if not self._engine.is_loaded():
            return

        self._engine.unload()

        try:
            stockfish: SimpleEngine = self._engine_loader.load(EngineExecutable.stockfish())
        except EngineError:
            self.failed.emit()
            return

        self.succeeded.emit()
        self._engine.use(stockfish)
