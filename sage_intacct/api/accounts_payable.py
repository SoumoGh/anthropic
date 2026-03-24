"""Accounts Payable API module."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import BaseApi


class AccountsPayable(BaseApi):
    """Access Accounts Payable objects in Sage Intacct."""

    object_name = "APBILL"

    # ------------------------------------------------------------------ #
    # Vendors                                                              #
    # ------------------------------------------------------------------ #

    def get_vendors(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all vendor records."""
        return self._client.query_all(
            "VENDOR", fields=fields, filters=filters, page_size=page_size
        )

    def get_vendor_by_id(
        self,
        vendor_id: str,
        fields: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Return a single vendor by its VENDORID."""
        results = self._client.read_by_name("VENDOR", names=[vendor_id], fields=fields)
        return results[0] if results else None

    # ------------------------------------------------------------------ #
    # AP Bills (Vendor Invoices)                                          #
    # ------------------------------------------------------------------ #

    def get_bills(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all AP bill headers."""
        return self._client.query_all(
            "APBILL", fields=fields, filters=filters, page_size=page_size
        )

    def get_bill_lines(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return AP bill line items (APBILLITEM)."""
        return self._client.query_all(
            "APBILLITEM", fields=fields, filters=filters, page_size=page_size
        )

    def get_bill_by_key(
        self,
        record_no: str,
        fields: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Return a single AP bill by its RECORDNO."""
        results = self._client.read("APBILL", keys=[record_no], fields=fields)
        return results[0] if results else None

    # ------------------------------------------------------------------ #
    # AP Payments                                                         #
    # ------------------------------------------------------------------ #

    def get_payments(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all AP payment records (APPYMT)."""
        return self._client.query_all(
            "APPYMT", fields=fields, filters=filters, page_size=page_size
        )

    def get_payment_lines(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return AP payment detail lines (APPYMTDETAIL)."""
        return self._client.query_all(
            "APPYMTDETAIL", fields=fields, filters=filters, page_size=page_size
        )

    # ------------------------------------------------------------------ #
    # Purchase Orders                                                      #
    # ------------------------------------------------------------------ #

    def get_purchase_orders(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return purchase order headers (PODOCUMENT)."""
        return self._client.query_all(
            "PODOCUMENT", fields=fields, filters=filters, page_size=page_size
        )
