# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Clés secrètes du propriétaire d'Udshed.

- production : fichier PEM dont le chemin est dans le site_config.json du site d'administration
  (`udshed_cle_secrete_production`), hors de la base et hors de tout dépôt ;
- développement : la clé de l'équipe (`~/.config/udshed/cle_developpement.pem` ou UDSHED_CLE_DEV),
  valable seulement pour des sites locaux.
"""

import frappe

from udshed.licence import signature
from udshed.licence.verification import est_hote_developpement

CONFIG_PRODUCTION = "udshed_cle_secrete_production"


class CleSecreteAbsente(frappe.ValidationError):
	pass


def chemin(type_cle):
	if type_cle == "developpement":
		return signature.chemin_cle_dev()
	valeur = frappe.conf.get(CONFIG_PRODUCTION)
	if not valeur:
		frappe.throw(f"La clé secrète de production n'est pas configurée ({CONFIG_PRODUCTION} dans "
					 "site_config.json).", CleSecreteAbsente, title="Clé secrète absente")
	return valeur


def secrete(type_cle):
	"""Clé Ed25519 qui signe les licences et les demandes d'indicateurs de ce type."""
	emplacement = chemin(type_cle)
	try:
		return signature.charger_secrete(emplacement)
	except FileNotFoundError:
		frappe.throw(f"Clé secrète de {type_cle} introuvable : {emplacement}", CleSecreteAbsente,
					 title="Clé secrète absente")
	except ValueError as e:
		frappe.throw(f"Clé secrète de {type_cle} illisible : {e}", CleSecreteAbsente, title="Clé secrète")


def type_pour(hote):
	"""Type de clé qu'un site accepte : développement pour un site local, production sinon."""
	return "developpement" if est_hote_developpement(hote) else "production"
