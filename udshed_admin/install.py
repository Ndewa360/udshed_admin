"""Réglages appliqués à l'installation d'udshed_admin (et repris par le correctif reglages_site_public)."""

import frappe


def after_install():
	reglages_site()


def reglages_site():
	"""Site en français, inscription publique fermée : seuls les comptes créés par l'administrateur se connectent."""
	frappe.db.set_single_value("System Settings", "language", "fr")
	frappe.db.set_single_value("Website Settings", "disable_signup", 1)
	frappe.db.set_single_value("Website Settings", "hide_footer_signup", 1)
	frappe.db.set_single_value("Website Settings", "title_prefix", "")
	frappe.clear_cache()
