# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

import re
import shlex

import frappe
from frappe.model.document import Document

DOMAINE = re.compile(r"^(\*\.)?([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)*[a-z0-9]([a-z0-9-]*[a-z0-9])?$")


def nettoyer_domaine(valeur):
	v = (valeur or "").strip().lower()
	v = re.sub(r"^https?://", "", v).split("/", 1)[0].split(":", 1)[0]
	return v


class SiteClient(Document):
	def autoname(self):
		self.domaine = nettoyer_domaine(self.domaine)
		self.name = self.domaine

	def validate(self):
		self.domaine = nettoyer_domaine(self.domaine)
		autres = []
		for ligne in (self.autres_domaines or "").splitlines():
			d = nettoyer_domaine(ligne)
			if d and d != self.domaine and d not in autres:
				autres.append(d)
		self.autres_domaines = "\n".join(autres)
		for d in self.domaines():
			if not DOMAINE.match(d):
				frappe.throw(f"Domaine invalide : {d}", title="Site")
		self.site_frappe = (self.site_frappe or "").strip() or self.domaine
		self.url = (self.url or "").strip().rstrip("/") or f"https://{self.domaine}"
		if not self.url.startswith(("https://", "http://")):
			frappe.throw("L'adresse du site doit commencer par https://", title="Site")

	def domaines(self):
		"""Domaine principal puis autres domaines : ceux que la licence autorise."""
		autres = [d for d in (self.autres_domaines or "").splitlines() if d.strip()]
		return [self.domaine, *autres]


@frappe.whitelist()
def procedure(site, centre=None):
	"""Commandes à lancer sur le serveur pour installer Udshed et sa licence active sur ce site."""
	doc = frappe.get_doc("Site Client", site)
	doc.check_permission("read")
	centre = (centre or frappe.utils.get_url()).rstrip("/")
	cle = frappe.db.get_value("Licence Client", doc.licence_active, "cle") if doc.licence_active else None
	nom = shlex.quote(doc.site_frappe)
	lignes = [
		"# Sur le serveur, depuis le dossier du bench (frappe-bench)",
		"bench get-app udshed   # une seule fois par bench",
		f"bench new-site {nom} --install-app udshed",
	]
	if doc.site_frappe != doc.domaine or doc.autres_domaines:
		for d in doc.domaines():
			if d != doc.site_frappe and not d.startswith("*."):
				lignes.append(f"bench setup add-domain --site {nom} {shlex.quote(d)}")
	if cle:
		option = f" --centre {shlex.quote(centre)}" if doc.connexion == "En ligne" else ""
		lignes.append(f"bench --site {nom} udshed-licence-installer {shlex.quote(cle)}{option}")
	else:
		lignes.append("# Émettez d'abord une licence pour ce site : la commande d'installation apparaîtra ici.")
	if doc.hebergement == "Chez nous":
		lignes += ["bench setup nginx && sudo service nginx reload",
				   f"sudo bench setup lets-encrypt {nom}   # certificat HTTPS"]
	return "\n".join(lignes)
