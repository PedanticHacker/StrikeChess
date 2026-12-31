import os

HashSizeInMegabytes: Final[int] = 512


class EngineOptions:
    """UCI options for engine based on settings and CPU."""

    def __init__(self, settings: SettingsManager) -> None:
        self._settings: SettingsManager = settings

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
