from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt, Slot


class TableModel(QAbstractTableModel):
    """Model for moves in Standard Algebraic Notation (SAN)."""

    def __init__(self, game: CurrentGame) -> None:
        super().__init__()

        self._game: CurrentGame = game

        self._game.moves_changed.connect(self.notify_views)

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> str | None:
        """Get SAN representation for move at `index`."""
        if role == Qt.ItemDataRole.DisplayRole:
            move_index: int = 2 * index.row() + index.column()

            if 0 <= move_index < len(self._game.history.san_moves):
                return self._game.history.san_moves[move_index]

        return None

    def flags(self, index: QModelIndex | QPersistentModelIndex) -> Qt.ItemFlag:
        """Get item flags based on whether `index` holds move."""
        if self.data(index) is None:
            return Qt.ItemFlag.NoItemFlags

        return Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex = QModelIndex()) -> int:
        """Get calculated row count needed for White/Black moves."""
        return (len(self._game.history.san_moves) + 1) // 2

    def columnCount(self, parent: QModelIndex | QPersistentModelIndex = QModelIndex()) -> int:
        """Get fixed two column count needed for White/Black moves."""
        return 2

    def headerData(
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> int | str | None:
        """Get numbers for rows and player labels for columns."""
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return [self.tr("White"), self.tr("Black")][section]

            return section + self._game.history.first_move_number

        return None

    @Slot()
    def notify_views(self) -> None:
        """Notify views of model changes."""
        self.layoutAboutToBeChanged.emit()
        self.layoutChanged.emit()
