# Copyright (c) 2026, Upeo Soft and contributors
# For license information, please see license.txt

"""Bulk and templated SMS helpers built on top of :mod:`leopardsms.utils.smsleopard`."""

import json

import frappe

from leopardsms.utils.smsleopard import normalise_numbers, send_sms


def send_to_list(
	numbers,
	message,
	sender_id=None,
	reference_doctype=None,
	reference_name=None,
	batch_size=100,
):
	"""Send ``message`` to ``numbers`` in batches of ``batch_size``.

	Returns a list of raw API response dicts (one per batch).
	"""
	normalised = normalise_numbers(numbers)
	if not normalised:
		frappe.throw(frappe._("No valid recipient phone numbers were provided."))

	batch_size = int(batch_size) or 100
	responses = []
	for start in range(0, len(normalised), batch_size):
		batch = normalised[start : start + batch_size]
		response = send_sms(
			batch,
			message,
			sender_id=sender_id,
			reference_doctype=reference_doctype,
			reference_name=reference_name,
			raise_on_error=False,
		)
		responses.append(response)

	return responses


def send_to_doctype_field(
	doctype,
	phone_field,
	message,
	filters=None,
	merge_fields=None,
	sender_id=None,
	batch_size=100,
):
	"""Send SMS to phone numbers pulled from records of ``doctype``.

	When ``merge_fields`` is provided, the message is treated as a template and
	rendered per record with ``str.format(**record)``, sending one-by-one.
	Otherwise all numbers are batched through :func:`send_to_list`.

	Returns a summary: ``{"sent": int, "failed": int, "skipped": int}``.
	"""
	if isinstance(filters, str) and filters:
		filters = json.loads(filters)

	# Build the field list we need to fetch
	fields = [phone_field]
	if merge_fields:
		if isinstance(merge_fields, str):
			merge_fields = [f.strip() for f in merge_fields.split(",") if f.strip()]
		for f in merge_fields:
			if f not in fields:
				fields.append(f)

	records = frappe.get_all(doctype, filters=filters or None, fields=fields)

	sent = 0
	failed = 0
	skipped = 0

	if merge_fields:
		# Personalised, one message per record
		for record in records:
			raw_number = record.get(phone_field)
			numbers = normalise_numbers(raw_number)
			if not numbers:
				skipped += 1
				continue

			try:
				personalised = message.format(**record)
			except (KeyError, IndexError, ValueError):
				skipped += 1
				continue

			try:
				response = send_sms(
					numbers,
					personalised,
					sender_id=sender_id,
					reference_doctype=doctype,
					reference_name=record.get("name"),
					raise_on_error=False,
				)
				if response and response.get("success"):
					sent += 1
				else:
					failed += 1
			except Exception:
				failed += 1
	else:
		# Collect all numbers and batch them
		numbers = []
		for record in records:
			normalised = normalise_numbers(record.get(phone_field))
			if normalised:
				numbers.extend(normalised)
			else:
				skipped += 1

		numbers = normalise_numbers(numbers)  # dedupe across records
		if numbers:
			responses = send_to_list(
				numbers,
				message,
				sender_id=sender_id,
				reference_doctype=doctype,
				batch_size=batch_size,
			)
			for response in responses:
				recipients = (response or {}).get("recipients") or []
				for rec in recipients:
					if (rec.get("status") or "").lower() == "queued":
						sent += 1
					else:
						failed += 1
				if not response or not response.get("success"):
					# Whole batch failed with no per-recipient detail
					if not recipients:
						failed += 1

	return {"sent": sent, "failed": failed, "skipped": skipped}


@frappe.whitelist()
def send_bulk_whitelisted(numbers_json, message, sender_id=None):
	"""Whitelisted bulk send. ``numbers_json`` is a JSON string of a numbers array."""
	numbers = json.loads(numbers_json)
	return send_to_list(numbers, message, sender_id=sender_id)
