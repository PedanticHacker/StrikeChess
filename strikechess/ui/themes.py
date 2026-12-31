from dataclasses import dataclass
from functools import Placeholder, partial

from PySide6.QtCore import Property
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from strikechess.paths import assets_path


@dataclass(frozen=True)
class Theme:
    """Dark or light theme with colored menu icon for app."""

    name: str
    icon_color: str

    @property
    def file_name(self) -> str:
        """Name of QSS file, as it is stored in settings."""
        return self.name.lower().replace(" ", "-")

    @property
    def translated_name(self) -> str:
        """Theme name in applied language."""
        return QApplication.translate("Theme", self.name)

    def style_sheet(self) -> str:
        """Get style sheet from QSS file."""
        file_path: Path = assets_path() / "themes" / f"{self.file_name}.qss"

        with open(file_path, encoding="utf-8") as theme_file:
            return theme_file.read()


Themes: Final[dict[str, Theme]] = {
    theme.file_name: theme
    for theme in (
        Theme("Dark Forest", "#1f291f"),
        Theme("Dark Mint", "#1a2e2e"),
        Theme("Dark Nebula", "#351d4d"),
        Theme("Dark Ocean", "#2e455e"),
        Theme("Light Forest", "#95a88c"),
        Theme("Light Mint", "#97cbc5"),
        Theme("Light Nebula", "#c385f7"),
        Theme("Light Ocean", "#87a6c3"),
    )
}


def create_color_property(attribute_name: str) -> Property:
    """Create QColor property stored in `attribute_name`."""
    return Property(
        QColor,
        partial(getattr, Placeholder, attribute_name),
        partial(setattr, Placeholder, attribute_name),
    )
