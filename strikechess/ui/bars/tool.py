from PySide6.QtGui import QColor
from PySide6.QtWidgets import QToolBar

from strikechess.ui.icons import IconColors
from strikechess.ui.themes import create_color_property


class ToolBar(QToolBar):
    """Immovable tool bar for visually separated buttons."""

    disabled_icon_color: ClassVar[Property] = create_color_property("_disabled_icon_color")
    icon_color: ClassVar[Property] = create_color_property("_icon_color")

    def __init__(self, parent: QWidget, actions: ActionCollection) -> None:
        super().__init__(parent)

        self._disabled_icon_color: QColor = QColor()
        self._icon_color: QColor = QColor()

        self.setMovable(False)
        self.setWindowTitle(self.tr("Tool bar"))
        self.toggleViewAction().setVisible(False)

        self.addAction(actions.quit)
        self.addSeparator()

        self.addAction(actions.new_game)
        self.addAction(actions.load_game)
        self.addAction(actions.save_game)
        self.addSeparator()

        self.addAction(actions.flip_board)
        self.addAction(actions.play_move_now)
        self.addSeparator()

        self.addAction(actions.start_analysis)
        self.addAction(actions.stop_analysis)
        self.addSeparator()

        self.addAction(actions.load_engine)
        self.addAction(actions.unload_engine)
        self.addSeparator()

        self.addAction(actions.settings)
        self.addAction(actions.about)

        self._icons: dict[QAction, QIcon] = {
            action: action.icon() for action in self.actions() if not action.isSeparator()
        }

    def colorize_icons(self) -> None:
        """Colorize icons to match applied theme."""
        icon_colors: IconColors = IconColors(self._icon_color, self._disabled_icon_color)

        for action, icon in self._icons.items():
            action.setIcon(icon_colors.apply_to(icon))
