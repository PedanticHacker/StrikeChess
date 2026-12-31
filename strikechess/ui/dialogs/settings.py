from PySide6.QtCore import Signal, Slot
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QRadioButton,
    QVBoxLayout,
)

from strikechess.services.settings import ClockSettings, EngineSettings, HumanSettings

Cancel: Final[QDialogButtonBox.StandardButton] = QDialogButtonBox.StandardButton.Cancel
Save: Final[QDialogButtonBox.StandardButton] = QDialogButtonBox.StandardButton.Save


class NumberComboBox(QComboBox):
    """Drop-down list for numbers, each shown as text."""

    def __init__(self, numbers: dict[str, float], value: float) -> None:
        super().__init__()

        self._initial_value: float = value

        for text, number in numbers.items():
            self.addItem(text, number)

        self.setCurrentIndex(self.findData(value))

    def value(self) -> float:
        """Get selected value, or initial one if none is selected."""
        return self._initial_value if self.currentIndex() == -1 else self.currentData()


class SettingsGroup(QGroupBox):
    """Group for related settings."""

    edited: ClassVar[Signal] = Signal()

    def settings(self) -> Any:
        """Get settings as they are in widgets."""
        raise NotImplementedError


class EngineGroup(SettingsGroup):
    """Group for color, ponder, and strength of engine."""

    color_changed: ClassVar[Signal] = Signal(bool)

    def __init__(self, engine_settings: EngineSettings) -> None:
        super().__init__()

        self._black: QRadioButton = QRadioButton(self.tr("Black"))
        self._black.setChecked(not engine_settings.is_white)

        self._white: QRadioButton = QRadioButton(self.tr("White"))
        self._white.setChecked(engine_settings.is_white)

        self._ponder: QCheckBox = QCheckBox(self.tr("Ponder"))
        self._ponder.setChecked(engine_settings.is_ponder_enabled)

        self._strength: QCheckBox = QCheckBox(self.tr("Limit strength"))
        self._strength.setChecked(engine_settings.is_strength_limited)

        self._elo: NumberComboBox = NumberComboBox(
            {
                self.tr("Novice"): 1400,
                self.tr("Junior"): 1600,
                self.tr("Club Player"): 1800,
                self.tr("Expert"): 2000,
                self.tr("Candidate Master"): 2200,
                self.tr("FIDE Master"): 2300,
                self.tr("International Master"): 2400,
                self.tr("Grandmaster"): 2500,
                self.tr("Super Grandmaster"): 2700,
            },
            engine_settings.elo,
        )
        self._elo.setEnabled(engine_settings.is_strength_limited)

        self._elo.currentIndexChanged.connect(self.edited)
        self._ponder.toggled.connect(self.edited)
        self._strength.toggled.connect(self._elo.setEnabled)
        self._strength.toggled.connect(self.edited)
        self._white.toggled.connect(self.color_changed)
        self._white.toggled.connect(self.edited)

        self._set_vertical_layout()
        self.setTitle(self.tr("Engine"))

    def settings(self) -> EngineSettings:
        """Get engine settings as they are in widgets."""
        return EngineSettings(
            elo=self._elo.value(),
            is_ponder_enabled=self._ponder.isChecked(),
            is_strength_limited=self._strength.isChecked(),
            is_white=self._white.isChecked(),
        )

    def _set_vertical_layout(self) -> None:
        """Set layout with spacing between unrelated widgets."""
        vertical_layout: QVBoxLayout = QVBoxLayout()
        vertical_layout.addWidget(self._white)
        vertical_layout.addWidget(self._black)
        vertical_layout.addSpacing(12)
        vertical_layout.addWidget(self._ponder)
        vertical_layout.addSpacing(12)
        vertical_layout.addWidget(self._strength)
        vertical_layout.addWidget(self._elo)
        self.setLayout(vertical_layout)


class HumanNameGroup(SettingsGroup):
    """Group for name of human."""

    def __init__(self, human_settings: HumanSettings, is_engine_white: bool) -> None:
        super().__init__()

        self._name: QLineEdit = QLineEdit(human_settings.name)
        self._name.textChanged.connect(self.edited)

        self.show_human_color(is_engine_white)

        vertical_layout: QVBoxLayout = QVBoxLayout()
        vertical_layout.addWidget(self._name)
        self.setLayout(vertical_layout)

        self.setTitle(self.tr("Human name"))

    def settings(self) -> HumanSettings:
        """Get human settings as they are in widgets."""
        return HumanSettings(name=" ".join(self._name.text().split()))

    @Slot(bool)
    def show_human_color(self, is_engine_white: bool) -> None:
        """Show color as name placeholder based on `is_engine_white`."""
        human_color: str = self.tr("Black") if is_engine_white else self.tr("White")
        self._name.setPlaceholderText(human_color)


class TimeControlGroup(SettingsGroup):
    """Group for time and increment of clocks."""

    def __init__(self, clock_settings: ClockSettings) -> None:
        super().__init__()

        self._time: NumberComboBox = NumberComboBox(
            {
                self.tr("1 minute"): 60.0,
                self.tr("3 minutes"): 180.0,
                self.tr("5 minutes"): 300.0,
                self.tr("10 minutes"): 600.0,
                self.tr("20 minutes"): 1200.0,
                self.tr("30 minutes"): 1800.0,
                self.tr("1 hour"): 3600.0,
                self.tr("2 hours"): 7200.0,
            },
            clock_settings.time,
        )
        self._time.currentIndexChanged.connect(self.edited)

        self._increment: NumberComboBox = NumberComboBox(
            {
                self.tr("0 seconds"): 0.0,
                self.tr("6 seconds"): 6.0,
                self.tr("12 seconds"): 12.0,
                self.tr("30 seconds"): 30.0,
            },
            clock_settings.increment,
        )
        self._increment.currentIndexChanged.connect(self.edited)

        horizontal_layout: QHBoxLayout = QHBoxLayout()
        horizontal_layout.addWidget(self._time)
        horizontal_layout.addWidget(self._increment)
        self.setLayout(horizontal_layout)

        self.setTitle(self.tr("Time control"))

    def settings(self) -> ClockSettings:
        """Get clock settings as they are in widgets."""
        return ClockSettings(time=self._time.value(), increment=self._increment.value())


class SettingsDialog(QDialog):
    """Dialog for editing and saving settings."""

    def __init__(self, parent: QWidget | None, settings: SettingsManager) -> None:
        super().__init__(parent)

        self._settings: SettingsManager = settings

        self.engine_group: EngineGroup = EngineGroup(self._settings.engine)
        self.human_name_group: HumanNameGroup = HumanNameGroup(
            self._settings.human,
            self._settings.engine.is_white,
        )
        self.time_control_group: TimeControlGroup = TimeControlGroup(self._settings.clock)

        self._button_box: QDialogButtonBox = QDialogButtonBox(Save | Cancel)
        self._button_box.button(Save).setDisabled(True)

        self._initial_sections: dict[str, Any] = self._sections()

        self._set_vertical_layout()
        self._connect_signals_to_slots()

        self.setWindowTitle(self.tr("Settings"))

    @Slot()
    def enable_saving(self) -> None:
        """Enable Save button only if any setting is edited."""
        self._button_box.button(Save).setEnabled(self._sections() != self._initial_sections)

    @Slot()
    def save(self) -> None:
        """Save edited settings."""
        self._settings.update(**self._sections())

    def _sections(self) -> dict[str, Any]:
        """Get sections of settings from their groups."""
        return {
            "clock": self.time_control_group.settings(),
            "engine": self.engine_group.settings(),
            "human": self.human_name_group.settings(),
        }

    def _set_vertical_layout(self) -> None:
        """Set dialog layout, stacking groups and buttons vertically."""
        vertical_layout: QVBoxLayout = QVBoxLayout()
        vertical_layout.addWidget(self.human_name_group)
        vertical_layout.addWidget(self.engine_group)
        vertical_layout.addWidget(self.time_control_group)
        vertical_layout.addWidget(self._button_box)
        self.setLayout(vertical_layout)

    def _connect_signals_to_slots(self) -> None:
        """Connect dialog, button, and group signals to slots."""
        self.accepted.connect(self.save)

        self._button_box.accepted.connect(self.accept)
        self._button_box.rejected.connect(self.reject)

        self.engine_group.color_changed.connect(self.human_name_group.show_human_color)
        self.engine_group.edited.connect(self.enable_saving)
        self.human_name_group.edited.connect(self.enable_saving)
        self.time_control_group.edited.connect(self.enable_saving)
