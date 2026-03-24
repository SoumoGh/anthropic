"""Custom exceptions for the Sage Intacct connector."""


class SageIntacctException(Exception):
    """Base exception for all Sage Intacct errors."""


class AuthenticationException(SageIntacctException):
    """Raised when authentication fails."""


class SessionException(SageIntacctException):
    """Raised for session-related errors."""


class ApiException(SageIntacctException):
    """Raised when the Intacct API returns an error response."""

    def __init__(self, message: str, error_no: str = None, description: str = None, correction: str = None):
        super().__init__(message)
        self.error_no = error_no
        self.description = description
        self.correction = correction

    def __str__(self) -> str:
        parts = [super().__str__()]
        if self.error_no:
            parts.append(f"Error No: {self.error_no}")
        if self.description:
            parts.append(f"Description: {self.description}")
        if self.correction:
            parts.append(f"Correction: {self.correction}")
        return " | ".join(parts)


class RequestException(SageIntacctException):
    """Raised for HTTP-level or XML serialization errors."""


class InvalidConfigException(SageIntacctException):
    """Raised when configuration is missing or invalid."""
