from chess import BLACK, WHITE, Color, Move
from PySide6.QtCore import Signal, Slot
from PySide6.QtWidgets import QGridLayout, QLabel, QWidget

from strikechess.ui.dialogs import PromotionDialog
from strikechess.ui.engine import EngineAnalysis
from strikechess.ui.sounds import SoundPlayer
from strikechess.ui.table import TableModel, TableView
from strikechess.ui.widgets import ChessClock, EvaluationBar, FenEditor, NameLabel, SvgBoard
from strikechess.utils import ask_question


class GameplayArea(QWidget):
    """Area running gameplay and holding board with related widgets."""

    position_shown: ClassVar[Signal] = Signal()
    state_changed: ClassVar[Signal] = Signal()

    def __init__(self, game: GameService, engine: EngineService, settings: SettingsService) -> None:
        super().__init__()

        self._engine: EngineService = engine
        self._game: GameService = game
        self._settings: SettingsService = settings

        self._sound_player: SoundPlayer = SoundPlayer(self._game)

        self._black_clock: ChessClock = ChessClock(BLACK, self._game, self._settings)
        self._black_name_label: NameLabel = NameLabel()
        self._board: SvgBoard = SvgBoard(self._game, self._engine, self._settings)
        self._evaluation_bar: EvaluationBar = EvaluationBar()
        self._fen_editor: FenEditor = FenEditor(self._game)
        self._table_model: TableModel = TableModel(self._game)
        self._table_view: TableView = TableView(self._table_model)
        self._white_clock: ChessClock = ChessClock(WHITE, self._game, self._settings)
        self._white_name_label: NameLabel = NameLabel()

        self._engine_analysis_label: QLabel = QLabel()
        self._engine_analysis_label.setFixedWidth(200)
        self._engine_analysis_label.setObjectName("engineAnalysis")

        self._notifications_label: QLabel = QLabel()
        self._notifications_label.setFixedHeight(24)
        self._notifications_label.setObjectName("notifications")

        self.engine_analysis: EngineAnalysis = EngineAnalysis(
            self._game,
            self._engine,
            self._board,
            self._evaluation_bar,
            self._notifications_label,
            self._engine_analysis_label,
        )

        self._create_layout()
        self._connect_signals_to_slots()

        self.orient_for_human()
        self.show_player_names()

    def apply_saved_settings(self) -> None:
        """Apply saved settings to gameplay area."""
        if not self._game.is_in_progress():
            self._black_clock.reset()
            self._white_clock.reset()

        self.request_engine_move()
        self.show_player_names()

    def flip(self) -> None:
        """Flip orientation of board and board-related widgets."""
        self._orient_widgets(not self._board.is_white_at_bottom)

    def force_engine_move(self) -> None:
        """Force engine to play move on current turn."""
        self.engine_analysis.stop()
        self._calculate_engine_move()

    def offer_new_game(self) -> None:
        """Start new game, prompt if game is in progress."""
        if self._game.is_in_progress():
            if not ask_question(
                self,
                self.tr("New Game"),
                self.tr("You will lose the current game.\nStart a new game anyway?"),
            ):
                return

        self._game.reset()
        self.reset_ui_state()

        self.orient_for_human()

    def orient_for_human(self) -> None:
        """Place human at bottom and engine at top."""
        self._orient_widgets(not self._settings.value("engine", "is_white"))

    def select_move_by_scrolling(self, scrolling_step: int) -> None:
        """Select previous or next move based on `scrolling_step`."""
        self._table_view.select_move_by_scrolling(scrolling_step)

    @Slot(str)
    def apply_validated_fen(self, fen: str) -> None:
        """Apply position from `fen`, prompt if game is in progress."""
        if self._game.is_in_progress():
            if not ask_question(
                self,
                self.tr("Apply FEN"),
                self.tr("You will lose the current game.\nApply the FEN anyway?"),
            ):
                self._fen_editor.show_fen()
                self._table_view.setFocus()
                return

        self._game.reset(fen)
        self.reset_ui_state()

    @Slot(Color)
    def expire_clock_for(self, player_color: Color) -> None:
        """End game when clock of `player_color` expires."""
        self._game.end_by_clock(player_color)
        self.show_result()

        self._engine.stop_ponder()

        self._board.stop_dragging()

        self._sound_player.play_game_over()

        self.state_changed.emit()

    @Slot(Move, str)
    def play_engine_move(self, move: Move, fen: str) -> None:
        """Play engine's `move` if current position matches `fen`."""
        if self._game.fen != fen or self._game.is_over_by_result():
            self.state_changed.emit()

            self.request_engine_move()
            self._engine.stop_ponder()
            return

        self._play_move(move)

    @Slot(Move)
    def play_human_move(self, move: Move) -> None:
        """Play human's `move`, offering promotion pieces if needed."""
        if move.promotion is not None:
            promotion_dialog: PromotionDialog = PromotionDialog(self, self._game.turn)
            promotion_dialog.exec()
            promotion_dialog.deleteLater()

            move.promotion = promotion_dialog.piece_type

            if move.promotion is None or self._game.is_over_by_result():
                return

        self._play_move(move)

    @Slot()
    def request_engine_move(self) -> None:
        """Request engine move if engine is on turn."""
        is_engine_to_move: bool = self._game.turn == self._settings.value("engine", "is_white")

        if is_engine_to_move and not self._game.is_viewing_history():
            self._calculate_engine_move()

    @Slot()
    def reset_ui_state(self) -> None:
        """Reset UI to default state for current game."""
        self._black_clock.reset()
        self._white_clock.reset()

        self._engine.stop_thinking()
        self._engine.stop_ponder()

        self._update_ui_state()

    @Slot()
    def show_player_names(self) -> None:
        """Show each player's name, or color if name is missing."""
        engine_name: str = self._engine.name
        human_name: str = self._settings.value("human", "name")
        is_engine_white: bool = self._settings.value("engine", "is_white")

        black_name: str = human_name if is_engine_white else engine_name
        white_name: str = engine_name if is_engine_white else human_name

        self._black_name_label.show_name(black_name or self.tr("Black"))
        self._white_name_label.show_name(white_name or self.tr("White"))

    @Slot()
    def show_result(self) -> None:
        """Show game result, or nothing if game is not over."""
        is_over_by_clock: bool = self._game.is_over_by_clock()

        messages: dict[str, str] = {
            "0-1": self.tr("Black wins on time") if is_over_by_clock else self.tr("Black wins"),
            "1-0": self.tr("White wins on time") if is_over_by_clock else self.tr("White wins"),
            "1/2-1/2": self.tr("Draw"),
        }
        self._notifications_label.setText(messages.get(self._game.result, ""))

    @Slot(int)
    def show_selected_move(self, move_index: int) -> None:
        """Show position after move at `move_index`."""
        was_viewing_history: bool = self._game.is_viewing_history()

        self._game.set_position_after(move_index)

        if self._game.is_viewing_history():
            self.stop_clock()

        self.engine_analysis.stop()

        self._fen_editor.show_fen()
        self._table_view.setFocus()

        self._board.set_last_move_arrow()

        self.show_result()

        self.position_shown.emit()
        self.state_changed.emit()

        if was_viewing_history and not self._game.is_viewing_history():
            self.start_clock()
            self.request_engine_move()

    @Slot()
    def start_clock(self) -> None:
        """Start clock countdown for player on turn."""
        if not self._game.move_stack:
            return

        if self._game.is_over_by_result() or self._game.is_viewing_history():
            return

        if self._game.turn == WHITE:
            self._white_clock.start_countdown()
        else:
            self._black_clock.start_countdown()

    @Slot()
    def stop_clock(self) -> None:
        """Stop countdown of any running clock."""
        self._black_clock.stop_countdown()
        self._white_clock.stop_countdown()

    def showEvent(self, event: QShowEvent) -> None:
        """Request engine move when gameplay area is shown."""
        self.request_engine_move()

    def _calculate_engine_move(self) -> None:
        """Have engine calculate move unless game is over."""
        if not self._engine.is_loaded() or self._game.is_over_by_result():
            return

        self._notifications_label.setText(self.tr("Thinking..."))

        if self._engine.is_thinking:
            return

        self._engine.calculate_move(
            black_increment=self._black_clock.increment,
            black_time=self._black_clock.time,
            board=self._game.board_copy(),
            game_identity=self._game.identity,
            white_increment=self._white_clock.increment,
            white_time=self._white_clock.time,
        )

        self.state_changed.emit()

    def _connect_signals_to_slots(self) -> None:
        """Connect clock, engine, and widget signals to slots."""
        self._black_clock.expired.connect(self.expire_clock_for)
        self._white_clock.expired.connect(self.expire_clock_for)

        self._engine.move_calculated.connect(self.play_engine_move)

        self.engine_analysis.started.connect(self.stop_clock)
        self.engine_analysis.started.connect(self.state_changed)

        self.engine_analysis.stopped.connect(self.show_result)
        self.engine_analysis.stopped.connect(self.start_clock)
        self.engine_analysis.stopped.connect(self.state_changed)

        self._board.piece_dropped.connect(self.play_human_move)
        self._fen_editor.fen_validated.connect(self.apply_validated_fen)
        self._table_view.move_selected.connect(self.show_selected_move)

    def _create_layout(self) -> None:
        """Create grid layout with fixed widget placement."""
        self._grid_layout: QGridLayout = QGridLayout()

        self._grid_layout.addWidget(self._evaluation_bar, 1, 2, 4, 1)
        self._grid_layout.addWidget(self._board, 1, 3, 4, 1)
        self._grid_layout.addWidget(self._table_view, 1, 4, 4, 1)
        self._grid_layout.addWidget(self._engine_analysis_label, 3, 1)
        self._grid_layout.addWidget(self._fen_editor, 5, 3)
        self._grid_layout.addWidget(self._notifications_label, 5, 4)

        self._grid_layout.setColumnStretch(0, 1)
        self._grid_layout.setColumnStretch(5, 1)
        self._grid_layout.setRowStretch(3, 1)

        self.setLayout(self._grid_layout)

    def _orient_widgets(self, is_white_at_bottom: bool) -> None:
        """Orient board widgets based on `is_white_at_bottom`."""
        self._board.set_orientation(is_white_at_bottom)
        self._evaluation_bar.invert_fill(is_white_at_bottom)

        self._place_player_widgets(is_white_at_bottom)

    def _place_player_widgets(self, is_white_at_bottom: bool) -> None:
        """Place clocks and names based on `is_white_at_bottom`."""
        self._grid_layout.removeWidget(self._black_clock)
        self._grid_layout.removeWidget(self._black_name_label)
        self._grid_layout.removeWidget(self._white_clock)
        self._grid_layout.removeWidget(self._white_name_label)

        if is_white_at_bottom:
            self._grid_layout.addWidget(self._black_clock, 1, 1)
            self._grid_layout.addWidget(self._black_name_label, 2, 1)
            self._grid_layout.addWidget(self._white_clock, 4, 1)
            self._grid_layout.addWidget(self._white_name_label, 5, 1)
        else:
            self._grid_layout.addWidget(self._white_clock, 1, 1)
            self._grid_layout.addWidget(self._white_name_label, 2, 1)
            self._grid_layout.addWidget(self._black_clock, 4, 1)
            self._grid_layout.addWidget(self._black_name_label, 5, 1)

    def _play_move(self, move: Move) -> None:
        """Play `move` and update UI state."""
        if not self._game.is_legal(move):
            return

        self.stop_clock()

        if self._game.is_over_by_result():
            return

        self._sound_player.play(move)

        self._game.push(move)

        if self._game.turn == WHITE:
            self._black_clock.add_increment()
        else:
            self._white_clock.add_increment()

        self._engine.stop_thinking()

        self._update_ui_state()

    def _update_ui_state(self) -> None:
        """Update UI to reflect current game state."""
        self._table_model.notify_views()
        self._table_view.select_last_move()

        if self._game.is_over_by_result():
            self._engine.stop_ponder()

            self._board.stop_dragging()
            return

        self.start_clock()
        self.request_engine_move()
