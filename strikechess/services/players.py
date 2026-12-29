from dataclasses import replace

from PySide6.QtCore import QObject, Signal, Slot

from strikechess.services.engine import CalculatedMove, EngineTask


class Player(QObject):
    """Human or engine that plays moves in game."""

    def __init__(self, game: Game, timekeeper: Timekeeper) -> None:
        super().__init__()

        self._game: Game = game
        self._timekeeper: Timekeeper = timekeeper

    def play(self, move: Move) -> None:
        """Play `move` if legal and time has not expired."""
        if not self._game.position.is_legal(move):
            return

        self._timekeeper.stop()

        if not self._game.is_over_by_result():
            self._timekeeper.add_increment()
            self._game.push(move)


class EnginePlayer(Player):
    """Engine as player, asked for move when it is on turn."""

    move_requested: ClassVar[Signal] = Signal()

    def __init__(
        self,
        game: Game,
        timekeeper: Timekeeper,
        engine: Engine,
        move_calculator: MoveCalculator,
        position_analyzer: PositionAnalyzer,
        settings: SettingsService,
    ) -> None:
        super().__init__(game, timekeeper)

        self._engine: Engine = engine
        self._move_calculator: MoveCalculator = move_calculator
        self._position_analyzer: PositionAnalyzer = position_analyzer
        self._settings: SettingsService = settings

        self._engine.loaded.connect(self.request_move)

        self._game.ended.connect(self.stop_ponder)
        self._game.move_awaited.connect(self.request_move)
        self._game.moves_changed.connect(self._move_calculator.stop)
        self._game.started.connect(self.stop_ponder)

        self._move_calculator.move_calculated.connect(self.play_calculated_move)

        self._settings.colors_swapped.connect(self.request_move)

    def force_move(self) -> None:
        """Force engine to calculate move on current turn."""
        self._position_analyzer.stop()

        if not self._engine.is_loaded() or self._game.is_over_by_result():
            return

        if not self._move_calculator.is_active:
            self._move_calculator.start(EngineTask.from_game(self._game, self._timekeeper.limit()))

        self.move_requested.emit()

    @Slot()
    def request_move(self) -> None:
        """Request move if engine is on turn."""
        is_engine_on_turn: bool = self._game.position.turn == self._settings.engine.is_white

        if is_engine_on_turn and self._game.is_awaiting_move():
            self.force_move()

    @Slot(CalculatedMove)
    def play_calculated_move(self, calculated_move: CalculatedMove) -> None:
        """Play `calculated_move` if its position is still current."""
        if calculated_move.fen != self._game.position.fen() or self._game.is_over_by_result():
            self.request_move()
            self.stop_ponder()
            return

        self.play(calculated_move.move)

    @Slot()
    def stop_ponder(self) -> None:
        """Stop engine from pondering unless it has other work."""
        if not self._move_calculator.is_active and not self._position_analyzer.is_active:
            self._engine.stop_ponder()


class HumanPlayer(Player):
    """Human as player, moving own pieces."""

    def __init__(
        self,
        game: Game,
        timekeeper: Timekeeper,
        engine: Engine,
        settings: SettingsService,
        select_promotion: Callable[[Color], PieceType | None],
    ) -> None:
        super().__init__(game, timekeeper)

        self._engine: Engine = engine
        self._select_promotion: Callable[[Color], PieceType | None] = select_promotion
        self._settings: SettingsService = settings

    def can_move(self, piece: Piece) -> bool:
        """Return True if `piece` belongs to human in ongoing game."""
        if self._game.is_over_by_result():
            return False

        is_engine_piece: bool = piece.color == self._settings.engine.is_white
        return not (self._engine.is_loaded() and is_engine_piece)

    def play(self, move: Move) -> None:
        """Play `move` with promotion piece that human selects."""
        if move.promotion is not None:
            promotion: PieceType | None = self._select_promotion(self._game.position.turn)

            if promotion is None or self._game.is_over_by_result():
                return

            move = replace(move, promotion=promotion)

        super().play(move)


class PlayerNames(QObject):
    """Names of players, based on color of engine."""

    changed: ClassVar[Signal] = Signal()

    def __init__(self, engine: Engine, settings: SettingsService) -> None:
        super().__init__()

        self._engine: Engine = engine
        self._settings: SettingsService = settings

        self._engine.loaded.connect(self.changed)
        self._engine.unloaded.connect(self.changed)

        self._settings.colors_swapped.connect(self.changed)
        self._settings.human_changed.connect(self.changed)

    def name(self, player_color: Color) -> str:
        """Get name of `player_color`, or no text if missing."""
        if player_color == self._settings.engine.is_white:
            return self._engine.name

        return self._settings.human.name
