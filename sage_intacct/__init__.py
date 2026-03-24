"""Sage Intacct connector – read data from Sage Intacct via the XML Web Services API."""

from .auth import Credentials
from .client import SageIntacctClient
from .exceptions import (
    ApiException,
    AuthenticationException,
    InvalidConfigException,
    RequestException,
    SageIntacctException,
    SessionException,
)
from .api import (
    AccountsPayable,
    AccountsReceivable,
    CashManagement,
    Company,
    GeneralLedger,
)

__all__ = [
    # Core
    "SageIntacctClient",
    "Credentials",
    # API modules
    "AccountsPayable",
    "AccountsReceivable",
    "CashManagement",
    "Company",
    "GeneralLedger",
    # Exceptions
    "SageIntacctException",
    "AuthenticationException",
    "SessionException",
    "ApiException",
    "RequestException",
    "InvalidConfigException",
]

__version__ = "0.1.0"
