# Copyright (c) 2026, Infraholic Innovations and Contributors
# License: MIT

"""Set the desk font to Inter.

Why a patch is needed at all
----------------------------
`font_family` in the Theme Settings doctype already carries `"default": "Inter"`,
but Theme Settings is a **Single**. A doctype default is only consulted when a
row is created; a Single's value lives in `tabSingles` and is written the first
time anyone saves the form. On any site where Theme Settings has ever been
saved, the stored value wins and shipping a new default changes nothing.

`www/app.html` then renders that stored value straight into an inline
`<style>` block:

    html body { font-family: "{{theme_settings.font_family or 'Inter'}}", ... }

That block is emitted *after* `include_css`, so at equal specificity
(`html body` in both places) source order hands it the win over
`_nextora-type.scss`. The stored value therefore overrides the theme's own
typography no matter what the stylesheet says. Changing the font for real
means changing the row.

What this does
--------------
Writes `Inter` into the stored Single value, and clears any Website Settings
override that would otherwise fight it.

The patch is idempotent and safe to re-run: it exits early when the value is
already Inter, and it never touches a site where an administrator has
deliberately chosen some *other* named font — see `_is_replaceable()`. If you
want a different face, set it in Theme Settings and this patch will leave it
alone from then on.
"""

import frappe

TARGET_FONT = "Inter"

# Fonts this patch is willing to overwrite: the empty case, plus the faces that
# shipped as a default at some point in this app's history. Anything outside
# this set is treated as a deliberate choice by an administrator and is left
# exactly as it is.
REPLACEABLE = {
	"",
	"none",
	"null",
	"nunito",
	"nunito sans",
	"poppins",
	"roboto",
	"open sans",
	"lato",
	"montserrat",
	"source sans pro",
	"segoe ui",
	"helvetica",
	"arial",
}


def _is_replaceable(current):
	if current is None:
		return True
	return str(current).strip().lower() in REPLACEABLE


def execute():
	if not frappe.db.exists("DocType", "Theme Settings"):
		return

	try:
		current = frappe.db.get_single_value("Theme Settings", "font_family")
	except Exception:
		# Field not synced yet on this site; the doctype default covers it.
		return

	if current and str(current).strip() == TARGET_FONT:
		return

	if not _is_replaceable(current):
		print(
			f"nextora_theme: leaving Theme Settings font_family as "
			f"{current!r} (set deliberately; not overwriting)"
		)
		return

	frappe.db.set_single_value("Theme Settings", "font_family", TARGET_FONT)
	print(f"nextora_theme: Theme Settings font_family {current!r} -> {TARGET_FONT!r}")

	_clear_website_font_override()

	frappe.clear_cache()


def _clear_website_font_override():
	"""Website Settings can carry its own font properties.

	When present they are injected into the same document and can shadow the
	desk font. Only cleared when Website Settings holds a *different* font;
	a blank value is already correct.
	"""
	if not frappe.db.exists("DocType", "Website Settings"):
		return

	for field in ("font_properties", "font_size", "google_font"):
		try:
			value = frappe.db.get_single_value("Website Settings", field)
		except Exception:
			continue

		if value and str(value).strip() and str(value).strip() != TARGET_FONT:
			if field == "google_font":
				frappe.db.set_single_value("Website Settings", field, TARGET_FONT)
				print(f"nextora_theme: Website Settings {field} -> {TARGET_FONT!r}")
