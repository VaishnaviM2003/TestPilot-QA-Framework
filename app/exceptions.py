"""Custom exceptions to show Python OOP + error handling best practices."""
class CapstoneError(Exception):
    """Base app error with a human-friendly message."""
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

class NotFoundError(CapstoneError):
    pass

class ConflictError(CapstoneError):
    pass
