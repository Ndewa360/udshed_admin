# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class SitePublic(Document):
	def validate(self):
		for champ in ("linkedin", "facebook", "x_twitter", "youtube"):
			valeur = (self.get(champ) or "").strip()
			if valeur and not valeur.startswith("https://"):
				frappe.throw(f"Le lien {self.meta.get_label(champ)} doit commencer par https://", title="Site public")
			self.set(champ, valeur)

	def on_update(self):
		# Les pages publiques sont mises en cache : les régénérer avec les nouvelles informations.
		frappe.website.utils.clear_cache()
