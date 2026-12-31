from PySide6.QtCore import Slot
from PySide6.QtWidgets import QLabel, QStatusBar

from strikechess.ui.themes import Themes


class EnginePonderLabel(QLabel):
    """Label for state of engine ponder."""

    def __init__(self, engine: LoadedEngine, settings: SettingsManager) -> None:
        super().__init__()

        self._engine: LoadedEngine = engine
        self._settings: SettingsManager = settings

        self._engine.loaded.connect(self.show_state)
        self._engine.unloaded.connect(self.show_state)

        self._settings.engine_changed.connect(self.show_state)

        self.show_state()

    @Slot()
    def show_state(self) -> None:
        """Show state of engine ponder, unavailable without engine."""
        if not self._engine.is_loaded():
            ponder_state: str = self.tr("(unavailable)")
        elif self._settings.engine.is_ponder_enabled:
            ponder_state = self.tr("Enabled")
        else:
            ponder_state = self.tr("Disabled")

        ponder_caption: str = self.tr("Engine ponder")
        self.setEnabled(self._engine.is_loaded())
        self.setText(f"{ponder_caption}: {ponder_state}")


class OpeningLabel(QLabel):
    """Label for name of opening."""

    def __init__(self, game: CurrentGame, opening_book: OpeningBook) -> None:
        super().__init__()

        self._game: CurrentGame = game
        self._opening_book: OpeningBook = opening_book

        self._game.position_changed.connect(self.show_opening)

    @Slot()
    def show_opening(self) -> None:
        """Show name of current opening, or nothing if none found."""
        self.setText(self._opening_book.find_name(self._game.position))


class ThemeLabel(QLabel):
    """Label for name of applied theme."""

    def __init__(self, settings: SettingsManager) -> None:
        super().__init__()

        self._settings: SettingsManager = settings

        self._settings.theme_changed.connect(self.show_theme)

        self.show_theme()

    @Slot()
    def show_theme(self) -> None:
        """Show translated name of applied theme."""
        theme: Theme = Themes[self._settings.ui.theme]
        theme_caption: str = self.tr("Theme")
        self.setText(f"{theme_caption}: {theme.translated_name}")


class StatusBar(QStatusBar):
    """Status bar for opening, theme, and engine ponder."""

    def __init__(
        self,
        game: CurrentGame,
        engine: LoadedEngine,
        opening_book: OpeningBook,
        settings: SettingsManager,
    ) -> None:
        super().__init__()

        self.addWidget(OpeningLabel(game, opening_book))
        self.addPermanentWidget(ThemeLabel(settings))
        self.addPermanentWidget(EnginePonderLabel(engine, settings))
