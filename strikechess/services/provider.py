from contextlib import suppress

from chess.engine import EngineError

from strikechess.services.engine import (
    EngineExecutable,
    EngineLoader,
    EngineOptions,
    EngineRecovery,
    LoadedEngine,
    MoveCalculator,
    PositionAnalyzer,
)
from strikechess.services.game import CurrentGame
from strikechess.services.openings import OpeningBook
from strikechess.services.players import EnginePlayer, PlayerNames
from strikechess.services.timer import GameTimer


class ServiceProvider:
    """Provider for services shared by parts of UI."""

    def __init__(self, app: AppManager, settings: SettingsManager) -> None:
        self.settings: SettingsManager = settings

        engine_options: EngineOptions = EngineOptions(self.settings)
        self.engine_loader: EngineLoader = EngineLoader(engine_options)
        self.loaded_engine: LoadedEngine = LoadedEngine(engine_options)
        self.engine_recovery: EngineRecovery = EngineRecovery(
            self.loaded_engine,
            self.engine_loader,
        )

        with suppress(EngineError):
            self.loaded_engine.use(self.engine_loader.load(EngineExecutable.stockfish()))

        self.current_game: CurrentGame = CurrentGame()
        self.game_timer: GameTimer = GameTimer(self.current_game, self.settings)
        self.move_calculator: MoveCalculator = MoveCalculator(self.loaded_engine, self.settings)
        self.opening_book: OpeningBook = OpeningBook()
        self.player_names: PlayerNames = PlayerNames(self.loaded_engine, self.settings)
        self.position_analyzer: PositionAnalyzer = PositionAnalyzer(self.loaded_engine)

        self.engine_player: EnginePlayer = EnginePlayer(
            self.current_game,
            self.game_timer,
            self.loaded_engine,
            self.move_calculator,
            self.position_analyzer,
            self.settings,
        )

        self._connect_signals_to_slots(app)

    def _connect_signals_to_slots(self, app: AppManager) -> None:
        """Connect `app` and services that do not know each other."""
        app.aboutToQuit.connect(self.loaded_engine.unload)
        app.launched.connect(self.engine_player.request_move)

        self.current_game.position_changed.connect(self.position_analyzer.stop)

        self.position_analyzer.started.connect(self.game_timer.stop)
        self.position_analyzer.stopped.connect(self.game_timer.start)

        self.settings.engine_changed.connect(self.loaded_engine.configure)
