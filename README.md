# Sage Intacct Connector

A Python connector for reading data from **Sage Intacct** via its XML Web Services API.

## Features

- Session-based and credential-based authentication
- Auto-paginated `query_all` to fetch entire result sets
- High-level API modules for the most common Intacct objects:
  - **General Ledger** – accounts, journal entries, departments, locations
  - **Accounts Payable** – vendors, bills, payments, purchase orders
  - **Accounts Receivable** – customers, invoices, payments, sales orders
  - **Cash Management** – bank accounts, deposits, transfers, reconciliations
  - **Company** – users, employees, projects, items, currencies
- Low-level client for any Intacct object (`read`, `readByQuery`, `readByName`, `inspect`)
- Typed, structured exception hierarchy
- Zero dependencies beyond `requests`

## Installation

```bash
pip install -e .
# or
pip install requests
```

## Quick Start

### 1. Configure credentials

Either set environment variables:

```bash
export INTACCT_SENDER_ID=my_sender
export INTACCT_SENDER_PASSWORD=sender_secret
export INTACCT_COMPANY_ID=ACME
export INTACCT_USER_ID=api_user
export INTACCT_USER_PASSWORD=user_secret
# Optional – restrict to a sub-entity
export INTACCT_ENTITY_ID=US-WEST
```

Or pass them in code:

```python
from sage_intacct import Credentials

creds = Credentials(
    sender_id="my_sender",
    sender_password="sender_secret",
    company_id="ACME",
    user_id="api_user",
    user_password="user_secret",
)
```

### 2. Create a client

```python
from sage_intacct import SageIntacctClient, Credentials

creds = Credentials.from_env()
client = SageIntacctClient(creds)
```

### 3. Use the high-level API modules

```python
from sage_intacct.api import AccountsPayable, GeneralLedger

# Accounts Payable
ap = AccountsPayable(client)
vendors = ap.get_vendors(filters="STATUS = 'active'")
bills   = ap.get_bills(fields=["RECORDNO", "VENDORNAME", "TOTALDUE"])

# General Ledger
gl = GeneralLedger(client)
accounts = gl.get_accounts()
entries  = gl.get_journal_entries(filters="BATCH_DATE >= '01/01/2024'")
```

### 4. Or use the low-level client directly

```python
# Query any Intacct object
results = client.query(
    "PROJECT",
    fields=["PROJECTID", "NAME", "STATUS"],
    filters="STATUS = 'active'",
    max_rows=200,
)

# Auto-paginate across all records
all_vendors = client.query_all("VENDOR")

# Fetch by internal record number
record = client.read("APBILL", keys=["1234"])

# Fetch by user-facing ID
vendor = client.read_by_name("VENDOR", names=["V-001"])

# Inspect available fields
fields = client.inspect("VENDOR")
```

## API Modules

### `GeneralLedger`

| Method | Intacct object |
|---|---|
| `get_accounts()` | `GLACCOUNT` |
| `get_account_by_id(account_no)` | `GLACCOUNT` |
| `get_journal_entries()` | `GLBATCH` |
| `get_journal_entry_lines()` | `GLENTRY` |
| `get_account_balances()` | `GLACCOUNTBALANCE` |
| `get_departments()` | `DEPARTMENT` |
| `get_locations()` | `LOCATION` |

### `AccountsPayable`

| Method | Intacct object |
|---|---|
| `get_vendors()` | `VENDOR` |
| `get_vendor_by_id(vendor_id)` | `VENDOR` |
| `get_bills()` | `APBILL` |
| `get_bill_lines()` | `APBILLITEM` |
| `get_bill_by_key(record_no)` | `APBILL` |
| `get_payments()` | `APPYMT` |
| `get_payment_lines()` | `APPYMTDETAIL` |
| `get_purchase_orders()` | `PODOCUMENT` |

### `AccountsReceivable`

| Method | Intacct object |
|---|---|
| `get_customers()` | `CUSTOMER` |
| `get_customer_by_id(customer_id)` | `CUSTOMER` |
| `get_invoices()` | `ARINVOICE` |
| `get_invoice_lines()` | `ARINVOICEITEM` |
| `get_invoice_by_key(record_no)` | `ARINVOICE` |
| `get_payments()` | `ARPYMT` |
| `get_adjustments()` | `ARADJUSTMENT` |
| `get_sales_orders()` | `SODOCUMENT` |

### `CashManagement`

| Method | Intacct object |
|---|---|
| `get_checking_accounts()` | `CHECKINGACCOUNT` |
| `get_savings_accounts()` | `SAVINGSACCOUNT` |
| `get_deposits()` | `DEPOSIT` |
| `get_other_receipts()` | `OTHERRECEIPTS` |
| `get_charges()` | `BANKFEE` |
| `get_transfers()` | `TRANSFER` |
| `get_reconciliations()` | `BANKACCTRECON` |

### `Company`

| Method | Intacct object |
|---|---|
| `get_company_info()` | `COMPANY` |
| `get_users()` | `USERINFO` |
| `get_roles()` | `ROLES` |
| `get_projects()` | `PROJECT` |
| `get_employees()` | `EMPLOYEE` |
| `get_items()` | `ITEM` |
| `get_classes()` | `CLASS` |
| `get_currencies()` | `CURRENCY` |
| `get_exchange_rates()` | `EXCHANGERATE` |

Every API module also inherits these base methods:

```python
module.get(fields, filters, max_rows, offset)  # single page
module.get_all(fields, filters, page_size)      # auto-paginated
module.get_by_key(keys, fields)                 # by RECORDNO
module.get_by_id(ids, fields)                   # by user-facing ID
module.get_fields()                             # field metadata
```

## Exception Hierarchy

```
SageIntacctException
├── AuthenticationException   – invalid credentials / session
├── SessionException          – session token issues
├── ApiException              – Intacct returned a function-level error
├── RequestException          – HTTP or XML parse errors
└── InvalidConfigException    – missing required config values
```

## Session Tokens

For scripts making many API calls, exchange credentials for a session token once to avoid repeated authentication overhead:

```python
session_id = client.get_session()
# client now uses the session token automatically for all subsequent calls
```

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```
