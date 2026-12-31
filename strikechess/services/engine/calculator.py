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

    def _work(self, uci_engine: SimpleEngine, task: EngineTask) -> None:
        """Have `uci_engine` calculate move for `task`."""
        play_result: PlayResult = uci_engine.play(
            board=task.position,
            game=task.game_identity,
            limit=task.limit,
            ponder=self._settings.engine.is_ponder_enabled,
        )

        if uci_engine is not self._engine.uci_engine:
            return

        if play_result.move is None:
            self.stop()
            return

        self.move_calculated.emit(CalculatedMove(task.position.fen(), play_result.move))
