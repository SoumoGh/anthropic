"""Cash Management API module."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import BaseApi


class CashManagement(BaseApi):
    """Access Cash Management objects in Sage Intacct."""

    object_name = "CHECKINGACCOUNT"

    # ------------------------------------------------------------------ #
    # Bank Accounts                                                        #
    # ------------------------------------------------------------------ #

    def get_checking_accounts(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all checking (bank) account records."""
        return self._client.query_all(
            "CHECKINGACCOUNT", fields=fields, filters=filters
        )

    def get_savings_accounts(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all savings account records."""
        return self._client.query_all(
            "SAVINGSACCOUNT", fields=fields, filters=filters
        )

    # ------------------------------------------------------------------ #
    # Transactions                                                         #
    # ------------------------------------------------------------------ #

    def get_deposits(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return bank deposit records (DEPOSIT)."""
        return self._client.query_all(
            "DEPOSIT", fields=fields, filters=filters, page_size=page_size
        )

    def get_other_receipts(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return other-receipt records (OTHERRECEIPTS)."""
        return self._client.query_all(
            "OTHERRECEIPTS", fields=fields, filters=filters, page_size=page_size
        )

    def get_charges(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return bank charge / fee records (BANKFEE)."""
        return self._client.query_all(
            "BANKFEE", fields=fields, filters=filters, page_size=page_size
        )

    def get_transfers(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return fund-transfer records (TRANSFER)."""
        return self._client.query_all(
            "TRANSFER", fields=fields, filters=filters, page_size=page_size
        )

    # ------------------------------------------------------------------ #
    # Reconciliation                                                       #
    # ------------------------------------------------------------------ #

    def get_reconciliations(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return bank reconciliation records (BANKACCTRECON)."""
        return self._client.query_all(
            "BANKACCTRECON", fields=fields, filters=filters, page_size=page_size
        )
