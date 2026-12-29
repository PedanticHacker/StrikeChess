from dataclasses import dataclass, replace

from PySide6.QtWidgets import QMenu

from strikechess.ui.actions import Action
from strikechess.ui.icons import create_svg_icon


@dataclass(frozen=True)
class Language:
    """Language that app can be used in."""

    code: str
    description: str
    icon_name: str
    name: str


Languages: Final[dict[str, Language]] = {
    language.code: language
    for language in (
        Language("de", "Applies the German language.", "german-flag", "Deutsch"),
        Language("en", "Applies the American English language.", "american-flag", "English"),
        Language("es", "Applies the Spanish language.", "spanish-flag", "Español"),
        Language("it", "Applies the Italian language.", "italian-flag", "Italiano"),
    )
}


class LanguageAction(Action):
    """Action for changing language."""

    def __init__(
        self,
        language: Language,
        message_dialog: MessageDialog,
        settings: SettingsService,
    ) -> None:
        super().__init__(create_svg_icon(language.icon_name))

        self._language: Language = language
        self._message_dialog: MessageDialog = message_dialog
        self._settings: SettingsService = settings

        self.setStatusTip(self.tr(language.description))
        self.setText(language.name)

    def execute(self) -> None:
        """Save language for next launch unless already applied."""
        if self._language.code == self._settings.ui.language:
            return

        self._settings.update(ui=replace(self._settings.ui, language=self._language.code))

        self._message_dialog.inform(
            self.tr("Relaunch Required"),
            self.tr("Please relaunch StrikeChess to apply the new language."),
        )


class LanguageMenu(QMenu):
    """Menu with available languages, applied language at top."""

    def __init__(
        self,
        parent: QWidget,
        message_dialog: MessageDialog,
        settings: SettingsService,
    ) -> None:
        super().__init__(parent)

        applied_code: str = settings.ui.language if settings.ui.language in Languages else "en"

        self._language_actions: dict[str, LanguageAction] = {
            code: LanguageAction(language, message_dialog, settings)
            for code, language in Languages.items()
        }

        self.addAction(self._language_actions[applied_code])
        self.addSeparator()

        for code, language_action in self._language_actions.items():
            if code != applied_code:
                self.addAction(language_action)

        self.setTitle(self.tr("Language"))
