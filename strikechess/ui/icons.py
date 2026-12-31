from dataclasses import dataclass

from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

IconDevicePixelRatios: Final[tuple[float, ...]] = (1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 3.0)
IconSizesInPixels: Final[tuple[int, ...]] = (16, 24, 32)


@dataclass(frozen=True)
class IconColors:
    """Colors for icon, one for its disabled state."""

    color: QColor
    disabled_color: QColor

    def apply_to(self, icon: QIcon) -> QIcon:
        """Apply colors to copy of `icon`."""
        colorized_icon: QIcon = QIcon()

        for size in IconSizesInPixels:
            for device_pixel_ratio in IconDevicePixelRatios:
                pixmap: QPixmap = icon.pixmap(QSize(size, size), device_pixel_ratio)
                colorized_icon.addPixmap(_colorized_pixmap(pixmap, self.color), QIcon.Mode.Normal)
                colorized_icon.addPixmap(
                    _colorized_pixmap(pixmap, self.disabled_color),
                    QIcon.Mode.Disabled,
                )

        return colorized_icon


def create_filled_icon(color: str) -> QIcon:
    """Create icon in 16 by 16 pixels filled with `color`."""
    pixmap: QPixmap = QPixmap(16, 16)
    pixmap.fill(QColor(color))
    return QIcon(pixmap)


def create_svg_icon(file_name: str) -> QIcon:
    """Create SVG icon based on `file_name`."""
    return QIcon(f":/icons/{file_name}.svg")


def _colorized_pixmap(pixmap: QPixmap, color: QColor) -> QPixmap:
    """Get copy of `pixmap` with its shape painted in `color`."""
    colorized_pixmap: QPixmap = QPixmap(pixmap)
    painter: QPainter = QPainter(colorized_pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(colorized_pixmap.rect(), color)
    painter.end()
    return colorized_pixmap
