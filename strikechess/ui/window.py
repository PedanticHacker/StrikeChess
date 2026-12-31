from functools import partial

from PySide6.QtCore import Slot
from PySide6.QtWidgets import QMainWindow

from strikechess.services.players import HumanPlayer
from strikechess.ui.actions import ActionCollection
from strikechess.ui.bars import MenuBar, StatusBar, ToolBar
from strikechess.ui.board import BoardOrientation
from strikechess.ui.dialogs import (
    EngineFailureWarning,
    FileManager,
    MessageDialog,
    NewGameDialog,
    PromotionDialog,
)
from strikechess.ui.gameplay import GameplayArea
from strikechess.ui.menus import LanguageMenu, ThemeMenu
from strikechess.ui.sounds import SoundEffectPlayer
from strikechess.ui.themes import Themes


class MainWindow(QMainWindow):
    """Main window for menus, bars, and gameplay area."""

    def __init__(self, services: ServiceProvider) -> None:
        super().__init__()

        self._services: ServiceProvider = services

        self._board_orientation: BoardOrientation = BoardOrientation(self._services.settings)
        self._message_dialog: MessageDialog = MessageDialog(self)

        self._engine_failure_warning: EngineFailureWarning = EngineFailureWarning(
            self._services.engine_recovery,
            self._message_dialog,
        )
        self._new_game_dialog: NewGameDialog = NewGameDialog(
            self._services.current_game,
            self._message_dialog,
        )
        self._sound_effect_player: SoundEffectPlayer = SoundEffectPlayer(
            self._services.current_game,
            self._services.game_timer,
        )

        self._create_actions()
        self._create_gameplay_area()
        self._create_menu_bar()
        self._create_status_bar()
        self._create_tool_bar()

        self._services.settings.theme_changed.connect(self.apply_theme)

        self.apply_theme()

    @Slot()
    def apply_theme(self) -> None:
        """Apply theme that is stored in settings."""
        self.setStyleSheet(Themes[self._services.settings.ui.theme].style_sheet())
        self.ensurePolished()

        self._tool_bar.colorize_icons()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Prompt whether to quit app."""
        if self._message_dialog.ask(self.tr("Quit"), self.tr("Are you sure you want to quit?")):
            event.accept()
        else:
            event.ignore()

    def _create_actions(self) -> None:
        """Create menu item and tool bar button actions."""
        self._actions: ActionCollection = ActionCollection(
            self,
            self._services,
            self._board_orientation,
            FileManager(self),
            self._new_game_dialog,
            self._message_dialog,
        )

    def _create_gameplay_area(self) -> None:
        """Create gameplay area where human moves pieces."""
        human_player: HumanPlayer = HumanPlayer(
            self._services.current_game,
            self._services.game_timer,
            self._services.loaded_engine,
            self._services.settings,
            partial(PromotionDialog.select_piece_type, self),
        )
        gameplay_area: GameplayArea = GameplayArea(
            self._services,
            self._board_orientation,
            self._new_game_dialog,
            human_player,
        )
        self.setCentralWidget(gameplay_area)

    def _create_menu_bar(self) -> None:
        """Create menu bar with actions in separate menus."""
        language_menu: LanguageMenu = LanguageMenu(
            self,
            self._message_dialog,
            self._services.settings,
        )
        theme_menu: ThemeMenu = ThemeMenu(self, self._services.settings)
        self.setMenuBar(MenuBar(self, self._actions, theme_menu, language_menu))

    def _create_status_bar(self) -> None:
        """Create status bar for opening, theme, and engine ponder."""
        status_bar: StatusBar = StatusBar(
            self._services.current_game,
            self._services.loaded_engine,
            self._services.opening_book,
            self._services.settings,
        )
        self.setStatusBar(status_bar)

    def _create_tool_bar(self) -> None:
        """Create immovable tool bar with visually separated buttons."""
        self._tool_bar: ToolBar = ToolBar(self, self._actions)
        self.addToolBar(self._tool_bar)
