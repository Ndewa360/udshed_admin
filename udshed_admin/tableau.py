# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Tableau de bord du centre : licences, activité et sites muets."""

import frappe
from frappe.utils import date_diff, getdate, now_datetime, time_diff_in_hours, today

JOURS_ECHEANCE = 60  # licences à renouveler bientôt
JOURS_MUET = 7  # site en ligne sans relevé réussi depuis


def _dernier_releve(site):
	r = frappe.get_all("Releve Indicateurs", filters={"site": site}, order_by="releve_le desc", limit=1,
					   fields=["etudiants", "inscriptions", "enseignants", "comptes_connectes_30_jours",
							   "derniere_connexion", "statut_licence", "annee_academique"])
	return r[0] if r else {}


def ligne(site):
	jours = date_diff(site.echeance, today()) if site.echeance else None
	muet = site.connexion == "En ligne" and (
		not site.dernier_releve or time_diff_in_hours(now_datetime(), site.dernier_releve) > JOURS_MUET * 24)
	alertes = []
	if not site.licence_active:
		alertes.append("sans licence")
	elif jours is not None and jours < 0:
		alertes.append("licence expirée")
	elif jours is not None and jours <= JOURS_ECHEANCE:
		alertes.append(f"échéance dans {jours} j")
	if muet:
		alertes.append("aucun relevé depuis plus de 7 jours" if site.dernier_releve else "jamais relevé")
	return {
		"site": site.name, "client": site.client, "connexion": site.connexion, "hebergement": site.hebergement,
		"licence": site.licence_active, "echeance": site.echeance, "jours_restants": jours,
		"version": site.version_udshed, "dernier_releve": site.dernier_releve, "erreur": site.derniere_erreur,
		"muet": muet, "alertes": alertes, **_dernier_releve(site.name),
	}


@frappe.whitelist()
def donnees():
	frappe.only_for(("Administrateur Udshed", "Commercial Udshed"))
	sites = frappe.get_all("Site Client", fields=["name", "client", "connexion", "hebergement", "licence_active",
												  "echeance", "version_udshed", "dernier_releve", "derniere_erreur"],
						   order_by="client asc, name asc")
	lignes = [ligne(s) for s in sites]
	return {
		"resume": {
			"clients_actifs": frappe.db.count("Client Udshed", {"statut": "Actif"}),
			"prospects": frappe.db.count("Client Udshed", {"statut": "Prospect"}),
			"sites": len(lignes),
			"a_renouveler": sum(1 for l in lignes if l["licence"] and l["jours_restants"] is not None
								and l["jours_restants"] <= JOURS_ECHEANCE),
			"sans_licence": sum(1 for l in lignes if not l["licence"]),
			"muets": sum(1 for l in lignes if l["muet"]),
			"etudiants": sum(l.get("etudiants") or 0 for l in lignes),
			"demandes": frappe.db.count("Demande Contact", {"statut": "Nouvelle"}),
		},
		"lignes": lignes,
		"jours_echeance": JOURS_ECHEANCE,
	}
