"""Tests for the high-level API modules."""

import unittest
from unittest.mock import MagicMock

from sage_intacct.api import (
    AccountsPayable,
    AccountsReceivable,
    CashManagement,
    Company,
    GeneralLedger,
)


def _mock_client(return_value=None):
    client = MagicMock()
    client.query_all.return_value = return_value or []
    client.query.return_value = return_value or []
    client.read.return_value = return_value or []
    client.read_by_name.return_value = return_value or []
    client.inspect.return_value = return_value or []
    return client


SAMPLE_VENDOR = [{"VENDORID": "V-001", "NAME": "Acme", "STATUS": "active"}]
SAMPLE_INVOICE = [{"RECORDNO": "42", "DOCNO": "INV-001", "TOTALENTERED": "1000.00"}]
SAMPLE_ACCOUNT = [{"ACCOUNTNO": "1000", "TITLE": "Cash"}]


class TestGeneralLedger(unittest.TestCase):
    def test_get_accounts_calls_correct_object(self):
        client = _mock_client(SAMPLE_ACCOUNT)
        gl = GeneralLedger(client)
        result = gl.get_accounts()
        client.query_all.assert_called_once_with("GLACCOUNT", fields=None, filters=None, page_size=1000)
        self.assertEqual(result, SAMPLE_ACCOUNT)

    def test_get_account_by_id_returns_first_record(self):
        client = _mock_client(SAMPLE_ACCOUNT)
        gl = GeneralLedger(client)
        result = gl.get_account_by_id("1000")
        client.read_by_name.assert_called_once_with("GLACCOUNT", names=["1000"], fields=None)
        self.assertEqual(result, SAMPLE_ACCOUNT[0])

    def test_get_account_by_id_returns_none_when_empty(self):
        client = _mock_client([])
        gl = GeneralLedger(client)
        result = gl.get_account_by_id("9999")
        self.assertIsNone(result)

    def test_get_journal_entries(self):
        client = _mock_client()
        gl = GeneralLedger(client)
        gl.get_journal_entries()
        client.query_all.assert_called_once_with("GLBATCH", fields=None, filters=None, page_size=1000)

    def test_get_departments(self):
        client = _mock_client()
        gl = GeneralLedger(client)
        gl.get_departments()
        client.query_all.assert_called_once_with("DEPARTMENT", fields=None, filters=None)


class TestAccountsPayable(unittest.TestCase):
    def test_get_vendors(self):
        client = _mock_client(SAMPLE_VENDOR)
        ap = AccountsPayable(client)
        result = ap.get_vendors()
        client.query_all.assert_called_once_with("VENDOR", fields=None, filters=None, page_size=1000)
        self.assertEqual(result, SAMPLE_VENDOR)

    def test_get_vendor_by_id(self):
        client = _mock_client(SAMPLE_VENDOR)
        ap = AccountsPayable(client)
        result = ap.get_vendor_by_id("V-001")
        client.read_by_name.assert_called_once_with("VENDOR", names=["V-001"], fields=None)
        self.assertEqual(result, SAMPLE_VENDOR[0])

    def test_get_bills(self):
        client = _mock_client()
        ap = AccountsPayable(client)
        ap.get_bills(fields=["RECORDNO", "VENDORID"])
        client.query_all.assert_called_once_with(
            "APBILL", fields=["RECORDNO", "VENDORID"], filters=None, page_size=1000
        )

    def test_get_bill_by_key(self):
        client = _mock_client(SAMPLE_INVOICE)
        ap = AccountsPayable(client)
        result = ap.get_bill_by_key("42")
        client.read.assert_called_once_with("APBILL", keys=["42"], fields=None)
        self.assertEqual(result, SAMPLE_INVOICE[0])


class TestAccountsReceivable(unittest.TestCase):
    def test_get_customers(self):
        client = _mock_client()
        ar = AccountsReceivable(client)
        ar.get_customers()
        client.query_all.assert_called_once_with("CUSTOMER", fields=None, filters=None, page_size=1000)

    def test_get_invoices_with_filter(self):
        client = _mock_client(SAMPLE_INVOICE)
        ar = AccountsReceivable(client)
        ar.get_invoices(filters="STATUS = 'open'")
        client.query_all.assert_called_once_with(
            "ARINVOICE", fields=None, filters="STATUS = 'open'", page_size=1000
        )


class TestCashManagement(unittest.TestCase):
    def test_get_checking_accounts(self):
        client = _mock_client()
        cm = CashManagement(client)
        cm.get_checking_accounts()
        client.query_all.assert_called_once_with("CHECKINGACCOUNT", fields=None, filters=None)

    def test_get_deposits(self):
        client = _mock_client()
        cm = CashManagement(client)
        cm.get_deposits()
        client.query_all.assert_called_once_with("DEPOSIT", fields=None, filters=None, page_size=1000)


class TestCompany(unittest.TestCase):
    def test_get_employees(self):
        client = _mock_client()
        co = Company(client)
        co.get_employees()
        client.query_all.assert_called_once_with("EMPLOYEE", fields=None, filters=None, page_size=1000)

    def test_get_company_info_returns_none_when_empty(self):
        client = _mock_client([])
        co = Company(client)
        result = co.get_company_info()
        self.assertIsNone(result)

    def test_get_fields_delegates_to_inspect(self):
        client = _mock_client([{"name": "COMPANYID", "datatype": "TEXT"}])
        co = Company(client)
        result = co.get_fields()
        client.inspect.assert_called_once_with("COMPANY")
        self.assertEqual(result[0]["name"], "COMPANYID")


class TestBaseApiMethods(unittest.TestCase):
    """Test get / get_all / get_by_key / get_by_id from BaseApi via a concrete subclass."""

    def test_get_delegates_query(self):
        client = _mock_client(SAMPLE_VENDOR)
        ap = AccountsPayable(client)
        ap.get(fields=["VENDORID"], filters="STATUS='active'", max_rows=50, offset=10)
        client.query.assert_called_once_with(
            "APBILL",
            fields=["VENDORID"],
            filters="STATUS='active'",
            max_rows=50,
            offset=10,
        )

    def test_get_all_delegates_query_all(self):
        client = _mock_client()
        ap = AccountsPayable(client)
        ap.get_all()
        client.query_all.assert_called_once_with("APBILL", fields=None, filters=None, page_size=1000)

    def test_get_by_key_delegates_read(self):
        client = _mock_client()
        ap = AccountsPayable(client)
        ap.get_by_key(["1", "2"])
        client.read.assert_called_once_with("APBILL", keys=["1", "2"], fields=None)

    def test_get_by_id_delegates_read_by_name(self):
        client = _mock_client()
        ap = AccountsPayable(client)
        ap.get_by_id(["V-001"])
        client.read_by_name.assert_called_once_with("APBILL", names=["V-001"], fields=None)


if __name__ == "__main__":
    unittest.main()
