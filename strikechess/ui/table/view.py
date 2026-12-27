from PySide6.QtCore import QModelIndex, Qt, QTimer, Signal, Slot
from PySide6.QtWidgets import QAbstractItemView, QHeaderView, QTableView

ScrollingDistancePerMove: Final[int] = 40
ScrollingThrottleIntervalInMilliseconds: Final[int] = 180


class TableView(QTableView):
    """View showing moves and allowing move selection."""

    move_selected: ClassVar[Signal] = Signal(int)

    def __init__(self, table_model: TableModel) -> None:
        super().__init__()

        self._scrolling_distance: int = 0

        self._scrolling_throttle_timer: QTimer = QTimer(self)
        self._scrolling_throttle_timer.setInterval(ScrollingThrottleIntervalInMilliseconds)
        self._scrolling_throttle_timer.setSingleShot(True)

        self.setModel(table_model)

        self.model().layoutChanged.connect(self.scrollToBottom)
        self.selectionModel().currentChanged.connect(self.send_selected_move)

        self.setFixedWidth(200)
        self.setShowGrid(False)

        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)

    @property
    def current_move(self) -> int:
        """Index of currently selected move, or -1 if none."""
        current_model_index: QModelIndex = self.currentIndex()

        if not current_model_index.isValid():
            return -1

        return 2 * current_model_index.row() + current_model_index.column()

    @property
    def previous_model_index(self) -> QModelIndex:
        """Model index of previous move, if any."""
        previous_row, previous_column = divmod(self.current_move - 1, 2)
        return self.model().index(previous_row, previous_column)

    @property
    def next_model_index(self) -> QModelIndex:
        """Model index of next move, if any."""
        next_row, next_column = divmod(self.current_move + 1, 2)
        next_model_index: QModelIndex = self.model().index(next_row, next_column)

        if next_model_index.data() is not None:
            return next_model_index

        return QModelIndex()

    def select_last_move(self) -> None:
        """Select last move, if any, and send its index."""
        last_row: int = self.model().rowCount() - 1
        last_column: int = 1 if self.model().index(last_row, 1).data() is not None else 0
        last_model_index: QModelIndex = self.model().index(last_row, last_column)

        if last_model_index == self.currentIndex():
            self.send_selected_move()

        self.setCurrentIndex(last_model_index)

    def select_previous_move(self) -> None:
        """Select previous move, if any."""
        if self.current_move == 0 and self.model().index(0, 0).data() == "...":
            return

        self.setCurrentIndex(self.previous_model_index)

    def select_next_move(self) -> None:
        """Select next move, if any."""
        next_model_index: QModelIndex = self.next_model_index

        if next_model_index.isValid():
            self.setCurrentIndex(next_model_index)

    def select_move_by_scrolling(self, event: QWheelEvent) -> None:
        """Select previous or next move based on `event`."""
        if event.isBeginEvent():
            self._scrolling_distance = 0

        if self._scrolling_throttle_timer.isActive():
            return

        self._scrolling_distance += event.angleDelta().y()

        if abs(self._scrolling_distance) < ScrollingDistancePerMove:
            return

        if self._scrolling_distance > 0:
            self.select_previous_move()
        else:
            self.select_next_move()

        self._scrolling_distance = 0
        self._scrolling_throttle_timer.start()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Select move using left/right arrow keys."""
        if event.key() == Qt.Key.Key_Left:
            self.select_previous_move()
        elif event.key() == Qt.Key.Key_Right:
            self.select_next_move()
        else:
            event.ignore()

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Ignore `event` to prevent scrolling without selection."""
        event.ignore()

    @Slot()
    def send_selected_move(self) -> None:
        """Send index of currently selected move."""
        self.move_selected.emit(self.current_move)
