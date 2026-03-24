"""Base class shared by all high-level API modules."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..client import SageIntacctClient


class BaseApi:
    """Thin wrapper that delegates to :class:`~sage_intacct.client.SageIntacctClient`.

    Subclasses declare their default ``object_name`` and expose
    domain-friendly methods that call ``self._client.query / .read``.
    """

    object_name: str = ""

    def __init__(self, client: "SageIntacctClient") -> None:
        self._client = client

    # ------------------------------------------------------------------
    # Convenience pass-throughs
    # ------------------------------------------------------------------

    def get_all(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Return every record for this object (auto-paginated)."""
        return self._client.query_all(
            self.object_name, fields=fields, filters=filters, page_size=page_size
        )

    def get(
        self,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        max_rows: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Return one page of records."""
        return self._client.query(
            self.object_name,
            fields=fields,
            filters=filters,
            max_rows=max_rows,
            offset=offset,
        )

    def get_by_key(
        self,
        keys: List[str],
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch records by internal RECORDNO keys."""
        return self._client.read(self.object_name, keys=keys, fields=fields)

    def get_by_id(
        self,
        ids: List[str],
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch records by their user-facing ID / name."""
        return self._client.read_by_name(self.object_name, names=ids, fields=fields)

    def get_fields(self) -> List[Dict[str, str]]:
        """Return field metadata for this object."""
        return self._client.inspect(self.object_name)
