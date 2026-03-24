"""Company / configuration API module."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import BaseApi


class Company(BaseApi):
    """Access company-level configuration objects in Sage Intacct."""

    object_name = "COMPANY"

    # ------------------------------------------------------------------ #
    # Company info                                                         #
    # ------------------------------------------------------------------ #

    def get_company_info(
        self, fields: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """Return the top-level company record."""
        results = self._client.query("COMPANY", fields=fields, max_rows=1)
        return results[0] if results else None

    # ------------------------------------------------------------------ #
    # Users & Roles                                                        #
    # ------------------------------------------------------------------ #

    def get_users(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all user records (USERINFO)."""
        return self._client.query_all(
            "USERINFO", fields=fields, filters=filters, page_size=page_size
        )

    def get_roles(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all security role records (ROLES)."""
        return self._client.query_all("ROLES", fields=fields, filters=filters)

    # ------------------------------------------------------------------ #
    # Dimensions / segments                                               #
    # ------------------------------------------------------------------ #

    def get_projects(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all project records (PROJECT)."""
        return self._client.query_all(
            "PROJECT", fields=fields, filters=filters, page_size=page_size
        )

    def get_employees(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all employee records (EMPLOYEE)."""
        return self._client.query_all(
            "EMPLOYEE", fields=fields, filters=filters, page_size=page_size
        )

    def get_items(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return all item / product records (ITEM)."""
        return self._client.query_all(
            "ITEM", fields=fields, filters=filters, page_size=page_size
        )

    def get_classes(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all class dimension records (CLASS)."""
        return self._client.query_all("CLASS", fields=fields, filters=filters)

    def get_currencies(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Return all currency records (CURRENCY)."""
        return self._client.query_all("CURRENCY", fields=fields, filters=filters)

    def get_exchange_rates(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return exchange rate records (EXCHANGERATE)."""
        return self._client.query_all(
            "EXCHANGERATE", fields=fields, filters=filters, page_size=page_size
        )
