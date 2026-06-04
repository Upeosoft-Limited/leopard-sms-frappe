# Copyright (c) 2026, Upeo Soft and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class LeopardSMSSettings(Document):
	@frappe.whitelist()
	def fetch_balance(self):
		"""Fetch the current account balance from the SMS Leopard API and cache it."""
		from leopardsms.utils.smsleopard import get_balance

		balance = get_balance()
		self.cached_balance = balance
		self.balance_fetched_on = now_datetime()
		self.save()

		frappe.msgprint(
			_("Balance fetched: KES {0}").format(frappe.utils.fmt_money(balance)),
			title=_("Balance Updated"),
			indicator="green",
		)
		return balance
