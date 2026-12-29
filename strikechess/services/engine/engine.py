import os

from chess.engine import EngineError
from PySide6.QtCore import QObject, Signal, Slot

HashSizeInMegabytes: Final[int] = 512


class EngineOptions:
    """UCI options for engine based on settings and CPU."""

    def __init__(self, settings: SettingsService) -> None:
        self._settings: SettingsService = settings

    def apply_to(self, uci_engine: SimpleEngine) -> None:
        """Apply options to `uci_engine` as far as it has them."""
        uci_engine.configure(
            {
                name: max(
                    min(uci_engine.options[name].max or value, value),
                    uci_engine.options[name].min or 0,
                )
                for name, value in self._values().items()
                if name in uci_engine.options
            }
        )

    def _values(self) -> dict[str, int]:
        """Get option values, not yet limited by any engine."""
        detected_threads: int = os.cpu_count() or 1

        return {
            "Hash": HashSizeInMegabytes,
            "Threads": max(1, detected_threads - 1),
            "UCI_Elo": self._settings.engine.elo,
            "UCI_LimitStrength": self._settings.engine.is_strength_limited,
        }


class Engine(QObject):
    """UCI engine that app uses, if any is loaded."""

    failed: ClassVar[Signal] = Signal()
    loaded: ClassVar[Signal] = Signal()
    unloaded: ClassVar[Signal] = Signal()

    def __init__(self, engine_options: EngineOptions) -> None:
        super().__init__()

        self._engine_options: EngineOptions = engine_options

        self.name: str = ""
        self.uci_engine: SimpleEngine | None = None

    def is_loaded(self) -> bool:
        """Return True if engine is loaded."""
        return self.uci_engine is not None

    def use(self, uci_engine: SimpleEngine) -> None:
        """Use `uci_engine` in place of any loaded one."""
        self.unload()

        self.name = uci_engine.id["name"]
        self.uci_engine = uci_engine
        self.loaded.emit()

    @Slot()
    def unload(self) -> None:
        """Unload engine if loaded."""
        if self.uci_engine is None:
            return

        uci_engine: SimpleEngine = self.uci_engine

        self.name = ""
        self.uci_engine = None
        uci_engine.close()
        self.unloaded.emit()

    @Slot()
    def configure(self) -> None:
        """Configure engine based on settings if loaded."""
        if self.uci_engine is None:
            return

        try:
            self._engine_options.apply_to(self.uci_engine)
        except (EngineError, TimeoutError):
            self.failed.emit()

    def stop_ponder(self) -> None:
        """Stop engine from pondering in background."""
        if self.uci_engine is None:
            return

        try:
            self.uci_engine.ping()
        except (EngineError, TimeoutError):
            self.failed.emit()

    def report_failure(self, uci_engine: SimpleEngine) -> None:
        """Report failure of `uci_engine` unless already replaced."""
        if uci_engine is self.uci_engine:
            self.failed.emit()
