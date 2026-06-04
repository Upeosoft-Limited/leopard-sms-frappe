app_name = "leopardsms"
app_title = "Leopard SMS"
app_publisher = "Upeo Soft"
app_description = "SMS Leopard bulk SMS integration for Frappe"
app_email = "upeosoft@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "leopardsms",
# 		"logo": "/assets/leopardsms/logo.png",
# 		"title": "Leopard SMS",
# 		"route": "/leopardsms",
# 		"has_permission": "leopardsms.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/leopardsms/css/leopardsms.css"
# app_include_js = "/assets/leopardsms/js/leopardsms.js"

# include js, css files in header of web template
# web_include_css = "/assets/leopardsms/css/leopardsms.css"
# web_include_js = "/assets/leopardsms/js/leopardsms.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "leopardsms/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "leopardsms/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "leopardsms.utils.jinja_methods",
# 	"filters": "leopardsms.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "leopardsms.install.before_install"
# after_install = "leopardsms.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "leopardsms.uninstall.before_uninstall"
# after_uninstall = "leopardsms.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "leopardsms.utils.before_app_install"
# after_app_install = "leopardsms.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "leopardsms.utils.before_app_uninstall"
# after_app_uninstall = "leopardsms.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "leopardsms.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"leopardsms.tasks.all"
# 	],
# 	"daily": [
# 		"leopardsms.tasks.daily"
# 	],
# 	"hourly": [
# 		"leopardsms.tasks.hourly"
# 	],
# 	"weekly": [
# 		"leopardsms.tasks.weekly"
# 	],
# 	"monthly": [
# 		"leopardsms.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "leopardsms.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "leopardsms.event.get_events"
# }
#
# To route Frappe's built-in SMS sending through SMS Leopard, uncomment the
# following. Left disabled by default so it does not interfere with any other
# SMS gateway configured on this site.
# override_whitelisted_methods = {
# 	"frappe.core.doctype.sms_settings.sms_settings.send_sms": "leopardsms.utils.smsleopard.send_sms_frappe_compat"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "leopardsms.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["leopardsms.utils.before_request"]
# after_request = ["leopardsms.utils.after_request"]

# Job Events
# ----------
# before_job = ["leopardsms.utils.before_job"]
# after_job = ["leopardsms.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"leopardsms.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

