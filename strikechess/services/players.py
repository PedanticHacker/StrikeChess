from dataclasses import replace

from PySide6.QtCore import QObject, Signal, Slot

from strikechess.services.engine import CalculatedMove, EngineTask


class Player(QObject):
    """Player for human or engine, playing moves in game."""

    def __init__(self, game: CurrentGame, game_timer: GameTimer) -> None:
        super().__init__()

        self._game: CurrentGame = game
        self._game_timer: GameTimer = game_timer

    def play(self, move: Move) -> None:
        """Play `move` if legal and time has not expired."""
        if not self._game.position.is_legal(move):
            return

        self._game_timer.stop()

        if not self._game.is_over():
            self._game_timer.add_increment()
            self._game.push(move)


class EnginePlayer(Player):
    """Player for engine, asked for move when it is on turn."""

    def __init__(
        self,
        game: CurrentGame,
        game_timer: GameTimer,
        engine: LoadedEngine,
        move_calculator: MoveCalculator,
        position_analyzer: PositionAnalyzer,
        settings: SettingsManager,
    ) -> None:
        super().__init__(game, game_timer)

        self._engine: LoadedEngine = engine
        self._move_calculator: MoveCalculator = move_calculator
        self._position_analyzer: PositionAnalyzer = position_analyzer
        self._settings: SettingsManager = settings

        self._engine.loaded.connect(self.request_move)

        self._game.ended.connect(self.stop_ponder)
        self._game.move_requested.connect(self.request_move)
        self._game.moves_changed.connect(self._move_calculator.stop)
        self._game.started.connect(self.stop_ponder)

        self._move_calculator.move_calculated.connect(self.play_calculated_move)

        self._settings.colors_swapped.connect(self.request_move)

    def force_move(self) -> None:
        """Force engine to play move on current turn."""
        self._position_analyzer.stop()
        self._calculate_move()

    @Slot()
    def request_move(self) -> None:
        """Request move if engine is on turn."""
        is_engine_on_turn: bool = self._game.position.turn == self._settings.engine.is_white

        if is_engine_on_turn and self._game.can_continue():
            self._calculate_move()

    @Slot(CalculatedMove)
    def play_calculated_move(self, calculated_move: CalculatedMove) -> None:
        """Play `calculated_move` unless position has changed."""
        has_position_changed: bool = calculated_move.fen != self._game.position.fen()

        if has_position_changed or self._game.is_over():
            self.request_move()
            self.stop_ponder()
            return

        self.play(calculated_move.move)

    @Slot()
    def stop_ponder(self) -> None:
        """Stop engine from pondering unless it has other work."""
        if not self._move_calculator.is_active and not self._position_analyzer.is_active:
            self._engine.stop_ponder()

    def _calculate_move(self) -> None:
        """Have engine calculate move unless game is over."""
        if not self._engine.is_loaded() or self._game.is_over():
            return

        if not self._move_calculator.is_active:
            self._move_calculator.start(EngineTask.from_game(self._game, self._game_timer.limit()))


class HumanPlayer(Player):
    """Player for human, moving own pieces."""

    def __init__(
        self,
        game: CurrentGame,
        game_timer: GameTimer,
        engine: LoadedEngine,
        settings: SettingsManager,
        select_promotion: Callable[[Color], PieceType | None],
    ) -> None:
        super().__init__(game, game_timer)

        self._engine: LoadedEngine = engine
        self._select_promotion: Callable[[Color], PieceType | None] = select_promotion
        self._settings: SettingsManager = settings

    def can_move(self, piece: Piece) -> bool:
        """Return True if `piece` belongs to human in ongoing game."""
        if self._game.is_over():
            return False

        is_engine_piece: bool = piece.color == self._settings.engine.is_white
        return not (self._engine.is_loaded() and is_engine_piece)

    def play(self, move: Move) -> None:
        """Play `move` with promotion piece that human selects."""
        if move.promotion is not None:
            promotion: PieceType | None = self._select_promotion(self._game.position.turn)

            if promotion is None or self._game.is_over():
                return

            move = replace(move, promotion=promotion)

        super().play(move)


class PlayerNames(QObject):
    """Names for both players, based on color of engine."""

    changed: ClassVar[Signal] = Signal()

    def __init__(self, engine: LoadedEngine, settings: SettingsManager) -> None:
        super().__init__()

        self._engine: LoadedEngine = engine
        self._settings: SettingsManager = settings

        self._engine.loaded.connect(self.changed)
        self._engine.unloaded.connect(self.changed)

        self._settings.colors_swapped.connect(self.changed)
        self._settings.human_changed.connect(self.changed)

    def name(self, player_color: Color) -> str:
        """Get name of `player_color`, or no text if missing."""
        if player_color == self._settings.engine.is_white:
            return self._engine.name

        return self._settings.human.name
