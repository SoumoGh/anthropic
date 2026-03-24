"""Authentication helpers for Sage Intacct XML API."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Optional

from .exceptions import InvalidConfigException


@dataclass
class Credentials:
    """Holds all credentials needed to connect to Sage Intacct.

    Credentials can be supplied directly or via environment variables:
        INTACCT_SENDER_ID      – Intacct Web Services sender ID
        INTACCT_SENDER_PASSWORD – Sender password
        INTACCT_COMPANY_ID     – Company / client ID
        INTACCT_USER_ID        – API user login ID
        INTACCT_USER_PASSWORD  – API user password
        INTACCT_ENTITY_ID      – (optional) Sub-entity / location ID
    """

    sender_id: str = field(default="")
    sender_password: str = field(default="")
    company_id: str = field(default="")
    user_id: str = field(default="")
    user_password: str = field(default="")
    entity_id: Optional[str] = field(default=None)

    # If a session_id is provided, login-block auth is skipped and the
    # session token is used directly.
    session_id: Optional[str] = field(default=None)

    @classmethod
    def from_env(cls) -> "Credentials":
        """Load credentials from environment variables."""
        return cls(
            sender_id=os.environ.get("INTACCT_SENDER_ID", ""),
            sender_password=os.environ.get("INTACCT_SENDER_PASSWORD", ""),
            company_id=os.environ.get("INTACCT_COMPANY_ID", ""),
            user_id=os.environ.get("INTACCT_USER_ID", ""),
            user_password=os.environ.get("INTACCT_USER_PASSWORD", ""),
            entity_id=os.environ.get("INTACCT_ENTITY_ID"),
            session_id=os.environ.get("INTACCT_SESSION_ID"),
        )

    def validate(self) -> None:
        """Raise InvalidConfigException if required fields are missing."""
        required = {
            "sender_id": self.sender_id,
            "sender_password": self.sender_password,
            "company_id": self.company_id,
        }
        # If a session_id is provided we don't need user credentials.
        if not self.session_id:
            required["user_id"] = self.user_id
            required["user_password"] = self.user_password

        missing = [k for k, v in required.items() if not v]
        if missing:
            raise InvalidConfigException(
                f"Missing required credential(s): {', '.join(missing)}"
            )
