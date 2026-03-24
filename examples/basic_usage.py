"""Basic usage examples for the Sage Intacct connector.

Set the following environment variables before running:
    INTACCT_SENDER_ID
    INTACCT_SENDER_PASSWORD
    INTACCT_COMPANY_ID
    INTACCT_USER_ID
    INTACCT_USER_PASSWORD
"""

from sage_intacct import Credentials, SageIntacctClient
from sage_intacct.api import (
    AccountsPayable,
    AccountsReceivable,
    CashManagement,
    Company,
    GeneralLedger,
)


def main():
    # ------------------------------------------------------------------
    # 1. Build credentials (from environment variables here)
    # ------------------------------------------------------------------
    creds = Credentials.from_env()

    # Or supply them directly:
    # creds = Credentials(
    #     sender_id="my_sender",
    #     sender_password="sender_secret",
    #     company_id="ACME",
    #     user_id="api_user",
    #     user_password="user_secret",
    # )

    # ------------------------------------------------------------------
    # 2. Create the low-level client
    # ------------------------------------------------------------------
    client = SageIntacctClient(creds)

    # Optionally exchange credentials for a session token so subsequent
    # calls reuse the session (recommended for scripts making many calls):
    # session_id = client.get_session()
    # print(f"Session token: {session_id}")

    # ------------------------------------------------------------------
    # 3. Use the high-level API modules
    # ------------------------------------------------------------------

    # --- General Ledger ------------------------------------------------
    gl = GeneralLedger(client)

    print("=== GL Accounts ===")
    accounts = gl.get_accounts(fields=["ACCOUNTNO", "TITLE", "ACCOUNTTYPE"])
    for acct in accounts[:5]:
        print(f"  {acct.get('ACCOUNTNO')} | {acct.get('TITLE')} | {acct.get('ACCOUNTTYPE')}")

    print("\n=== Journal Entries (last 10) ===")
    entries = gl.get_journal_entries(
        fields=["RECORDNO", "BATCH_DATE", "BATCH_TITLE", "TOTALDEBITS"],
        max_rows=10,
    )
    for e in entries:
        print(f"  #{e.get('RECORDNO')} {e.get('BATCH_DATE')} – {e.get('BATCH_TITLE')}")

    # --- Accounts Payable ----------------------------------------------
    ap = AccountsPayable(client)

    print("\n=== Active Vendors ===")
    vendors = ap.get_vendors(
        fields=["VENDORID", "NAME", "STATUS"],
        filters="STATUS = 'active'",
    )
    for v in vendors[:5]:
        print(f"  {v.get('VENDORID')} | {v.get('NAME')}")

    print("\n=== Open AP Bills ===")
    bills = ap.get_bills(
        fields=["RECORDNO", "VENDORNAME", "TOTALDUE", "WHENCREATED"],
        filters="PAYMENTSTATUS = 'open'",
        max_rows=10,
    )
    for b in bills:
        print(f"  #{b.get('RECORDNO')} {b.get('VENDORNAME')} – ${b.get('TOTALDUE')}")

    # --- Accounts Receivable -------------------------------------------
    ar = AccountsReceivable(client)

    print("\n=== Open AR Invoices ===")
    invoices = ar.get_invoices(
        fields=["RECORDNO", "CUSTOMERNAME", "TOTALDUE", "WHENCREATED"],
        filters="STATE = 'open'",
        max_rows=10,
    )
    for inv in invoices:
        print(f"  #{inv.get('RECORDNO')} {inv.get('CUSTOMERNAME')} – ${inv.get('TOTALDUE')}")

    # --- Cash Management -----------------------------------------------
    cm = CashManagement(client)

    print("\n=== Checking Accounts ===")
    bank_accounts = cm.get_checking_accounts(fields=["BANKACCOUNTID", "NAME", "CURRENCY"])
    for ba in bank_accounts:
        print(f"  {ba.get('BANKACCOUNTID')} | {ba.get('NAME')} ({ba.get('CURRENCY')})")

    # --- Company -------------------------------------------------------
    co = Company(client)

    print("\n=== Employees ===")
    employees = co.get_employees(fields=["EMPLOYEEID", "PERSONALINFO.FIRSTNAME", "PERSONALINFO.LASTNAME"])
    for emp in employees[:5]:
        print(f"  {emp.get('EMPLOYEEID')}")

    # ------------------------------------------------------------------
    # 4. Low-level client usage (arbitrary objects / raw queries)
    # ------------------------------------------------------------------

    # Inspect fields available on any object:
    print("\n=== VENDOR field metadata (first 5) ===")
    vendor_fields = client.inspect("VENDOR")
    for f in vendor_fields[:5]:
        print(f"  {f['name']} ({f['datatype']}) required={f['required']}")

    # Fetch specific records by key:
    # record = client.read("APBILL", keys=["1234"])

    # Paginate manually:
    page1 = client.query("GLACCOUNT", fields=["ACCOUNTNO", "TITLE"], max_rows=100, offset=0)
    print(f"\nPage 1 of GLACCOUNT: {len(page1)} records")


if __name__ == "__main__":
    main()
