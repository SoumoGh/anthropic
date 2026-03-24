"""General Ledger API module."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import BaseApi


class GeneralLedger(BaseApi):
    """Access General Ledger objects in Sage Intacct."""

    # ------------------------------------------------------------------ #
    # GL Accounts                                                          #
    # ------------------------------------------------------------------ #

    object_name = "GLACCOUNT"

    def get_accounts(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all GL accounts."""
        return self._client.query_all(
            "GLACCOUNT", fields=fields, filters=filters, page_size=page_size
        )

    def get_account_by_id(
        self,
        account_no: str,
        fields: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Return a single GL account by its account number."""
        results = self._client.read_by_name(
            "GLACCOUNT", names=[account_no], fields=fields
        )
        return results[0] if results else None

    # ------------------------------------------------------------------ #
    # Journal Entries / GL Batches                                        #
    # ------------------------------------------------------------------ #

    def get_journal_entries(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all posted GL journal-entry batches (GLBATCH)."""
        return self._client.query_all(
            "GLBATCH", fields=fields, filters=filters, page_size=page_size
        )

    def get_journal_entry_lines(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return GL journal-entry detail lines (GLENTRY)."""
        return self._client.query_all(
            "GLENTRY", fields=fields, filters=filters, page_size=page_size
        )

    # ------------------------------------------------------------------ #
    # Account Balances                                                     #
    # ------------------------------------------------------------------ #

    def get_account_balances(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return GL account balance summary records (GLACCOUNTBALANCE)."""
        return self._client.query_all(
            "GLACCOUNTBALANCE",
            fields=fields,
            filters=filters,
            page_size=page_size,
        )

    # ------------------------------------------------------------------ #
    # Departments & Locations                                             #
    # ------------------------------------------------------------------ #

    def get_departments(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all departments."""
        return self._client.query_all("DEPARTMENT", fields=fields, filters=filters)

    def get_locations(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all locations / entities."""
        return self._client.query_all("LOCATION", fields=fields, filters=filters)
