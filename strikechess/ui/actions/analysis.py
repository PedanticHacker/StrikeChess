from strikechess.services.engine import EngineTask
from strikechess.ui.action import Action
from strikechess.ui.icons import create_svg_icon


class StartAnalysisAction(Action):
    """Action for starting analysis of current position."""

    def __init__(
        self,
        game: CurrentGame,
        engine: LoadedEngine,
        move_calculator: MoveCalculator,
        position_analyzer: PositionAnalyzer,
    ) -> None:
        super().__init__(create_svg_icon("start-analysis"), "F3")

        self._engine: LoadedEngine = engine
        self._game: CurrentGame = game
        self._move_calculator: MoveCalculator = move_calculator
        self._position_analyzer: PositionAnalyzer = position_analyzer

        self.setStatusTip(self.tr("Starts analyzing the current position."))
        self.setText(self.tr("Start analysis"))

        self._track_availability(
            self._engine.loaded,
            self._engine.unloaded,
            self._game.position_changed,
            self._move_calculator.started,
            self._move_calculator.stopped,
            self._position_analyzer.started,
            self._position_analyzer.stopped,
        )

    def execute(self) -> None:
        """Start analysis of current position."""
        self._position_analyzer.start(EngineTask.from_game(self._game))

    def is_available(self) -> bool:
        """Return True if engine is idle and position is not final."""
        is_engine_analyzing: bool = self._position_analyzer.is_active
        is_engine_loaded: bool = self._engine.is_loaded()
        is_engine_thinking: bool = self._move_calculator.is_active
        is_game_over_by_rules: bool = self._game.is_over_by_rules()
        is_viewing_history: bool = self._game.is_viewing_history()

        return (
            not is_engine_analyzing
            and is_engine_loaded
            and not is_engine_thinking
            and (not is_game_over_by_rules or is_viewing_history)
        )


class StopAnalysisAction(Action):
    """Action for stopping analysis of current position."""

    def __init__(self, position_analyzer: PositionAnalyzer) -> None:
        super().__init__(create_svg_icon("stop-analysis"), "F4")

        self._position_analyzer: PositionAnalyzer = position_analyzer

        self.setStatusTip(self.tr("Stops analyzing the current position."))
        self.setText(self.tr("Stop analysis"))

        self._track_availability(
            self._position_analyzer.started,
            self._position_analyzer.stopped,
        )

    def execute(self) -> None:
        """Stop analysis of current position."""
        self._position_analyzer.stop()

    def is_available(self) -> bool:
        """Return True if engine is analyzing."""
        return self._position_analyzer.is_active
