from dataclasses import dataclass

from chess import Move
from PySide6.QtCore import Signal

from strikechess.services.engine.worker import EngineWorker


@dataclass(frozen=True)
class CalculatedMove:
    """Calculated move for position in `fen`."""

    fen: str
    move: Move


class MoveCalculator(EngineWorker):
    """Calculator for engine's next move, working in background."""

    move_calculated: ClassVar[Signal] = Signal(CalculatedMove)

    def __init__(self, engine: LoadedEngine, settings: SettingsManager) -> None:
        super().__init__(engine)

        self._settings: SettingsManager = settings

        self.move_calculated.connect(self.stop)

    def _work(self, uci_engine: SimpleEngine, engine_task: EngineTask) -> None:
        """Have `uci_engine` calculate move for `engine_task`."""
        play_result: PlayResult = uci_engine.play(
            board=engine_task.position,
            game=engine_task.game_identity,
            limit=engine_task.limit,
            ponder=self._settings.engine.is_ponder_enabled,
        )

        if uci_engine is not self._engine.uci_engine:
            return

        if play_result.move is None:
            self.stop()
            return

        self.move_calculated.emit(CalculatedMove(engine_task.position.fen(), play_result.move))
