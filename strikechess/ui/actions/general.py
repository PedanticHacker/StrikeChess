from strikechess import __version__
from strikechess.ui.actions.action import Action
from strikechess.ui.dialogs import SettingsDialog
from strikechess.ui.icons import create_svg_icon


class AboutAction(Action):
    """Action for showing About dialog."""

    def __init__(self, message_dialog: MessageDialog) -> None:
        super().__init__(create_svg_icon("about"), "F1")

        self._message_dialog: MessageDialog = message_dialog

        self.setStatusTip(self.tr("Shows the About dialog."))
        self.setText(self.tr("About StrikeChess"))

    def execute(self) -> None:
        """Show About dialog with version, copyright, and license."""
        message: str = self.tr(
            "A chess app for Windows, Linux, and macOS,\n"
            "powered by the Stockfish engine.\n\n"
            "Copyright (C) 2026 Boštjan Mejak\n"
            "MIT License"
        )

        self._message_dialog.show_about(self.text(), f"StrikeChess {__version__}\n\n{message}")


class FlipAction(Action):
    """Action for flipping board."""

    def __init__(self, board_orientation: BoardOrientation) -> None:
        super().__init__(create_svg_icon("flip"), "Ctrl+F")

        self._board_orientation: BoardOrientation = board_orientation

        self.setStatusTip(self.tr("Flips the orientation of the board and board-related widgets."))
        self.setText(self.tr("Flip"))

    def execute(self) -> None:
        """Flip orientation of board and board-related widgets."""
        self._board_orientation.flip()


class QuitAction(Action):
    """Action for quitting app."""

    def __init__(self, main_window: MainWindow) -> None:
        super().__init__(create_svg_icon("quit"), "Ctrl+Q")

        self._main_window: MainWindow = main_window

        self.setStatusTip(self.tr("Quits the app by closing the main window."))
        self.setText(self.tr("Quit"))

    def execute(self) -> None:
        """Quit app by closing main window."""
        self._main_window.close()


class SettingsAction(Action):
    """Action for editing settings."""

    def __init__(
        self,
        main_window: MainWindow,
        game: Game,
        engine: Engine,
        move_calculator: MoveCalculator,
        position_analyzer: PositionAnalyzer,
        settings: SettingsService,
    ) -> None:
        super().__init__(create_svg_icon("settings"), "F2")

        self._engine: Engine = engine
        self._game: Game = game
        self._main_window: MainWindow = main_window
        self._move_calculator: MoveCalculator = move_calculator
        self._position_analyzer: PositionAnalyzer = position_analyzer
        self._settings: SettingsService = settings

        self.setStatusTip(self.tr("Shows a dialog to edit the settings."))
        self.setText(self.tr("Settings..."))

    def execute(self) -> None:
        """Show dialog to edit settings that can be changed now."""
        is_engine_analyzing: bool = self._position_analyzer.is_active
        is_engine_not_loaded: bool = not self._engine.is_loaded()
        is_engine_thinking: bool = self._move_calculator.is_active
        is_game_in_progress: bool = self._game.is_in_progress()

        settings_dialog: SettingsDialog = SettingsDialog(self._main_window, self._settings)
        settings_dialog.engine_group.setDisabled(
            is_engine_analyzing or is_engine_not_loaded or is_engine_thinking
        )
        settings_dialog.human_name_group.setDisabled(is_game_in_progress)
        settings_dialog.time_control_group.setDisabled(is_game_in_progress)
        settings_dialog.exec()
        settings_dialog.deleteLater()
