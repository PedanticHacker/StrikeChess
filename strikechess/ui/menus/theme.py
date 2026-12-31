from dataclasses import replace

from PySide6.QtWidgets import QMenu

from strikechess.ui.action import Action
from strikechess.ui.icons import create_filled_icon
from strikechess.ui.themes import Themes


class ThemeAction(Action):
    """Action for applying theme."""

    def __init__(self, theme: Theme, shortcut: str, settings: SettingsManager) -> None:
        super().__init__(create_filled_icon(theme.icon_color), shortcut)

        self._settings: SettingsManager = settings
        self._theme: Theme = theme

        self.setStatusTip(self.tr("Applies the {} theme.").format(theme.translated_name))
        self.setText(theme.translated_name)

    def execute(self) -> None:
        """Save theme in settings."""
        self._settings.update(ui=replace(self._settings.ui, theme=self._theme.file_name))


class ThemeMenu(QMenu):
    """Menu for available dark and light themes."""

    def __init__(self, parent: QWidget, settings: SettingsManager) -> None:
        super().__init__(parent)

        self._theme_actions: list[ThemeAction] = [
            ThemeAction(theme, f"Alt+{number}", settings)
            for number, theme in enumerate(Themes.values(), start=1)
        ]

        self.addActions(self._theme_actions)
        self.setTitle(self.tr("Theme"))
