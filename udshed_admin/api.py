# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Fonctions publiées pour les sites clients."""

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import now_datetime

MAILLONS_MAX = 100


@frappe.whitelist(allow_guest=True, methods=["GET"])
@rate_limit(limit=60, seconds=3600)
def licence_courante(numero=None):
	"""Licence courante de la lignée de `numero` (la licence installée sur le site qui demande).

	Le site doit connaître un numéro déjà émis pour lui : on suit les remplacements jusqu'à la
	licence active. Une clé n'est pas un secret (signée, liée aux domaines du site).
	"""
	numero = (numero or "").strip()
	lic = frappe.db.get_value("Licence Client", numero, ["name", "statut", "remplacee_par", "cle"],
							  as_dict=True) if numero else None
	if not lic:
		return {"statut": "inconnue"}
	for _ in range(MAILLONS_MAX):
		if lic.statut != "Remplacée" or not lic.remplacee_par:
			break
		lic = frappe.db.get_value("Licence Client", lic.remplacee_par, ["name", "statut", "remplacee_par", "cle"],
								  as_dict=True)
	if lic.statut == "Révoquée":
		return {"statut": "revoquee"}
	if lic.statut != "Active":
		return {"statut": "inconnue"}
	if lic.name != numero:
		frappe.db.set_value("Licence Client", lic.name, "livree_le", now_datetime(), update_modified=False)
	return {"statut": "active", "numero": lic.name, "cle": lic.cle}
