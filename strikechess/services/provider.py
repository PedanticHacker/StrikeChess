from contextlib import suppress

from chess.engine import EngineError

from strikechess.services.engine import (
    Engine,
    EngineExecutable,
    EngineLoader,
    EngineOptions,
    EngineRecovery,
    MoveCalculator,
    PositionAnalyzer,
)
from strikechess.services.game import Game, Timekeeper
from strikechess.services.openings import OpeningBook
from strikechess.services.players import EnginePlayer, PlayerNames


class ServiceProvider:
    """Provider of services that parts of UI share."""

    def __init__(self, app: App, settings: SettingsService) -> None:
        self.settings: SettingsService = settings

        engine_options: EngineOptions = EngineOptions(self.settings)
        self.engine: Engine = Engine(engine_options)
        self.engine_loader: EngineLoader = EngineLoader(engine_options)
        self.engine_recovery: EngineRecovery = EngineRecovery(self.engine, self.engine_loader)

        with suppress(EngineError):
            self.engine.use(self.engine_loader.load(EngineExecutable.stockfish()))

        self.game: Game = Game()
        self.move_calculator: MoveCalculator = MoveCalculator(self.engine, self.settings)
        self.opening_book: OpeningBook = OpeningBook()
        self.player_names: PlayerNames = PlayerNames(self.engine, self.settings)
        self.position_analyzer: PositionAnalyzer = PositionAnalyzer(self.engine)
        self.timekeeper: Timekeeper = Timekeeper(self.game, self.settings)

        self.engine_player: EnginePlayer = EnginePlayer(
            self.game,
            self.timekeeper,
            self.engine,
            self.move_calculator,
            self.position_analyzer,
            self.settings,
        )

        self._connect_signals_to_slots(app)

    def _connect_signals_to_slots(self, app: App) -> None:
        """Connect `app` and services that do not know each other."""
        app.aboutToQuit.connect(self.engine.unload)
        app.launched.connect(self.engine_player.request_move)

        self.game.position_changed.connect(self.position_analyzer.stop)

        self.position_analyzer.started.connect(self.timekeeper.stop)
        self.position_analyzer.stopped.connect(self.timekeeper.start)

        self.settings.engine_changed.connect(self.engine.configure)
