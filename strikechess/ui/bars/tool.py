from PySide6.QtGui import QColor
from PySide6.QtWidgets import QToolBar

from strikechess.utils import create_color_property, create_tinted_icon


class ToolBar(QToolBar):
    """Immovable tool bar with visually separated buttons."""

    disabled_icon_color: ClassVar[Property] = create_color_property("_disabled_icon_color")
    icon_color: ClassVar[Property] = create_color_property("_icon_color")

    def __init__(self, main_window: MainWindow) -> None:
        super().__init__(main_window)

        self._disabled_icon_color: QColor = QColor()
        self._icon_color: QColor = QColor()

        self.setMovable(False)
        self.setWindowTitle(self.tr("Tool bar"))
        self.toggleViewAction().setVisible(False)

        self.addAction(main_window.quit_action)
        self.addSeparator()

        self.addAction(main_window.new_game_action)
        self.addAction(main_window.load_from_pgn_action)
        self.addAction(main_window.save_as_pgn_action)
        self.addSeparator()

        self.addAction(main_window.flip_action)
        self.addAction(main_window.play_move_now_action)
        self.addSeparator()

        self.addAction(main_window.start_analysis_action)
        self.addAction(main_window.stop_analysis_action)
        self.addSeparator()

        self.addAction(main_window.load_engine_action)
        self.addAction(main_window.unload_engine_action)
        self.addSeparator()

        self.addAction(main_window.show_settings_dialog_action)
        self.addAction(main_window.about_action)

        self._icons: dict[QAction, QIcon] = {
            action: action.icon() for action in self.actions() if not action.isSeparator()
        }

    def tint_icons(self) -> None:
        """Tint icons in colors of current theme."""
        for action, icon in self._icons.items():
            action.setIcon(create_tinted_icon(icon, self._icon_color, self._disabled_icon_color))
