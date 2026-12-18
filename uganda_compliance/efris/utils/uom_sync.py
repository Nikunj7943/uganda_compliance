"""EFRIS unit-of-measure codes.

The UOM list is owned by the site: which units are enabled, and whether they take
decimals, is a business choice. The app only owns the EFRIS code of each unit, so it
sets just that field. A fixture cannot do this, because importing a fixture row
rewrites the whole record, switching units on or off and resetting
``must_be_whole_number``.
"""

import json

import frappe


def sync_efris_uoms():
	"""Set ``efris_uom_code`` on every UOM listed in efris/data/uom_codes.json.

	Existing units keep their enabled and whole-number settings. A unit that is
	missing is created disabled, so the dropdown does not fill up with codes the
	site never uses; enable it from the UOM list when needed.
	"""
	path = frappe.get_app_path("uganda_compliance", "efris", "data", "uom_codes.json")
	with open(path) as f:
		rows = json.load(f)

	for row in rows:
		name, code = row["name"], row.get("efris_uom_code")
		if frappe.db.exists("UOM", name):
			if frappe.db.get_value("UOM", name, "efris_uom_code") != code:
				frappe.db.set_value("UOM", name, "efris_uom_code", code, update_modified=False)
		else:
			frappe.get_doc(
				{
					"doctype": "UOM",
					"uom_name": row.get("uom_name") or name,
					"efris_uom_code": code,
					"enabled": 0,
					"must_be_whole_number": row.get("must_be_whole_number") or 0,
				}
			).insert(ignore_permissions=True)
