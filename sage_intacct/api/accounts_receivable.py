"""Accounts Receivable API module."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import BaseApi


class AccountsReceivable(BaseApi):
    """Access Accounts Receivable objects in Sage Intacct."""

    object_name = "ARINVOICE"

    # ------------------------------------------------------------------ #
    # Customers                                                            #
    # ------------------------------------------------------------------ #

    def get_customers(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all customer records."""
        return self._client.query_all(
            "CUSTOMER", fields=fields, filters=filters, page_size=page_size
        )

    def get_customer_by_id(
        self,
        customer_id: str,
        fields: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Return a single customer by its CUSTOMERID."""
        results = self._client.read_by_name(
            "CUSTOMER", names=[customer_id], fields=fields
        )
        return results[0] if results else None

    # ------------------------------------------------------------------ #
    # AR Invoices                                                          #
    # ------------------------------------------------------------------ #

    def get_invoices(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all AR invoice headers."""
        return self._client.query_all(
            "ARINVOICE", fields=fields, filters=filters, page_size=page_size
        )

    def get_invoice_lines(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return AR invoice line items (ARINVOICEITEM)."""
        return self._client.query_all(
            "ARINVOICEITEM", fields=fields, filters=filters, page_size=page_size
        )

    def get_invoice_by_key(
        self,
        record_no: str,
        fields: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Return a single AR invoice by its RECORDNO."""
        results = self._client.read("ARINVOICE", keys=[record_no], fields=fields)
        return results[0] if results else None

    # ------------------------------------------------------------------ #
    # AR Payments / Adjustments                                           #
    # ------------------------------------------------------------------ #

    def get_payments(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return AR payment records (ARPYMT)."""
        return self._client.query_all(
            "ARPYMT", fields=fields, filters=filters, page_size=page_size
        )

    def get_adjustments(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return AR adjustment records (ARADJUSTMENT)."""
        return self._client.query_all(
            "ARADJUSTMENT", fields=fields, filters=filters, page_size=page_size
        )

    # ------------------------------------------------------------------ #
    # Sales Orders                                                         #
    # ------------------------------------------------------------------ #

    def get_sales_orders(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return sales order headers (SODOCUMENT)."""
        return self._client.query_all(
            "SODOCUMENT", fields=fields, filters=filters, page_size=page_size
        )
