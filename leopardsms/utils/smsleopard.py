# Copyright (c) 2026, Upeo Soft and contributors
# For license information, please see license.txt

"""Core SMS Leopard integration utilities.

Wraps the SMS Leopard bulk SMS REST API (https://api.smsleopard.com).
"""

import json

import requests

import frappe
from frappe import _
from frappe.utils import now_datetime

API_BASE = "https://api.smsleopard.com/v1"
SEND_URL = f"{API_BASE}/sms/send"
BALANCE_URL = f"{API_BASE}/balance"
REQUEST_TIMEOUT = 30


def _get_settings():
	"""Load Leopard SMS Settings. Throws if disabled or missing credentials."""
	settings = frappe.get_cached_doc("Leopard SMS Settings")

	if not settings.enabled:
		frappe.throw(_("Leopard SMS is disabled. Enable it in Leopard SMS Settings."))

	api_key = settings.api_key
	api_secret = settings.get_password("api_secret") if settings.api_secret else None

	if not api_key or not api_secret:
		frappe.throw(_("Leopard SMS credentials are not configured. Set API Key and API Secret."))

	return settings, api_key, api_secret


def _normalise_number(number):
	"""Normalise a single phone number to Kenyan 254XXXXXXXXX format.

	Handles spaces, leading +, and local 07xx / 01xx (10 digit) numbers.
	"""
	if number is None:
		return ""

	# Strip all whitespace and remove a leading +
	cleaned = "".join(str(number).split())
	cleaned = cleaned.lstrip("+")

	# Keep digits only (drops stray separators like - or ())
	cleaned = "".join(ch for ch in cleaned if ch.isdigit())

	if not cleaned:
		return ""

	# Local format: 0712345678 (10 digits starting with 0) -> 254712345678
	if len(cleaned) == 10 and cleaned.startswith("0"):
		cleaned = "254" + cleaned[1:]

	# Bare 9-digit subscriber number (712345678) -> 254712345678
	elif len(cleaned) == 9 and not cleaned.startswith("254"):
		cleaned = "254" + cleaned

	return cleaned


def normalise_numbers(recipients):
	"""Accept a str, comma-separated str, or list; return a deduplicated normalised list."""
	if recipients is None:
		return []

	if isinstance(recipients, str):
		parts = recipients.split(",")
	elif isinstance(recipients, (list, tuple, set)):
		# Each element may itself be a comma-separated string
		parts = []
		for item in recipients:
			if isinstance(item, str):
				parts.extend(item.split(","))
			else:
				parts.append(item)
	else:
		parts = [recipients]

	result = []
	seen = set()
	for part in parts:
		normalised = _normalise_number(part)
		if normalised and normalised not in seen:
			seen.add(normalised)
			result.append(normalised)

	return result


def _log_sms(
	recipients,
	message,
	status,
	sender_id=None,
	api_response=None,
	error_message=None,
	total_cost=0,
	reference_doctype=None,
	reference_name=None,
):
	"""Insert an SMS Log document. Never raises — failures are logged silently."""
	try:
		settings = frappe.get_cached_doc("Leopard SMS Settings")
		if not settings.log_sms:
			return

		if isinstance(recipients, (list, tuple, set)):
			recipients_list = list(recipients)
		else:
			recipients_list = normalise_numbers(recipients)

		if isinstance(api_response, (dict, list)):
			api_response_str = json.dumps(api_response, indent=2, default=str)
		else:
			api_response_str = api_response

		doc = frappe.get_doc(
			{
				"doctype": "SMS Log",
				"sent_at": now_datetime(),
				"sender_id": sender_id,
				"status": status,
				"recipients": ", ".join(recipients_list),
				"recipients_count": len(recipients_list),
				"message": message,
				"total_cost": total_cost or 0,
				"api_response": api_response_str,
				"error_message": error_message,
				"reference_doctype": reference_doctype,
				"reference_name": reference_name,
			}
		)
		doc.insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(title="Leopard SMS: failed to write SMS Log")


def send_sms(
	recipients,
	message,
	sender_id=None,
	reference_doctype=None,
	reference_name=None,
	raise_on_error=True,
):
	"""Send an SMS to one or more recipients via the SMS Leopard API.

	Returns the raw API response dict. On failure, an SMS Log entry with status
	"Failed" is written; if ``raise_on_error`` is True the exception is re-raised.
	"""
	if not message or not str(message).strip():
		frappe.throw(_("SMS message cannot be empty."))

	settings, api_key, api_secret = _get_settings()
	sender_id = sender_id or settings.sender_id

	numbers = normalise_numbers(recipients)
	if not numbers:
		frappe.throw(_("No valid recipient phone numbers were provided."))

	params = {
		"message": message,
		"destination": ",".join(numbers),
		"source": sender_id,
	}

	try:
		response = requests.get(
			SEND_URL,
			params=params,
			auth=(api_key, api_secret),
			timeout=REQUEST_TIMEOUT,
		)
	except requests.exceptions.Timeout:
		error_message = "Request to SMS Leopard timed out."
		_log_sms(
			numbers, message, "Failed", sender_id,
			error_message=error_message, reference_doctype=reference_doctype,
			reference_name=reference_name,
		)
		if raise_on_error:
			frappe.throw(_(error_message))
		return {"success": False, "error": error_message}
	except Exception as exc:
		error_message = f"SMS Leopard request failed: {exc}"
		_log_sms(
			numbers, message, "Failed", sender_id,
			error_message=error_message, reference_doctype=reference_doctype,
			reference_name=reference_name,
		)
		if raise_on_error:
			frappe.throw(_(error_message))
		return {"success": False, "error": error_message}

	# Parse JSON body (may be missing on error responses)
	try:
		data = response.json()
	except ValueError:
		data = {}

	if response.status_code not in (200, 201) or not data.get("success"):
		error_message = data.get("message") or f"HTTP {response.status_code}: {response.text[:500]}"
		_log_sms(
			numbers, message, "Failed", sender_id,
			api_response=data or response.text, error_message=error_message,
			reference_doctype=reference_doctype, reference_name=reference_name,
		)
		if raise_on_error:
			frappe.throw(_("SMS Leopard error: {0}").format(error_message))
		return data or {"success": False, "error": error_message}

	# Compute cost and status from the recipients array
	api_recipients = data.get("recipients") or []
	total_cost = 0
	queued = 0
	for rec in api_recipients:
		try:
			total_cost += float(rec.get("cost") or 0)
		except (TypeError, ValueError):
			pass
		if (rec.get("status") or "").lower() == "queued":
			queued += 1

	if api_recipients and queued == len(api_recipients):
		status = "Queued"
	elif queued > 0:
		status = "Partial"
	else:
		status = "Failed"

	_log_sms(
		numbers, message, status, sender_id,
		api_response=data, total_cost=total_cost,
		reference_doctype=reference_doctype, reference_name=reference_name,
	)

	return data


def get_balance():
	"""Fetch the account balance from SMS Leopard. Returns the balance as a float."""
	settings, api_key, api_secret = _get_settings()

	try:
		response = requests.get(
			BALANCE_URL,
			auth=(api_key, api_secret),
			timeout=REQUEST_TIMEOUT,
		)
	except requests.exceptions.Timeout:
		frappe.throw(_("Request to SMS Leopard balance endpoint timed out."))
	except Exception as exc:
		frappe.throw(_("SMS Leopard balance request failed: {0}").format(exc))

	if response.status_code != 200:
		frappe.throw(
			_("SMS Leopard balance error: HTTP {0}: {1}").format(
				response.status_code, response.text[:500]
			)
		)

	try:
		data = response.json()
	except ValueError:
		frappe.throw(_("SMS Leopard returned an invalid balance response."))

	return float(data.get("balance") or 0)


@frappe.whitelist()
def send_sms_whitelisted(
	recipients, message, sender_id=None, reference_doctype=None, reference_name=None
):
	"""Whitelisted wrapper around :func:`send_sms`."""
	return send_sms(
		recipients,
		message,
		sender_id=sender_id,
		reference_doctype=reference_doctype,
		reference_name=reference_name,
	)


@frappe.whitelist()
def fetch_balance_whitelisted():
	"""Whitelisted wrapper around :func:`get_balance`."""
	return get_balance()


def send_sms_frappe_compat(receiver_list, msg, sender_name="", success_msg=True):
	"""Drop-in shim matching Frappe's built-in ``frappe.core.doctype.sms_settings.send_sms``.

	Allows overriding the core ``send_sms`` whitelisted method (see hooks.py).
	"""
	response = send_sms(
		receiver_list,
		msg,
		sender_id=sender_name or None,
		raise_on_error=True,
	)

	if success_msg:
		frappe.msgprint(_("SMS sent successfully"), alert=True)

	return response
