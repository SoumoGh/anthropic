"""Core HTTP client for the Sage Intacct XML Gateway API."""

from __future__ import annotations

import uuid
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional
from xml.dom import minidom

import requests

from .auth import Credentials
from .exceptions import (
    ApiException,
    AuthenticationException,
    RequestException,
    SessionException,
)

_API_URL = "https://api.intacct.com/ia/xml/xmlgw.php"
_DTD_VERSION = "3.0"


class SageIntacctClient:
    """Low-level client that wraps the Sage Intacct XML Web Services API.

    Usage::

        from sage_intacct import SageIntacctClient, Credentials

        creds = Credentials(
            sender_id="my_sender",
            sender_password="secret",
            company_id="ACME",
            user_id="apiuser",
            user_password="apipass",
        )
        client = SageIntacctClient(creds)
        results = client.query("VENDOR", fields=["VENDORID", "NAME", "STATUS"])
    """

    def __init__(
        self,
        credentials: Credentials,
        api_url: str = _API_URL,
        timeout: int = 30,
        verify_ssl: bool = True,
    ) -> None:
        credentials.validate()
        self._creds = credentials
        self._api_url = api_url
        self._timeout = timeout
        self._verify_ssl = verify_ssl
        self._session: requests.Session = requests.Session()
        self._session.headers.update({"Content-Type": "application/xml"})

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def get_session(self) -> str:
        """Exchange login credentials for a session token.

        Returns the session ID string and caches it on the credentials
        object so subsequent calls reuse the token.
        """
        function_xml = ET.Element("getSession")
        response = self._execute_function("getSession", function_xml)
        session_id = _text(response, "sessionid")
        if not session_id:
            raise SessionException("getSession returned no sessionid")
        self._creds.session_id = session_id
        return session_id

    def query(
        self,
        object_name: str,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        max_rows: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Run a readByQuery / query against a single Intacct object.

        Args:
            object_name: Intacct object API name, e.g. ``"VENDOR"``.
            fields: List of field names to return. ``None`` returns all.
            filters: A raw Intacct query filter string, e.g.
                ``"STATUS = 'active' AND WHENCREATED > '01/01/2023'"``
            max_rows: Page size (max 1000 per Intacct limit).
            offset: Zero-based row offset for pagination.

        Returns:
            A list of dicts, one per record.
        """
        func = ET.Element("readByQuery")
        ET.SubElement(func, "object").text = object_name
        ET.SubElement(func, "fields").text = (
            ",".join(fields) if fields else "*"
        )
        ET.SubElement(func, "query").text = filters or ""
        ET.SubElement(func, "pagesize").text = str(min(max_rows, 1000))
        ET.SubElement(func, "offset").text = str(offset)

        response = self._execute_function("readByQuery", func)
        return _parse_data(response, object_name)

    def query_all(
        self,
        object_name: str,
        fields: Optional[List[str]] = None,
        filters: Optional[str] = None,
        page_size: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Fetch all pages for a query, returning a flat list of records."""
        records: List[Dict[str, Any]] = []
        offset = 0
        while True:
            page = self.query(
                object_name,
                fields=fields,
                filters=filters,
                max_rows=page_size,
                offset=offset,
            )
            records.extend(page)
            if len(page) < page_size:
                break
            offset += page_size
        return records

    def read(
        self,
        object_name: str,
        keys: List[str],
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch specific records by their internal RECORDNO / key.

        Args:
            object_name: Intacct object API name.
            keys: List of record key strings.
            fields: Fields to return; ``None`` returns all.
        """
        func = ET.Element("read")
        ET.SubElement(func, "object").text = object_name
        ET.SubElement(func, "keys").text = ",".join(keys)
        ET.SubElement(func, "fields").text = (
            ",".join(fields) if fields else "*"
        )
        response = self._execute_function("read", func)
        return _parse_data(response, object_name)

    def read_by_name(
        self,
        object_name: str,
        names: List[str],
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch records by their user-facing name/ID field.

        Args:
            object_name: Intacct object API name.
            names: List of record name strings (e.g. vendor IDs).
            fields: Fields to return; ``None`` returns all.
        """
        func = ET.Element("readByName")
        ET.SubElement(func, "object").text = object_name
        ET.SubElement(func, "keys").text = ",".join(names)
        ET.SubElement(func, "fields").text = (
            ",".join(fields) if fields else "*"
        )
        response = self._execute_function("readByName", func)
        return _parse_data(response, object_name)

    def inspect(self, object_name: str) -> List[Dict[str, str]]:
        """Return field metadata for an Intacct object.

        Returns a list of dicts with keys: ``name``, ``datatype``,
        ``required``, ``readonly``, ``label``.
        """
        func = ET.Element("inspect")
        func.set("detail", "1")
        ET.SubElement(func, "object").text = object_name

        response = self._execute_function("inspect", func)
        fields: List[Dict[str, str]] = []
        for field_el in response.iter("Field"):
            fields.append(
                {
                    "name": _text(field_el, "Name") or "",
                    "datatype": _text(field_el, "DATATYPE") or "",
                    "required": _text(field_el, "REQUIRED") or "false",
                    "readonly": _text(field_el, "READONLY") or "false",
                    "label": _text(field_el, "LABEL") or "",
                }
            )
        return fields

    # ------------------------------------------------------------------
    # Internal XML machinery
    # ------------------------------------------------------------------

    def _execute_function(
        self, function_name: str, function_element: ET.Element
    ) -> ET.Element:
        """Wrap *function_element* in a full request envelope and POST it."""
        control_id = str(uuid.uuid4())
        func_id = str(uuid.uuid4())

        request_el = self._build_request(function_element, control_id, func_id)
        xml_payload = ET.tostring(request_el, encoding="unicode")

        try:
            resp = self._session.post(
                self._api_url,
                data=xml_payload.encode("utf-8"),
                timeout=self._timeout,
                verify=self._verify_ssl,
            )
            resp.raise_for_status()
        except requests.RequestException as exc:
            raise RequestException(f"HTTP request failed: {exc}") from exc

        return self._parse_response(resp.text, func_id)

    def _build_request(
        self,
        function_element: ET.Element,
        control_id: str,
        func_id: str,
    ) -> ET.Element:
        """Assemble the full <request> XML tree."""
        request = ET.Element("request")

        # <control> block
        control = ET.SubElement(request, "control")
        ET.SubElement(control, "senderid").text = self._creds.sender_id
        ET.SubElement(control, "password").text = self._creds.sender_password
        ET.SubElement(control, "controlid").text = control_id
        ET.SubElement(control, "uniqueid").text = "false"
        ET.SubElement(control, "dtdversion").text = _DTD_VERSION
        ET.SubElement(control, "includewhitespace").text = "false"

        # <operation> block
        operation = ET.SubElement(request, "operation")

        # <authentication>
        auth = ET.SubElement(operation, "authentication")
        if self._creds.session_id:
            ET.SubElement(auth, "sessionid").text = self._creds.session_id
        else:
            login = ET.SubElement(auth, "login")
            ET.SubElement(login, "userid").text = self._creds.user_id
            ET.SubElement(login, "companyid").text = self._creds.company_id
            ET.SubElement(login, "password").text = self._creds.user_password
            if self._creds.entity_id:
                ET.SubElement(login, "locationid").text = self._creds.entity_id

        # <content>
        content = ET.SubElement(operation, "content")
        function_wrapper = ET.SubElement(content, "function")
        function_wrapper.set("controlid", func_id)
        function_wrapper.append(function_element)

        return request

    def _parse_response(self, xml_text: str, func_id: str) -> ET.Element:
        """Parse the API response XML and raise on errors."""
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError as exc:
            raise RequestException(f"Could not parse API response XML: {exc}") from exc

        # Check top-level <control> status
        ctrl_status = _text(root, "control/status")
        if ctrl_status == "failure":
            err = root.find("control/errormessage/error")
            raise RequestException(
                _build_error_message(err, "Control block error")
            )

        # Check <authentication> status
        auth_status = _text(root, "operation/authentication/status")
        if auth_status == "failure":
            err = root.find("operation/errormessage/error")
            raise AuthenticationException(
                _build_error_message(err, "Authentication failed")
            )

        # Find the matching <result> by controlid
        for result in root.iter("result"):
            if result.findtext("controlid") == func_id:
                status = result.findtext("status")
                if status == "failure":
                    err = result.find("errormessage/error")
                    msg = _build_error_message(err, "API function returned failure")
                    raise ApiException(
                        msg,
                        error_no=_text(err, "errorno") if err is not None else None,
                        description=_text(err, "description2") if err is not None else None,
                        correction=_text(err, "correction") if err is not None else None,
                    )
                # Return the <data> child (or the whole result if absent)
                data_el = result.find("data")
                return data_el if data_el is not None else result

        raise RequestException(
            f"No result element found for controlid {func_id}"
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _text(element: Optional[ET.Element], path: str) -> Optional[str]:
    """Safe .findtext that returns None instead of empty string on miss."""
    if element is None:
        return None
    val = element.findtext(path)
    return val if val else None


def _parse_data(data_el: ET.Element, object_name: str) -> List[Dict[str, Any]]:
    """Convert a <data> element into a list of record dicts."""
    records: List[Dict[str, Any]] = []
    # Intacct wraps rows in an element named after the object
    for record_el in data_el.findall(object_name):
        record: Dict[str, Any] = {}
        for child in record_el:
            record[child.tag] = child.text
        records.append(record)
    return records


def _build_error_message(error_el: Optional[ET.Element], default: str) -> str:
    if error_el is None:
        return default
    parts = []
    for tag in ("errorno", "description", "description2", "correction"):
        val = error_el.findtext(tag)
        if val:
            parts.append(val)
    return " | ".join(parts) if parts else default
