import json
from dataclasses import asdict, dataclass, fields, is_dataclass, replace

from PySide6.QtCore import QObject, Signal

from strikechess.paths import user_path


@dataclass(frozen=True)
class ClockSettings:
    """Settings for time control in seconds."""

    time: float = 300.0
    increment: float = 0.0


@dataclass(frozen=True)
class EngineSettings:
    """Settings for color, ponder, and strength of engine."""

    elo: int = 1400
    is_ponder_enabled: bool = False
    is_strength_limited: bool = False
    is_white: bool = False


@dataclass(frozen=True)
class HumanSettings:
    """Settings for name of human."""

    name: str = ""


@dataclass(frozen=True)
class UiSettings:
    """Settings for language and theme of UI."""

    language: str = "en"
    theme: str = "dark-mint"


@dataclass(frozen=True)
class AppSettings:
    """Settings for whole app, in sections with default values."""

    clock: ClockSettings = ClockSettings()
    engine: EngineSettings = EngineSettings()
    human: HumanSettings = HumanSettings()
    ui: UiSettings = UiSettings()


class SettingsStorage:
    """Storage for settings in user's settings.json file."""

    def __init__(self) -> None:
        self._file_path: Path = user_path() / "settings.json"

    def load(self) -> AppSettings:
        """Load settings, restoring defaults if file is unreadable."""
        try:
            with open(self._file_path, encoding="utf-8") as settings_file:
                return _merge(AppSettings(), json.load(settings_file))
        except (OSError, ValueError):
            self.save(AppSettings())
            return AppSettings()

    def save(self, settings: AppSettings) -> None:
        """Save `settings` to file."""
        self._file_path.parent.mkdir(exist_ok=True)

        temporary_file_path: Path = self._file_path.with_suffix(".tmp")

        with open(temporary_file_path, encoding="utf-8", mode="w", newline="\n") as temporary_file:
            json.dump(asdict(settings), temporary_file, indent=2)
            temporary_file.write("\n")

        temporary_file_path.replace(self._file_path)


class SettingsManager(QObject):
    """Manager for reading and changing settings."""

    clock_changed: ClassVar[Signal] = Signal()
    colors_swapped: ClassVar[Signal] = Signal()
    engine_changed: ClassVar[Signal] = Signal()
    human_changed: ClassVar[Signal] = Signal()
    theme_changed: ClassVar[Signal] = Signal()

    def __init__(self, storage: SettingsStorage) -> None:
        super().__init__()

        self._storage: SettingsStorage = storage

        self._settings: AppSettings = self._storage.load()

    @property
    def clock(self) -> ClockSettings:
        """Current settings for time control."""
        return self._settings.clock

    @property
    def engine(self) -> EngineSettings:
        """Current settings for engine."""
        return self._settings.engine

    @property
    def human(self) -> HumanSettings:
        """Current settings for human."""
        return self._settings.human

    @property
    def ui(self) -> UiSettings:
        """Current settings for language and theme."""
        return self._settings.ui

    def update(self, **sections: Any) -> None:
        """Update `sections` of settings and save them if changed."""
        previous: AppSettings = self._settings
        self._settings = replace(previous, **sections)

        if self._settings == previous:
            return

        self._storage.save(self._settings)

        if self.clock != previous.clock:
            self.clock_changed.emit()

        if self.engine != previous.engine:
            self.engine_changed.emit()

        if self.engine.is_white != previous.engine.is_white:
            self.colors_swapped.emit()

        if self.human != previous.human:
            self.human_changed.emit()

        if self.ui.theme != previous.ui.theme:
            self.theme_changed.emit()


def _merge(default: Any, stored: Any) -> Any:
    """Merge `stored` into `default`, skipping values of wrong type."""
    if is_dataclass(default) and isinstance(stored, dict):
        return replace(
            default,
            **{
                field.name: _merge(getattr(default, field.name), stored.get(field.name))
                for field in fields(default)
            },
        )

    return stored if isinstance(stored, type(default)) else default
