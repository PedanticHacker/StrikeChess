from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import QDialog, QMainWindow, QMessageBox

from strikechess import __version__
from strikechess.services import EngineService, GameService
from strikechess.ui.bars import MenuBar, StatusBar, ToolBar
from strikechess.ui.dialogs import PgnFileDialog, SettingsDialog
from strikechess.ui.engine import EngineLoader
from strikechess.ui.gameplay import GameplayArea
from strikechess.ui.menus import LanguageMenu, ThemeMenu
from strikechess.utils import ask_question, create_action, create_svg_icon, theme_style_sheet


class MainWindow(QMainWindow):
    """Main window with menus, bars, and gameplay area."""

    def __init__(self, settings: SettingsService) -> None:
        super().__init__()

        self._settings: SettingsService = settings

        self._engine: EngineService = EngineService(self._settings)
        self._game: GameService = GameService()

        self._gameplay_area: GameplayArea = GameplayArea(self._game, self._engine, self._settings)
        self.setCentralWidget(self._gameplay_area)

        self._create_handlers()

        self._create_actions()
        self._create_menu_bar()
        self._create_status_bar()
        self._create_tool_bar()
        self._connect_signals_to_slots()

        self.apply_theme(self._settings.value("ui", "theme"))
        self.update_actions()

    def show_about_dialog(self) -> None:
        """Show About dialog with version, copyright, and license."""
        title: str = self.tr("About StrikeChess")

        message: str = self.tr(
            "A chess app for Windows, Linux, and macOS,\n"
            "powered by the Stockfish engine.\n\n"
            "Copyright (C) 2026 Boštjan Mejak\n"
            "MIT License"
        )

        QMessageBox.about(self, title, f"StrikeChess {__version__}\n\n{message}")

    def show_settings_dialog(self) -> None:
        """Show dialog to edit settings and apply them if saved."""
        is_engine_white: bool = self._settings.value("engine", "is_white")
        settings_dialog: SettingsDialog = SettingsDialog(self, self._settings)

        if not self._engine.is_loaded() or self._engine.is_thinking or self._engine.is_analyzing:
            settings_dialog.disable_engine_group()

        if self._game.is_in_progress():
            settings_dialog.disable_human_name_group()
            settings_dialog.disable_time_control_group()

        if settings_dialog.exec() == QDialog.DialogCode.Accepted:
            self._engine.configure()
            self._gameplay_area.apply_saved_settings()
            self._status_bar.show_engine_ponder()

            if self._settings.value("engine", "is_white") != is_engine_white:
                self._gameplay_area.orient_for_human()

        settings_dialog.deleteLater()

    @Slot(str)
    def apply_theme(self, file_name: str) -> None:
        """Apply theme based on `file_name` and show its name."""
        self.setStyleSheet(theme_style_sheet(file_name))
        self.ensurePolished()

        self._status_bar.show_theme_name(self._theme_menu.theme_name(file_name))
        self._tool_bar.tint_icons()

        self._settings.set_value("ui", "theme", file_name)

    @Slot()
    def update_actions(self) -> None:
        """Update action availability based on game and engine state."""
        is_engine_analyzing: bool = self._engine.is_analyzing
        is_engine_not_loaded: bool = not self._engine.is_loaded()
        is_engine_thinking: bool = self._engine.is_thinking

        is_game_in_progress: bool = self._game.is_in_progress()
        is_game_over_by_result: bool = self._game.is_over_by_result()
        is_game_over_by_rules: bool = self._game.is_over_by_rules()
        is_viewing_history: bool = self._game.is_viewing_history()

        self.play_move_now_action.setDisabled(
            is_engine_not_loaded
            or is_engine_thinking
            or is_game_over_by_result
        )
        self.save_as_pgn_action.setEnabled(is_game_in_progress)
        self.start_analysis_action.setDisabled(
            is_engine_analyzing
            or is_engine_not_loaded
            or is_engine_thinking
            or (is_game_over_by_rules and not is_viewing_history)
        )
        self.stop_analysis_action.setEnabled(is_engine_analyzing)
        self.unload_engine_action.setDisabled(is_engine_not_loaded)

    def closeEvent(self, event: QCloseEvent) -> None:
        """Prompt whether to quit app."""
        if ask_question(self, self.tr("Quit"), self.tr("Are you sure you want to quit?")):
            event.accept()
        else:
            event.ignore()

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Select previous or next move while user is scrolling."""
        if event.phase() != Qt.ScrollPhase.ScrollMomentum:
            self._gameplay_area.select_move_by_scrolling(event)

    def _connect_signals_to_slots(self) -> None:
        """Connect engine, game, and theme signals to slots."""
        self._engine_loader.engine_changed.connect(self._gameplay_area.show_result)
        self._engine_loader.engine_changed.connect(self._gameplay_area.show_player_names)
        self._engine_loader.engine_changed.connect(self._gameplay_area.request_engine_move)
        self._engine_loader.engine_changed.connect(self._status_bar.show_engine_ponder)
        self._engine_loader.engine_changed.connect(self.update_actions)

        self._gameplay_area.position_shown.connect(self._status_bar.show_opening)
        self._gameplay_area.state_changed.connect(self.update_actions)

        self._pgn_file_dialog.game_loaded.connect(self._gameplay_area.reset_ui_state)

        self._theme_menu.theme_selected.connect(self.apply_theme)

    def _create_actions(self) -> None:
        """Create menu item and tool bar button actions."""
        self.about_action: QAction = create_action(
            handler=self.show_about_dialog,
            icon=create_svg_icon("about"),
            name=self.tr("About StrikeChess"),
            shortcut="F1",
            status_tip=self.tr("Shows the About dialog."),
        )
        self.flip_action: QAction = create_action(
            handler=self._gameplay_area.flip,
            icon=create_svg_icon("flip"),
            name=self.tr("Flip"),
            shortcut="Ctrl+F",
            status_tip=self.tr("Flips the orientation of the board and board-related widgets."),
        )
        self.load_engine_action: QAction = create_action(
            handler=self._engine_loader.load,
            icon=create_svg_icon("load-engine"),
            name=self.tr("Load engine..."),
            shortcut="Ctrl+L",
            status_tip=self.tr("Shows the file manager to select and load an engine."),
        )
        self.load_from_pgn_action: QAction = create_action(
            handler=self._pgn_file_dialog.load_game,
            icon=create_svg_icon("load-from-pgn"),
            name=self.tr("Load from PGN file..."),
            shortcut="Ctrl+O",
            status_tip=self.tr("Loads a game from a PGN file, prompts if a game is in progress."),
        )
        self.new_game_action: QAction = create_action(
            handler=self._gameplay_area.offer_new_game,
            icon=create_svg_icon("new-game"),
            name=self.tr("New game"),
            shortcut="Ctrl+N",
            status_tip=self.tr("Starts a new game, prompts if a game is in progress."),
        )
        self.play_move_now_action: QAction = create_action(
            handler=self._gameplay_area.force_engine_move,
            icon=create_svg_icon("play-move-now"),
            name=self.tr("Play move now"),
            shortcut="Ctrl+P",
            status_tip=self.tr("Forces the engine to play a move on the current turn."),
        )
        self.quit_action: QAction = create_action(
            handler=self.close,
            icon=create_svg_icon("quit"),
            name=self.tr("Quit"),
            shortcut="Ctrl+Q",
            status_tip=self.tr("Quits the app by closing the main window."),
        )
        self.save_as_pgn_action: QAction = create_action(
            handler=self._pgn_file_dialog.save_game,
            icon=create_svg_icon("save-as-pgn"),
            name=self.tr("Save as PGN file..."),
            shortcut="Ctrl+S",
            status_tip=self.tr("Saves the current game as a PGN file."),
        )
        self.show_settings_dialog_action: QAction = create_action(
            handler=self.show_settings_dialog,
            icon=create_svg_icon("settings"),
            name=self.tr("Settings..."),
            shortcut="F2",
            status_tip=self.tr("Shows a dialog to edit the settings."),
        )
        self.start_analysis_action: QAction = create_action(
            handler=self._gameplay_area.engine_analysis.start,
            icon=create_svg_icon("start-analysis"),
            name=self.tr("Start analysis"),
            shortcut="F3",
            status_tip=self.tr("Starts analyzing the current position."),
        )
        self.stop_analysis_action: QAction = create_action(
            handler=self._gameplay_area.engine_analysis.stop,
            icon=create_svg_icon("stop-analysis"),
            name=self.tr("Stop analysis"),
            shortcut="F4",
            status_tip=self.tr("Stops analyzing the current position."),
        )
        self.unload_engine_action: QAction = create_action(
            handler=self._engine_loader.unload,
            icon=create_svg_icon("unload-engine"),
            name=self.tr("Unload engine"),
            shortcut="Ctrl+U",
            status_tip=self.tr("Prompts whether to unload the engine."),
        )

    def _create_handlers(self) -> None:
        """Create engine loader and PGN file dialog."""
        self._engine_loader: EngineLoader = EngineLoader(
            self,
            self._engine,
            self._gameplay_area.engine_analysis,
        )

        self._pgn_file_dialog: PgnFileDialog = PgnFileDialog(
            self,
            self._game,
            self._engine,
            self._settings,
        )

    def _create_menu_bar(self) -> None:
        """Create menu bar with actions in separate menus."""
        self._theme_menu: ThemeMenu = ThemeMenu(self)
        language_menu: LanguageMenu = LanguageMenu(self, self._settings)
        menu_bar: MenuBar = MenuBar(self, self._theme_menu, language_menu)
        self.setMenuBar(menu_bar)

    def _create_status_bar(self) -> None:
        """Create status bar for opening, theme, and engine ponder."""
        self._status_bar: StatusBar = StatusBar(self._game, self._engine, self._settings)
        self.setStatusBar(self._status_bar)

    def _create_tool_bar(self) -> None:
        """Create immovable tool bar with visually separated buttons."""
        self._tool_bar: ToolBar = ToolBar(self)
        self.addToolBar(self._tool_bar)
