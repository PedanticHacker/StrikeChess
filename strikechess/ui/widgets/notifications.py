from PySide6.QtCore import Slot
from PySide6.QtWidgets import QLabel


class NotificationsLabel(QLabel):
    """Label showing game result or what engine is doing."""

    def __init__(
        self,
        game: Game,
        engine_player: EnginePlayer,
        move_calculator: MoveCalculator,
        position_analyzer: PositionAnalyzer,
    ) -> None:
        super().__init__()

        self._game: Game = game

        self.setFixedHeight(24)

        self._game.ended.connect(self.show_result)
        self._game.position_changed.connect(self.show_result)

        engine_player.move_requested.connect(self.show_thinking)
        move_calculator.stopped.connect(self.show_result)

        position_analyzer.started.connect(self.show_analyzing)
        position_analyzer.stopped.connect(self.show_result)

    @Slot()
    def show_analyzing(self) -> None:
        """Show that engine is analyzing."""
        self.setText(self.tr("Analyzing..."))

    @Slot()
    def show_result(self) -> None:
        """Show game result, or nothing if game is not over."""
        is_over_by_clock: bool = self._game.is_over_by_clock()

        messages: dict[str, str] = {
            "0-1": self.tr("Black wins on time") if is_over_by_clock else self.tr("Black wins"),
            "1-0": self.tr("White wins on time") if is_over_by_clock else self.tr("White wins"),
            "1/2-1/2": self.tr("Draw"),
        }
        self.setText(messages.get(self._game.result, ""))

    @Slot()
    def show_thinking(self) -> None:
        """Show that engine is thinking."""
        self.setText(self.tr("Thinking..."))
