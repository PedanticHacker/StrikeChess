from contextlib import suppress
from dataclasses import dataclass

from chess import Move
from chess.engine import EngineError, Score
from PySide6.QtCore import Signal, Slot

from strikechess.services.engine.worker import EngineWorker

MaximumVariationLength: Final[int] = 30


@dataclass(frozen=True)
class Analysis:
    """Engine's analysis for one position."""

    move: Move
    score: Score
    variation: str

    @classmethod
    def from_info(cls, info: InfoDict, position: Position) -> Self:
        """Create analysis from `info` of engine on `position`."""
        pv: list[Move] = info["pv"][:MaximumVariationLength]
        return cls(pv[0], info["score"].white(), position.variation_san(pv))


class PositionAnalyzer(EngineWorker):
    """Analyzer for positions, working in background until stopped."""

    position_analyzed: ClassVar[Signal] = Signal(Analysis)

    _analysis_received: ClassVar[Signal] = Signal(Analysis)

    def __init__(self, engine: LoadedEngine) -> None:
        super().__init__(engine)

        self._analysis_result: SimpleAnalysisResult | None = None

        self._analysis_received.connect(self.send)

    @Slot()
    def stop(self) -> None:
        """Stop analyzing if active."""
        if self.is_active and self._analysis_result is not None:
            with suppress(EngineError):
                self._analysis_result.stop()

        super().stop()

    @Slot(Analysis)
    def send(self, analysis: Analysis) -> None:
        """Send `analysis` unless stopped in meantime."""
        if self.is_active:
            self.position_analyzed.emit(analysis)

    def _work(self, uci_engine: SimpleEngine, engine_task: EngineTask) -> None:
        """Have `uci_engine` analyze position of `engine_task`."""
        options: dict[str, bool] = (
            {"UCI_LimitStrength": False} if "UCI_LimitStrength" in uci_engine.options else {}
        )

        with uci_engine.analysis(
            engine_task.position,
            game=engine_task.game_identity,
            options=options,
        ) as self._analysis_result:
            for info in self._analysis_result:
                if not self.is_active:
                    break

                if "lowerbound" in info or "upperbound" in info:
                    continue

                if "pv" in info and "score" in info:
                    self._analysis_received.emit(Analysis.from_info(info, engine_task.position))
