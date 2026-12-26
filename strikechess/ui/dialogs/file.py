from pathlib import Path

from PySide6.QtCore import QObject, Signal

from strikechess.services import PgnService
from strikechess.utils import (
    ask_question,
    show_info,
    show_open_file_manager,
    show_save_file_manager,
    show_warning,
)


class PgnFileDialog(QObject):
    """Dialog for loading and saving games as PGN files."""

    game_loaded: ClassVar[Signal] = Signal()

    def __init__(
        self,
        parent: QWidget,
        game: GameService,
        engine: EngineService,
        settings: SettingsService,
    ) -> None:
        super().__init__(parent)

        self._engine: EngineService = engine
        self._game: GameService = game
        self._pgn: PgnService = PgnService()
        self._settings: SettingsService = settings

    def load_game(self) -> None:
        """Load game from PGN file, prompt if game is in progress."""
        if self._game.is_in_progress():
            if not ask_question(
                self.parent(),
                self.tr("Load Game"),
                self.tr("You will lose the current game.\nLoad a game from a PGN file anyway?"),
            ):
                return

        file_path: str | None = show_open_file_manager(
            self.parent(),
            self.tr("Load Game"),
            self.tr("PGN file (*.pgn)"),
        )

        if file_path is None:
            return

        try:
            self._pgn.load_game(file_path, self._game)

        except OSError:
            show_warning(
                self.parent(),
                self.tr("File Error"),
                self.tr(
                    "Cannot read the PGN file.\n\n"
                    "The file might be locked or corrupted.\n"
                    "Check the file permissions and try again."
                ),
            )
            return

        except ValueError as error:
            show_warning(self.parent(), self.tr("Load Error"), str(error))
            return

        self.game_loaded.emit()

    def save_game(self) -> None:
        """Save current game as PGN file."""
        engine_name: str = self._engine.name
        human_name: str = self._settings.value("human", "name")
        is_engine_white: bool = self._settings.value("engine", "is_white")

        black_name: str = human_name if is_engine_white else engine_name
        white_name: str = engine_name if is_engine_white else human_name

        file_path: str | None = show_save_file_manager(
            self.parent(),
            self.tr("Save Game"),
            self.tr("PGN file (*.pgn)"),
            self._pgn.suggest_file_name(white_name or "NN", black_name or "NN"),
        )

        if file_path is None:
            return

        if not file_path.lower().endswith(".pgn"):
            file_path += ".pgn"

            if Path(file_path).exists():
                if not ask_question(
                    self.parent(),
                    self.tr("Save Game"),
                    self.tr("A PGN file with this name already exists.\nReplace it anyway?"),
                ):
                    return

        try:
            self._pgn.save_game(file_path, self._game, white_name or "?", black_name or "?")

        except OSError:
            show_warning(
                self.parent(),
                self.tr("Save Error"),
                self.tr(
                    "Cannot save the game as a PGN file.\n\n"
                    "The folder might be read-only or the disk might be full.\n"
                    "Try saving to a different folder."
                ),
            )
            return

        show_info(self.parent(), self.tr("The game has been saved as a PGN file."))
