import platform

from chess.engine import EngineError

from strikechess.services.engine import EngineExecutable
from strikechess.ui.action import Action
from strikechess.ui.icons import create_svg_icon


class LoadEngineAction(Action):
    """Action for loading engine from file."""

    def __init__(
        self,
        engine: LoadedEngine,
        engine_loader: EngineLoader,
        position_analyzer: PositionAnalyzer,
        file_manager: FileManager,
        message_dialog: MessageDialog,
    ) -> None:
        super().__init__(create_svg_icon("load-engine"), "Ctrl+L")

        self._engine: LoadedEngine = engine
        self._engine_loader: EngineLoader = engine_loader
        self._file_manager: FileManager = file_manager
        self._message_dialog: MessageDialog = message_dialog
        self._position_analyzer: PositionAnalyzer = position_analyzer

        self.setStatusTip(self.tr("Shows the file manager to select and load an engine."))
        self.setText(self.tr("Load engine..."))

    def execute(self) -> None:
        """Show file manager to select and load engine."""
        file_filter: str = self.tr("UCI engine (*.exe)") if platform.system() == "Windows" else ""
        file_path: str | None = self._file_manager.select_to_open(
            self.tr("Load Engine"),
            file_filter,
        )

        if file_path is None:
            return

        self._position_analyzer.stop()

        try:
            uci_engine: SimpleEngine = self._engine_loader.load(EngineExecutable(file_path))
        except EngineError:
            self._message_dialog.warn(
                self.tr("Engine Error"),
                self.tr(
                    "Cannot load the UCI engine.\n\n"
                    "The engine file might be incompatible.\n"
                    "Ensure the engine matches your platform and CPU architecture."
                ),
            )
            return

        self._engine.use(uci_engine)


class PlayMoveNowAction(Action):
    """Action for forcing engine to play move."""

    def __init__(
        self,
        game: CurrentGame,
        engine: LoadedEngine,
        move_calculator: MoveCalculator,
        engine_player: EnginePlayer,
    ) -> None:
        super().__init__(create_svg_icon("play-move-now"), "Ctrl+P")

        self._engine: LoadedEngine = engine
        self._engine_player: EnginePlayer = engine_player
        self._game: CurrentGame = game
        self._move_calculator: MoveCalculator = move_calculator

        self.setStatusTip(self.tr("Forces the engine to play a move on the current turn."))
        self.setText(self.tr("Play move now"))

        self._track_availability(
            self._engine.loaded,
            self._engine.unloaded,
            self._game.ended,
            self._game.position_changed,
            self._move_calculator.started,
            self._move_calculator.stopped,
        )

    def execute(self) -> None:
        """Force engine to play move on current turn."""
        self._engine_player.force_move()

    def is_available(self) -> bool:
        """Return True if engine can think and game is not over."""
        is_engine_loaded: bool = self._engine.is_loaded()
        is_engine_thinking: bool = self._move_calculator.is_active
        is_game_over: bool = self._game.is_over()

        return is_engine_loaded and not is_engine_thinking and not is_game_over


class UnloadEngineAction(Action):
    """Action for unloading engine."""

    def __init__(self, engine: LoadedEngine, message_dialog: MessageDialog) -> None:
        super().__init__(create_svg_icon("unload-engine"), "Ctrl+U")

        self._engine: LoadedEngine = engine
        self._message_dialog: MessageDialog = message_dialog

        self.setStatusTip(self.tr("Prompts whether to unload the engine."))
        self.setText(self.tr("Unload engine"))

        self._track_availability(self._engine.loaded, self._engine.unloaded)

    def execute(self) -> None:
        """Prompt whether to unload engine."""
        if self._message_dialog.ask(
            self.tr("Unload Engine"),
            self.tr("Are you sure you want to unload the engine?"),
        ):
            self._engine.unload()

    def is_available(self) -> bool:
        """Return True if engine is loaded."""
        return self._engine.is_loaded()
