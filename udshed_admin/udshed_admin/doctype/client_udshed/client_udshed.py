# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ClientUdshed(Document):
	def before_insert(self):
		# Le nom du document est l'établissement : le normaliser avant le nommage.
		self.validate()

	def validate(self):
		self.etablissement = " ".join((self.etablissement or "").split())
		if self.sigle:
			self.sigle = self.sigle.strip().upper()
