"""Exceptions raised by the application."""


class MangetamainError(Exception):
    """Base class of the application's errors."""


class DataLoadError(MangetamainError):
    """A prepared data file is missing, unreadable or inconsistent."""

    def __init__(self, source: str, detail: str) -> None:
        self.source = source
        self.detail = detail
        super().__init__(f"Could not load {source}: {detail}")
