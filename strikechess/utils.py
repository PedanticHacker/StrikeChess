from functools import Placeholder, partial
from pathlib import Path

from PySide6.QtCore import Property, QLibraryInfo, QSize, QTranslator
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

IconDevicePixelRatios: Final[tuple[float, ...]] = (1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 3.0)
IconSizesInPixels: Final[tuple[int, ...]] = (16, 24, 32)
MaximumFullmoveNumber: Final[int] = 100_000
MaximumHalfmoveClock: Final[int] = 32767
No: Final[QMessageBox.StandardButton] = QMessageBox.StandardButton.No
Yes: Final[QMessageBox.StandardButton] = QMessageBox.StandardButton.Yes


def ask_question(parent: QWidget | None, title: str, question: str) -> bool:
    """Return True if `question` is answered yes."""
    return QMessageBox.question(parent, title, question, defaultButton=No) == Yes


def create_action(
    icon: QIcon,
    name: str,
    handler: Callable[[], None],
    shortcut: str,
    status_tip: str,
) -> QAction:
    """Create action for menu item or tool bar button."""
    action: QAction = QAction(icon, name)
    action.setShortcut(shortcut)
    action.setStatusTip(status_tip)
    action.triggered.connect(handler)
    return action


def create_color_property(attribute_name: str) -> Property:
    """Create QColor property stored in `attribute_name`."""
    return Property(
        QColor,
        partial(getattr, Placeholder, attribute_name),
        partial(setattr, Placeholder, attribute_name),
    )


def create_filled_icon(color: str) -> QIcon:
    """Create icon in 16 by 16 pixels filled with `color`."""
    pixmap: QPixmap = QPixmap(16, 16)
    pixmap.fill(QColor(color))
    return QIcon(pixmap)


def create_svg_icon(file_name: str) -> QIcon:
    """Create SVG icon based on `file_name`."""
    return QIcon(f":/icons/{file_name}.svg")


def create_tinted_icon(icon: QIcon, color: QColor, disabled_color: QColor) -> QIcon:
    """Copy `icon` in `color`, or in `disabled_color` if disabled."""
    tinted_icon: QIcon = QIcon()

    for size in IconSizesInPixels:
        for device_pixel_ratio in IconDevicePixelRatios:
            pixmap: QPixmap = icon.pixmap(QSize(size, size), device_pixel_ratio)
            tinted_icon.addPixmap(_tinted_pixmap(pixmap, color), QIcon.Mode.Normal)
            tinted_icon.addPixmap(_tinted_pixmap(pixmap, disabled_color), QIcon.Mode.Disabled)

    return tinted_icon


def install_translators(language_code: str) -> None:
    """Install app and Qt translators for `language_code`."""
    if language_code == "en":
        return

    app_translations_directory: Path = root_path() / "assets" / "translations"
    qt_translations_directory: str = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)

    app: QApplication = QApplication.instance()
    app_translator: QTranslator = QTranslator(app)
    qt_translator: QTranslator = QTranslator(app)

    if app_translator.load(f"strikechess_{language_code}", str(app_translations_directory)):
        QApplication.installTranslator(app_translator)

    if qt_translator.load(f"qtbase_{language_code}", qt_translations_directory):
        QApplication.installTranslator(qt_translator)


def is_valid_position(position: Board) -> bool:
    """Return True if `position` is valid and supported by engines."""
    if position.uci_variant != "chess" or position.chess960:
        return False

    if not position.is_valid():
        return False

    if position.halfmove_clock > MaximumHalfmoveClock:
        return False

    if position.fullmove_number > MaximumFullmoveNumber:
        return False

    return True


def player_names(engine: EngineService, settings: SettingsService) -> tuple[str, str]:
    """Get names of White and Black based on `engine` and `settings`."""
    human_name: str = settings.value("human", "name")

    if settings.value("engine", "is_white"):
        return engine.name, human_name

    return human_name, engine.name


def root_path() -> Path:
    """Get path to app root directory."""
    return Path(__file__).parent


def show_info(parent: QWidget | None, message: str) -> None:
    """Show information dialog with `message`."""
    QMessageBox.information(parent, QApplication.translate("StrikeChess", "Info"), message)


def show_open_file_manager(
    parent: QWidget | None,
    caption: str,
    file_filter: str,
) -> str | None:
    """Show file manager to open file and return selected path."""
    file_path, _ = QFileDialog.getOpenFileName(
        parent=parent,
        caption=caption,
        dir=str(Path.home()),
        filter=file_filter,
    )
    return file_path or None


def show_save_file_manager(
    parent: QWidget | None,
    caption: str,
    file_filter: str,
    suggested_name: str,
) -> str | None:
    """Show file manager to save file and return selected path."""
    file_path, _ = QFileDialog.getSaveFileName(
        parent=parent,
        caption=caption,
        dir=str(Path.home() / suggested_name),
        filter=file_filter,
    )
    return file_path or None


def show_warning(parent: QWidget | None, title: str, warning: str) -> None:
    """Show warning dialog with `title` and `warning`."""
    QMessageBox.warning(parent, title, warning)


def theme_style_sheet(file_name: str) -> str:
    """Get style sheet of theme based on `file_name`."""
    file_path: Path = root_path() / "assets" / "themes" / f"{file_name}.qss"

    with open(file_path, encoding="utf-8") as theme_file:
        return theme_file.read()


def user_path() -> Path:
    """Get path to user's app directory, ensuring it exists."""
    user_directory: Path = Path.home() / ".StrikeChess"
    user_directory.mkdir(exist_ok=True)
    return user_directory


def _tinted_pixmap(pixmap: QPixmap, color: QColor) -> QPixmap:
    """Get copy of `pixmap` with its shape painted in `color`."""
    tinted_pixmap: QPixmap = QPixmap(pixmap)
    painter: QPainter = QPainter(tinted_pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(tinted_pixmap.rect(), color)
    painter.end()
    return tinted_pixmap
