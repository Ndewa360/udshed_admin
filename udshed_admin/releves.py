# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Relevé des indicateurs agrégés des sites clients en ligne (udshed.licence.indicateurs)."""

import json

import frappe
from frappe.utils import cint, get_datetime, now_datetime

from udshed.licence.indicateurs import signer_demande
from udshed_admin import cles

DELAI_RESEAU = 30


def interroger(site):
	"""Réponse brute du site (dict). Lève une exception si le site ne répond pas."""
	import requests

	params = signer_demande(cles.secrete(cles.type_pour(site.site_frappe)), site.site_frappe)
	r = requests.get(f"{site.url}/api/method/udshed.licence.indicateurs.lire", params=params,
					 headers={"Host": site.site_frappe} if site.url.startswith("http://") else None,
					 timeout=DELAI_RESEAU)
	if r.status_code >= 400:
		raise RuntimeError(f"HTTP {r.status_code} : {message_d_erreur(r)[:300]}")
	return r.json().get("message") or {}


def message_d_erreur(r):
	"""Message lisible d'une réponse d'erreur de Frappe."""
	try:
		corps = r.json()
	except ValueError:
		return r.text
	try:
		messages = [json.loads(m).get("message", m) for m in json.loads(corps.get("_server_messages") or "[]")]
	except (ValueError, AttributeError):
		messages = []
	return " ".join(str(m) for m in messages) or str(corps.get("exception") or r.text)


def enregistrer(site, d):
	inscriptions = d.get("inscriptions_annee") or {}
	licence = d.get("licence") or {}
	releve = frappe.get_doc({
		"doctype": "Releve Indicateurs",
		"site": site.name,
		"releve_le": now_datetime(),
		"version": d.get("version"),
		"statut_licence": licence.get("statut") if isinstance(licence, dict) else str(licence),
		"modules": ", ".join(d.get("modules_actifs") or []),
		"annee_academique": d.get("annee_academique"),
		"etudiants": cint(d.get("etudiants")),
		"inscriptions": sum(cint(v) for v in inscriptions.values()) if isinstance(inscriptions, dict) else cint(inscriptions),
		"enseignants": cint(d.get("enseignants")),
		"comptes_actifs": cint(d.get("comptes_actifs")),
		"comptes_connectes_30_jours": cint(d.get("comptes_connectes_30_jours")),
		"derniere_connexion": get_datetime(d["derniere_connexion"]) if d.get("derniere_connexion") else None,
		"donnees": json.dumps(d, ensure_ascii=False, indent=1, default=str),
	}).insert(ignore_permissions=True)
	site.db_set({"dernier_releve": releve.releve_le, "version_udshed": releve.version, "derniere_erreur": None})
	return releve


def relever(nom_site):
	site = frappe.get_doc("Site Client", nom_site)
	try:
		d = interroger(site)
	except Exception as e:
		site.db_set("derniere_erreur", f"{now_datetime():%Y-%m-%d %H:%M} — relevé : {e}"[:500])
		return None
	return enregistrer(site, d)


def quotidien():
	"""Tâche quotidienne : un relevé par site en ligne."""
	for nom_site in frappe.get_all("Site Client", filters={"connexion": "En ligne"}, pluck="name"):
		try:
			relever(nom_site)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"udshed_admin: relevé de {nom_site}")


@frappe.whitelist(methods=["POST"])
def relever_maintenant(site):
	frappe.only_for(("Administrateur Udshed", "Commercial Udshed"))
	releve = relever(site)
	if not releve:
		frappe.throw(frappe.db.get_value("Site Client", site, "derniere_erreur") or "Relevé impossible.",
					 title="Relevé")
	return releve.name
