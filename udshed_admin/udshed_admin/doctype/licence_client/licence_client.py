# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Licence émise pour un site client.

Une licence émise ne change plus : la clé est signée à la création. Renouveler, ajouter un module ou
un domaine émet une nouvelle licence, et la précédente du même site passe « Remplacée ».
"""

import uuid

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, now_datetime, today

from udshed.licence import signature
from udshed.licence.verification import est_hote_developpement
from udshed.modules import MODULES, nom, prerequis_manquants
from udshed_admin import cles

ROLE_ADMIN = "Administrateur Udshed"


def nouveau_numero():
	return f"UD-{uuid.uuid4().hex[:10].upper()}"


class LicenceClient(Document):
	def before_insert(self):
		self.numero = nouveau_numero()

	def modules(self):
		return [c for c in MODULES if self.get(f"module_{c}")]

	def validate(self):
		if self.is_new():
			self.emettre()

	def emettre(self):
		site = frappe.get_doc("Site Client", self.site)
		self.client = site.client
		domaines = site.domaines()
		if self.type_cle == "developpement":
			hors = [d for d in domaines if not est_hote_developpement(d.removeprefix("*."))]
			if hors:
				frappe.throw(f"Une licence de développement ne vaut que pour des sites locaux (*.localhost) : "
							 f"{', '.join(hors)}.", title="Licence")
		manquants = prerequis_manquants(self.modules())
		if manquants:
			frappe.throw("<br>".join(f"{nom(c)} exige : {', '.join(nom(p) for p in ps)}."
									 for c, ps in manquants.items()), title="Modules")
		if self.echeance and getdate(self.echeance) < getdate(today()):
			frappe.throw("L'échéance est déjà passée.", title="Licence")
		self.domaines = "\n".join(domaines)
		self.emise_le = today()
		self.statut = "Active"
		self.remplacee_par = None
		self.livree_le = None
		etablissement = frappe.db.get_value("Client Udshed", self.client, "etablissement") or self.client
		self.cle = signature.signer(
			cles.secrete(self.type_cle), client=etablissement, domaines=domaines, modules=self.modules(),
			type_cle=self.type_cle, echeance=getdate(self.echeance) if self.echeance else None,
			numero=self.numero, sans_filigrane=bool(self.sans_filigrane), emise_le=getdate(self.emise_le))

	def after_insert(self):
		for ancienne in frappe.get_all("Licence Client", filters={"site": self.site, "statut": "Active",
																   "name": ("!=", self.name)}, pluck="name"):
			frappe.db.set_value("Licence Client", ancienne, {"statut": "Remplacée", "remplacee_par": self.name})
		frappe.db.set_value("Site Client", self.site, {"licence_active": self.name, "echeance": self.echeance})

	def on_trash(self):
		frappe.throw("Une licence émise ne se supprime pas : révoquez-la.", title="Licence")


def _admin():
	frappe.only_for(ROLE_ADMIN)


@frappe.whitelist(methods=["POST"])
def revoquer(name):
	"""Le centre ne livre plus cette licence. Une clé déjà installée reste valable jusqu'à son
	échéance : la vérification se fait hors ligne."""
	_admin()
	doc = frappe.get_doc("Licence Client", name)
	if doc.statut == "Révoquée":
		return doc.statut
	doc.db_set("statut", "Révoquée")
	if frappe.db.get_value("Site Client", doc.site, "licence_active") == doc.name:
		frappe.db.set_value("Site Client", doc.site, {"licence_active": None, "echeance": None})
	return doc.statut


@frappe.whitelist(methods=["POST"])
def envoyer(name):
	"""Envoie la clé au site client (en ligne) ; il l'installe si elle est valable et plus récente."""
	_admin()
	import requests

	doc = frappe.get_doc("Licence Client", name)
	if doc.statut != "Active":
		frappe.throw("Seule une licence active peut être envoyée.", title="Licence")
	site = frappe.get_doc("Site Client", doc.site)
	if site.connexion != "En ligne":
		frappe.throw("Ce site est hors ligne : transmettez la clé à l'établissement.", title="Licence")
	try:
		r = requests.post(f"{site.url}/api/method/udshed.licence.livraison.recevoir", data={"cle": doc.cle},
						  headers={"Host": site.site_frappe} if site.url.startswith("http://") else None,
						  timeout=30)
		r.raise_for_status()
		reponse = r.json().get("message") or {}
	except Exception as e:
		site.db_set("derniere_erreur", f"{now_datetime():%Y-%m-%d %H:%M} — envoi de {doc.name} : {e}"[:500])
		frappe.throw(f"Le site n'a pas pu être joint : {e}", title="Envoi")
	if reponse.get("installee") or reponse.get("motif") == "déjà installée":
		doc.db_set("livree_le", now_datetime())
	return reponse
