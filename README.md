<div align="center">

# Leopard SMS for Frappe & ERPNext

**Send transactional and bulk SMS from Frappe and ERPNext through the [SMS Leopard](https://www.smsleopard.com/) gateway.**

A production-ready Frappe app that integrates the SMS Leopard bulk SMS API into your Frappe/ERPNext site — send single messages, run bulk campaigns, deliver personalised notifications, track every message in an audit log, and monitor your account balance, all from Python, the REST API, or the Frappe Desk.

[![Frappe](https://img.shields.io/badge/Frappe-v14%20%7C%20v15-0089FF)](https://frappeframework.com)
[![ERPNext](https://img.shields.io/badge/ERPNext-compatible-0089FF)](https://erpnext.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](license.txt)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
  - [Send a single SMS (Python)](#1-send-a-single-sms-python)
  - [Send bulk SMS to a list](#2-send-bulk-sms-to-a-list)
  - [Send to records of any DocType](#3-send-to-records-of-any-doctype)
  - [Personalised / merge-field SMS](#4-personalised--merge-field-sms)
  - [Check account balance](#5-check-account-balance)
  - [Call from the REST API / JavaScript](#6-call-from-the-rest-api--javascript)
  - [Drop-in replacement for Frappe's built-in SMS](#7-drop-in-replacement-for-frappes-built-in-sms)
- [Phone Number Normalisation](#phone-number-normalisation)
- [SMS Log & Auditing](#sms-log--auditing)
- [API Reference](#api-reference)
- [Permissions](#permissions)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

**Leopard SMS** is an open-source [Frappe Framework](https://frappeframework.com) application that connects your site to the **SMS Leopard bulk SMS API** (`https://api.smsleopard.com`). It is designed for businesses operating in Kenya and across East Africa who need a reliable way to send SMS notifications, OTPs, reminders, marketing campaigns, and system alerts directly from [ERPNext](https://erpnext.com) or any custom Frappe app.

Whether you want to notify a customer that their invoice is ready, blast a promotion to thousands of contacts, or send appointment reminders pulled straight from a DocType, Leopard SMS gives you a clean, well-tested Python and REST interface with full delivery logging.

## Features

- ✅ **Single & bulk SMS** — send to one number or thousands, automatically split into safe batches.
- ✅ **Send straight from any DocType** — pull phone numbers from Customers, Leads, Contacts, Students, Employees, or any custom doctype using filters.
- ✅ **Personalised messages** — render per-recipient templates with merge fields (e.g. `Hi {first_name}, your balance is {balance}`).
- ✅ **Automatic Kenyan number normalisation** — `0712 345 678`, `+254712345678`, and `254712345678` all resolve to the correct `254XXXXXXXXX` format.
- ✅ **Complete audit trail** — every send is written to an **SMS Log** with status, cost, recipients, and the raw API response.
- ✅ **Balance monitoring** — fetch and cache your SMS Leopard account balance from the Desk or via the API.
- ✅ **Secure credential storage** — API secret stored as an encrypted Password field.
- ✅ **REST-ready** — whitelisted endpoints for sending and balance checks from JavaScript, mobile apps, or external systems.
- ✅ **Optional drop-in override** — route Frappe's native `send_sms` through SMS Leopard with a single hook.
- ✅ **Backend-only & dependency-light** — uses `requests`, which already ships with every Frappe bench.

## Requirements

- A working [Frappe Framework](https://github.com/frappe/frappe) v14 or v15 bench (ERPNext optional).
- An active [SMS Leopard](https://www.smsleopard.com/) account with an **API Key** and **API Secret**.
- A registered **Sender ID** (use `SMS_Leopard` for testing).
- Python 3.10+ (bundled with your Frappe bench).

## Installation

Install the app onto your bench and site with the standard [Bench CLI](https://github.com/frappe/bench) workflow.

**1. Download the app into your bench:**

```bash
cd $PATH_TO_YOUR_BENCH        # e.g. cd ~/frappe-bench
bench get-app https://github.com/Upeosoft-Limited/leopard-sms-frappe.git
```

> If your default branch differs, append `--branch <branch-name>`.

**2. Install the app on your site:**

```bash
bench --site your-site.localhost install-app leopardsms
```

**3. Run migrations to create the DocTypes:**

```bash
bench --site your-site.localhost migrate
```

**4. Restart / clear cache:**

```bash
# Production (supervisor-managed):
bench restart

# Development bench:
bench --site your-site.localhost clear-cache
```

**5. Verify the installation:**

```bash
bench --site your-site.localhost list-apps
# leopardsms should appear in the list
```

## Configuration

Before sending any messages, add your SMS Leopard credentials.

1. Log in to your Frappe/ERPNext Desk.
2. Search for **Leopard SMS Settings** in the Awesome Bar (or go to `/app/leopard-sms-settings`).
3. Fill in the following fields and **Save**:

| Field | Description |
|-------|-------------|
| **API Key** | Your SMS Leopard API key (used as the Basic Auth username). |
| **API Secret** | Your SMS Leopard API secret (stored encrypted). |
| **Sender ID** | The approved Sender ID / source. Use `SMS_Leopard` while testing. |
| **Enabled** | Master switch. Sending is blocked when unchecked. |
| **Log All SMS** | When checked, every send creates an **SMS Log** entry. |
| **Cached Balance (KES)** | Read-only — populated by *Fetch Balance*. |
| **Balance Fetched On** | Read-only — timestamp of the last balance refresh. |

> 💡 To check your live balance from the Desk, open **Leopard SMS Settings** and run the **Fetch Balance** action (available as the `fetch_balance` method on the document).

## Usage

All sending logic lives in `leopardsms.utils.smsleopard` and `leopardsms.utils.bulk`. The examples below can be run from the Frappe console (`bench --site your-site.localhost console`), inside server scripts, hooks, scheduled jobs, or your own app code.

### 1. Send a single SMS (Python)

```python
from leopardsms.utils.smsleopard import send_sms

response = send_sms(
    recipients="0712345678",
    message="Hello from Leopard SMS!",
)
print(response)
# {'success': True, 'message': 'Sent to 1/1. Cost KES 0.90', 'recipients': [...]}
```

You can pass recipients as a single string, a comma-separated string, or a list:

```python
send_sms("0712345678,0722000000", "Your order has shipped.")
send_sms(["0712345678", "+254722000000"], "Your order has shipped.")
```

Link a message to a source document for traceability:

```python
send_sms(
    recipients=customer_phone,
    message=f"Invoice {invoice.name} is ready.",
    reference_doctype="Sales Invoice",
    reference_name=invoice.name,
)
```

### 2. Send bulk SMS to a list

`send_to_list` normalises and de-duplicates numbers, then sends them in batches (default 100 per request):

```python
from leopardsms.utils.bulk import send_to_list

numbers = ["0712345678", "0722000000", "254733000000"]
responses = send_to_list(
    numbers,
    "Flash sale today only — 20% off everything!",
    batch_size=100,
)
```

### 3. Send to records of any DocType

Pull phone numbers directly from any DocType using `frappe.get_all`-style filters:

```python
from leopardsms.utils.bulk import send_to_doctype_field

summary = send_to_doctype_field(
    doctype="Customer",
    phone_field="mobile_no",
    message="Our office will be closed on Monday for a public holiday.",
    filters={"disabled": 0, "customer_group": "Commercial"},
)
print(summary)   # {'sent': 240, 'failed': 2, 'skipped': 11}
```

Records with empty or invalid phone numbers are counted under `skipped`.

### 4. Personalised / merge-field SMS

Provide `merge_fields` to turn the message into a per-record template rendered with `str.format(**record)`. Each recipient receives a unique message:

```python
from leopardsms.utils.bulk import send_to_doctype_field

summary = send_to_doctype_field(
    doctype="Loan Account",
    phone_field="phone",
    message="Hi {borrower_name}, your loan balance is KES {balance}.",
    filters={"status": "Active"},
    merge_fields=["borrower_name", "balance"],
)
```

### 5. Check account balance

```python
from leopardsms.utils.smsleopard import get_balance

balance = get_balance()
print(balance)   # 1190.67
```

### 6. Call from the REST API / JavaScript

Three whitelisted endpoints are exposed for front-end and external use.

**Send an SMS:**

```bash
curl -X POST https://your-site.com/api/method/leopardsms.utils.smsleopard.send_sms_whitelisted \
  -H "Authorization: token <api_key>:<api_secret>" \
  -d "recipients=0712345678" \
  -d "message=Hello from the API"
```

**Send bulk (numbers as a JSON array string):**

```bash
curl -X POST https://your-site.com/api/method/leopardsms.utils.bulk.send_bulk_whitelisted \
  -H "Authorization: token <api_key>:<api_secret>" \
  -d 'numbers_json=["0712345678","0722000000"]' \
  -d "message=Bulk hello"
```

**Fetch balance:**

```bash
curl -X POST https://your-site.com/api/method/leopardsms.utils.smsleopard.fetch_balance_whitelisted \
  -H "Authorization: token <api_key>:<api_secret>"
```

From client-side JavaScript in the Desk:

```javascript
frappe.call({
    method: "leopardsms.utils.smsleopard.send_sms_whitelisted",
    args: {
        recipients: "0712345678",
        message: "Hello from the Desk",
    },
    callback: (r) => console.log(r.message),
});
```

### 7. Drop-in replacement for Frappe's built-in SMS

Leopard SMS ships with `send_sms_frappe_compat`, a shim matching the signature of Frappe's native `send_sms`. To route **all** of Frappe's built-in SMS through SMS Leopard, uncomment the override block in `leopardsms/hooks.py`:

```python
override_whitelisted_methods = {
    "frappe.core.doctype.sms_settings.sms_settings.send_sms": "leopardsms.utils.smsleopard.send_sms_frappe_compat"
}
```

Then run `bench --site your-site.localhost clear-cache`. This is **disabled by default** so it never interferes with other SMS gateways you may already use.

## Phone Number Normalisation

Leopard SMS automatically converts numbers to the international Kenyan format (`254XXXXXXXXX`, no `+`) required by the gateway. Whitespace, `+` prefixes, and local `0` prefixes are all handled:

| Input | Normalised output |
|-------|-------------------|
| `0712345678` | `254712345678` |
| `+254712345678` | `254712345678` |
| `254712345678` | `254712345678` |
| `" 0712 345 678 "` | `254712345678` |
| `712345678` | `254712345678` |

Lists are de-duplicated automatically, so the same number is never billed twice in one send.

## SMS Log & Auditing

When **Log All SMS** is enabled, every send creates an **SMS Log** record (`/app/sms-log`) capturing:

- **Sent At** — timestamp of the send.
- **Sender ID** — the source used.
- **Status** — `Queued` (all accepted), `Partial` (some accepted), or `Failed` (none accepted).
- **Phone Numbers** & **Recipients Count** — who it went to.
- **Message** — the exact text sent.
- **Total Cost** — summed from the gateway's per-recipient cost.
- **API Response** — the raw JSON returned by SMS Leopard.
- **Error Message** — populated on failure.
- **Reference Doctype / Reference Name** — links the message back to its source document.

The logging routine is intentionally fault-tolerant: a logging failure will **never** interrupt or break an actual SMS send.

## API Reference

### `leopardsms.utils.smsleopard`

| Function | Description |
|----------|-------------|
| `send_sms(recipients, message, sender_id=None, reference_doctype=None, reference_name=None, raise_on_error=True)` | Core send function. Returns the raw API response dict. |
| `get_balance()` | Returns the account balance as a `float`. |
| `normalise_numbers(recipients)` | Returns a de-duplicated, normalised list from a str / CSV / list. |
| `send_sms_whitelisted(...)` | Whitelisted REST wrapper around `send_sms`. |
| `fetch_balance_whitelisted()` | Whitelisted REST wrapper around `get_balance`. |
| `send_sms_frappe_compat(receiver_list, msg, sender_name="", success_msg=True)` | Drop-in shim for Frappe's native `send_sms`. |

### `leopardsms.utils.bulk`

| Function | Description |
|----------|-------------|
| `send_to_list(numbers, message, sender_id=None, reference_doctype=None, reference_name=None, batch_size=100)` | Batched bulk send to a list of numbers. |
| `send_to_doctype_field(doctype, phone_field, message, filters=None, merge_fields=None, sender_id=None, batch_size=100)` | Send to phone numbers from DocType records; supports personalisation. Returns `{"sent", "failed", "skipped"}`. |
| `send_bulk_whitelisted(numbers_json, message, sender_id=None)` | Whitelisted bulk send accepting a JSON array string of numbers. |

## Permissions

| DocType | System Manager | Sales Manager |
|---------|----------------|---------------|
| **Leopard SMS Settings** | Full access | — |
| **SMS Log** | Full CRUD | Read-only |

Adjust roles to fit your organisation via **Role Permissions Manager**.

## Troubleshooting

| Symptom | Likely cause & fix |
|---------|--------------------|
| `Leopard SMS is disabled` | Open **Leopard SMS Settings** and tick **Enabled**. |
| `Leopard SMS credentials are not configured` | Add a valid **API Key** and **API Secret**, then save. |
| `No valid recipient phone numbers were provided` | All numbers were empty/invalid after normalisation. Check the source data. |
| `Request to SMS Leopard timed out` | Network/firewall issue reaching `api.smsleopard.com`. Confirm outbound HTTPS is allowed. |
| Status shows `Failed` with an API message | Inspect the **API Response** field on the SMS Log; common causes are insufficient balance or an unapproved Sender ID. |
| Messages not logged | Ensure **Log All SMS** is enabled in settings. |

## Contributing

Contributions are welcome! This app uses [`pre-commit`](https://pre-commit.com/#installation) for formatting and linting (ruff, eslint, prettier, pyupgrade):

```bash
cd apps/leopardsms
pre-commit install
```

Please open an issue to discuss substantial changes before submitting a pull request.

## License

[MIT](license.txt) © [Upeosoft Limited](https://github.com/Upeosoft-Limited)
