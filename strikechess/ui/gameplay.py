from chess import BLACK, WHITE
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtWidgets import QGridLayout, QWidget

from strikechess.ui.board import MoveArrow, PieceDragger, SvgBoard
from strikechess.ui.table import TableModel, TableView
from strikechess.ui.widgets import (
    ChessClock,
    EvaluationBar,
    FenApplier,
    FenEditor,
    NameLabel,
    NotificationsLabel,
    VariationLabel,
)

ScrollingThrottleIntervalInMilliseconds: Final[int] = 180


class GameplayArea(QWidget):
    """Area for gameplay with board and other widgets."""

    def __init__(
        self,
        services: ServiceProvider,
        board_orientation: BoardOrientation,
        new_game_dialog: NewGameDialog,
        human_player: HumanPlayer,
    ) -> None:
        super().__init__()

        self._board: SvgBoard = SvgBoard(
            services.current_game,
            board_orientation,
            MoveArrow(services.current_game, services.position_analyzer),
            PieceDragger(services.current_game, human_player),
        )
        self._clocks: dict[Color, ChessClock] = {
            color: ChessClock(countdown)
            for color, countdown in services.game_timer.countdowns.items()
        }
        self._evaluation_bar: EvaluationBar = EvaluationBar(
            board_orientation,
            services.position_analyzer,
        )
        self._fen_applier: FenApplier = FenApplier(services.current_game, new_game_dialog)
        self._fen_editor: FenEditor = FenEditor(services.current_game)
        self._name_labels: dict[Color, NameLabel] = {
            color: NameLabel(color, services.player_names) for color in (BLACK, WHITE)
        }
        self._notifications_label: NotificationsLabel = NotificationsLabel(
            services.current_game,
            services.move_calculator,
            services.position_analyzer,
        )
        self._table_view: TableView = TableView(TableModel(services.current_game))
        self._variation_label: VariationLabel = VariationLabel(services.position_analyzer)

        self._scrolling_throttle_timer: QTimer = QTimer(self)
        self._scrolling_throttle_timer.setInterval(ScrollingThrottleIntervalInMilliseconds)
        self._scrolling_throttle_timer.setSingleShot(True)

        self._create_layout()
        self.place_player_widgets(board_orientation.is_white_at_bottom)

        board_orientation.changed.connect(self.place_player_widgets)

        self._fen_applier.declined.connect(self._fen_editor.show_fen)
        self._fen_applier.declined.connect(self._table_view.setFocus)
        self._fen_editor.fen_entered.connect(self._fen_applier.apply)

        services.current_game.position_changed.connect(self._table_view.setFocus)

        self._table_view.move_selected.connect(services.current_game.go_to_move)

    @Slot(bool)
    def place_player_widgets(self, is_white_at_bottom: bool) -> None:
        """Place clocks and names based on `is_white_at_bottom`."""
        bottom_color: Color = is_white_at_bottom
        top_color: Color = not is_white_at_bottom

        self._grid_layout.addWidget(self._clocks[top_color], 1, 1)
        self._grid_layout.addWidget(self._name_labels[top_color], 2, 1)
        self._grid_layout.addWidget(self._clocks[bottom_color], 4, 1)
        self._grid_layout.addWidget(self._name_labels[bottom_color], 5, 1)

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Select previous or next move based on scrolling `event`."""
        if event.angleDelta().y() == 0:
            return

        if event.phase() == Qt.ScrollPhase.ScrollMomentum:
            return

        if self._scrolling_throttle_timer.isActive():
            return

        if event.angleDelta().y() > 0:
            self._table_view.select_previous_move()
        else:
            self._table_view.select_next_move()

        self._scrolling_throttle_timer.start()

    def _create_layout(self) -> None:
        """Create grid layout with fixed widget placement."""
        self._grid_layout: QGridLayout = QGridLayout()

        self._grid_layout.addWidget(self._evaluation_bar, 1, 2, 4, 1)
        self._grid_layout.addWidget(self._board, 1, 3, 4, 1)
        self._grid_layout.addWidget(self._table_view, 1, 4, 4, 1)
        self._grid_layout.addWidget(self._variation_label, 3, 1)
        self._grid_layout.addWidget(self._fen_editor, 5, 3)
        self._grid_layout.addWidget(self._notifications_label, 5, 4)

        self._grid_layout.setColumnStretch(0, 1)
        self._grid_layout.setColumnStretch(5, 1)
        self._grid_layout.setRowStretch(3, 1)

        self.setLayout(self._grid_layout)
