"""Unit tests for SageIntacctClient (no real network calls)."""

import textwrap
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import MagicMock, patch

from sage_intacct import (
    Credentials,
    SageIntacctClient,
    ApiException,
    AuthenticationException,
    InvalidConfigException,
    RequestException,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

VENDOR_SUCCESS_XML = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <response>
      <control>
        <status>success</status>
        <senderid>test_sender</senderid>
        <controlid>ctrl-1</controlid>
      </control>
      <operation>
        <authentication>
          <status>success</status>
          <userid>apiuser</userid>
          <companyid>ACME</companyid>
          <sessiontimestamp>2024-01-01T00:00:00</sessiontimestamp>
        </authentication>
        <result>
          <status>success</status>
          <function>readByQuery</function>
          <controlid>{func_id}</controlid>
          <data listtype="VENDOR" count="2" totalcount="2" numremaining="0" resultId="">
            <VENDOR>
              <RECORDNO>1</RECORDNO>
              <VENDORID>V-001</VENDORID>
              <NAME>Acme Supplies</NAME>
              <STATUS>active</STATUS>
            </VENDOR>
            <VENDOR>
              <RECORDNO>2</RECORDNO>
              <VENDORID>V-002</VENDORID>
              <NAME>Widget Co</NAME>
              <STATUS>active</STATUS>
            </VENDOR>
          </data>
        </result>
      </operation>
    </response>
""")

AUTH_FAILURE_XML = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <response>
      <control>
        <status>success</status>
      </control>
      <operation>
        <authentication>
          <status>failure</status>
        </authentication>
        <errormessage>
          <error>
            <errorno>XL03000006</errorno>
            <description>Sign-in information is incorrect</description>
            <correction>Make sure your login name and password are correct.</correction>
          </error>
        </errormessage>
      </operation>
    </response>
""")

VENDOR_EMPTY_XML = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <response>
      <control>
        <status>success</status>
      </control>
      <operation>
        <authentication>
          <status>success</status>
        </authentication>
        <result>
          <status>success</status>
          <function>readByQuery</function>
          <controlid>{func_id}</controlid>
          <data listtype="VENDOR" count="0" totalcount="2" numremaining="0" resultId="">
          </data>
        </result>
      </operation>
    </response>
""")

FUNCTION_FAILURE_XML = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <response>
      <control>
        <status>success</status>
      </control>
      <operation>
        <authentication>
          <status>success</status>
        </authentication>
        <result>
          <status>failure</status>
          <function>readByQuery</function>
          <controlid>{func_id}</controlid>
          <errormessage>
            <error>
              <errorno>QU16000001</errorno>
              <description2>Object BADOBJ not found</description2>
              <correction>Check the object name.</correction>
            </error>
          </errormessage>
        </result>
      </operation>
    </response>
""")


def _make_creds(**kwargs) -> Credentials:
    defaults = dict(
        sender_id="sender",
        sender_password="spwd",
        company_id="ACME",
        user_id="apiuser",
        user_password="upwd",
    )
    defaults.update(kwargs)
    return Credentials(**defaults)


def _make_client(**kwargs) -> SageIntacctClient:
    return SageIntacctClient(_make_creds(), **kwargs)


def _mock_post(xml_template: str):
    """Return a mock that injects the func_id from the request XML."""

    def _side_effect(url, data=None, **kw):
        # Extract the controlid from the <function> element in the payload.
        # Note: ElementTree does not support @attr XPath syntax, so we use attrib.
        root = ET.fromstring(data.decode() if isinstance(data, bytes) else data)
        func_el = root.find("operation/content/function")
        func_id = func_el.attrib.get("controlid", "") if func_el is not None else ""

        response = MagicMock()
        response.text = xml_template.replace("{func_id}", func_id)
        response.raise_for_status = MagicMock()
        return response

    return _side_effect


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestCredentials(unittest.TestCase):
    def test_validate_passes_with_full_creds(self):
        creds = _make_creds()
        creds.validate()  # should not raise

    def test_validate_fails_missing_sender(self):
        creds = _make_creds(sender_id="")
        with self.assertRaises(InvalidConfigException) as ctx:
            creds.validate()
        self.assertIn("sender_id", str(ctx.exception))

    def test_validate_session_id_skips_user_creds(self):
        creds = Credentials(
            sender_id="s",
            sender_password="p",
            company_id="C",
            session_id="sess-xyz",
        )
        creds.validate()  # should not raise

    def test_from_env(self, monkeypatch=None):
        import os

        env = {
            "INTACCT_SENDER_ID": "env_sender",
            "INTACCT_SENDER_PASSWORD": "env_spwd",
            "INTACCT_COMPANY_ID": "env_co",
            "INTACCT_USER_ID": "env_user",
            "INTACCT_USER_PASSWORD": "env_pass",
        }
        with patch.dict(os.environ, env):
            creds = Credentials.from_env()
        self.assertEqual(creds.sender_id, "env_sender")
        self.assertEqual(creds.company_id, "env_co")


class TestClientXmlBuilding(unittest.TestCase):
    def setUp(self):
        self.client = _make_client()

    def test_request_contains_sender_id(self):
        req = self.client._build_request(ET.Element("readByQuery"), "ctrl-1", "fn-1")
        self.assertEqual(req.findtext("control/senderid"), "sender")

    def test_request_contains_login_block(self):
        req = self.client._build_request(ET.Element("readByQuery"), "ctrl-1", "fn-1")
        self.assertEqual(req.findtext("operation/authentication/login/userid"), "apiuser")

    def test_request_uses_session_when_provided(self):
        creds = _make_creds()
        creds.session_id = "my-session-token"
        client = SageIntacctClient(creds)
        req = client._build_request(ET.Element("readByQuery"), "ctrl-1", "fn-1")
        self.assertEqual(
            req.findtext("operation/authentication/sessionid"), "my-session-token"
        )
        self.assertIsNone(req.find("operation/authentication/login"))


class TestClientQueryParsing(unittest.TestCase):
    def setUp(self):
        self.client = _make_client()

    def test_query_returns_list_of_dicts(self):
        with patch.object(self.client._session, "post", side_effect=_mock_post(VENDOR_SUCCESS_XML)):
            result = self.client.query("VENDOR")
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["VENDORID"], "V-001")
        self.assertEqual(result[1]["NAME"], "Widget Co")

    def test_auth_failure_raises_authentication_exception(self):
        with patch.object(self.client._session, "post", side_effect=_mock_post(AUTH_FAILURE_XML)):
            with self.assertRaises(AuthenticationException):
                self.client.query("VENDOR")

    def test_function_failure_raises_api_exception(self):
        with patch.object(self.client._session, "post", side_effect=_mock_post(FUNCTION_FAILURE_XML)):
            with self.assertRaises(ApiException) as ctx:
                self.client.query("BADOBJ")
        self.assertIn("QU16000001", str(ctx.exception))

    def test_query_all_paginates(self):
        """query_all should stop when a page returns fewer rows than page_size."""
        call_count = 0

        def _paginated_post(url, data=None, **kw):
            nonlocal call_count
            call_count += 1
            func_el = ET.fromstring(data.decode() if isinstance(data, bytes) else data).find(
                "operation/content/function"
            )
            func_id = func_el.attrib.get("controlid", "") if func_el is not None else ""

            # First page: return 2 rows; second page: return 0 (empty page stops pagination)
            template = VENDOR_SUCCESS_XML if call_count == 1 else VENDOR_EMPTY_XML
            resp = MagicMock()
            resp.text = template.replace("{func_id}", func_id)
            resp.raise_for_status = MagicMock()
            return resp

        with patch.object(self.client._session, "post", side_effect=_paginated_post):
            result = self.client.query_all("VENDOR", page_size=2)
        # First page returns 2 rows == page_size, so it fetches again.
        # Second page returns 0 rows < page_size, stops.
        self.assertEqual(len(result), 2)
        self.assertEqual(call_count, 2)


class TestParseResponse(unittest.TestCase):
    def setUp(self):
        self.client = _make_client()

    def test_bad_xml_raises_request_exception(self):
        with self.assertRaises(RequestException):
            self.client._parse_response("not xml at all", "fn-1")

    def test_control_failure_raises_request_exception(self):
        xml = textwrap.dedent("""\
            <response>
              <control><status>failure</status>
                <errormessage><error><errorno>E1</errorno><description>bad</description></error></errormessage>
              </control>
            </response>
        """)
        with self.assertRaises(RequestException):
            self.client._parse_response(xml, "fn-1")


if __name__ == "__main__":
    unittest.main()
