# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Site public d'Udshed : contexte commun des pages et formulaires de démo / contact.

Chaque demande est enregistrée (« Demande Contact ») avant tout envoi : rien n'est perdu si aucun
compte d'envoi n'est configuré. Elle est ensuite envoyée à l'adresse de réception réglée dans
« Site Public », avec un accusé de réception au demandeur.
"""

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import cint, escape_html, get_url, validate_email_address

DOCTYPE_REGLAGES = "Site Public"
TYPES = ("Démonstration", "Devis", "Question", "Partenariat", "Assistance")
MODULES = ("Admission", "Planning", "Finances", "Stages", "Partenariats", "Pilotage")
LONGUEURS = {"nom": 140, "fonction": 140, "etablissement": 180, "email": 180, "telephone": 40, "pays": 80,
			 "effectif": 40, "hebergement": 80, "message": 4000, "page_origine": 200}
NOM_PRODUIT = "Udshed"


# ---------------------------------------------------------------------- #
#  Réglages et contexte des pages
# ---------------------------------------------------------------------- #
def reglages():
	"""Réglages du site public (dict), avec des valeurs de repli sûres."""
	try:
		doc = frappe.get_cached_doc(DOCTYPE_REGLAGES)
		r = frappe._dict(doc.as_dict())
	except Exception:
		r = frappe._dict()
	r.email_public = r.get("email_public") or "contact@ndewa-360.com"
	r.email_reception = r.get("email_reception") or r.email_public
	r.raison_sociale = r.get("raison_sociale") or "Ndewa360"
	r.email_donnees = r.get("email_donnees") or r.email_public
	r.conservation_mois = cint(r.get("conservation_mois")) or 36
	r.whatsapp_lien = ("https://wa.me/" + "".join(c for c in r.whatsapp if c.isdigit())) if r.get("whatsapp") else ""
	r.telephone_lien = ("tel:" + "".join(c for c in r.telephone if c.isdigit() or c == "+")) if r.get("telephone") else ""
	r.reseaux = [(nom, r.get(champ)) for nom, champ in (("LinkedIn", "linkedin"), ("Facebook", "facebook"),
														 ("X", "x_twitter"), ("YouTube", "youtube")) if r.get(champ)]
	return r


PAGES = {
	# chemin : (titre du menu, ordre dans le plan du site)
	"/": "Accueil",
	"/fonctionnalites": "Fonctionnalités",
	"/offres": "Offres",
	"/securite": "Sécurité et hébergement",
	"/faq": "Questions fréquentes",
	"/demo": "Demander une démo",
	"/contact": "Contact",
	"/mentions-legales": "Mentions légales",
	"/politique-de-confidentialite": "Politique de confidentialité",
	"/conditions-utilisation": "Conditions d'utilisation",
}


def contexte(context, chemin, titre, description, image=None):
	"""Titre, description, URL canonique, Open Graph et fil d'Ariane d'une page du site."""
	context.title = titre
	context.description = description
	context.chemin = chemin
	context.canonical_url = get_url(chemin if chemin != "/" else "/")
	context.og_image = get_url(image or "/assets/udshed_admin/images/site/og-udshed.png")
	context.site = reglages()
	context.body_class = "sp"
	context.no_cache = 0
	context.sitemap = 1
	context.no_breadcrumbs = 1
	context.show_sidebar = 0
	context.fil = [("Accueil", get_url("/"))] + ([(PAGES.get(chemin, titre), context.canonical_url)] if chemin != "/" else [])
	context.annee = frappe.utils.nowdate()[:4]
	return context


# ---------------------------------------------------------------------- #
#  Formulaire de démo et de contact
# ---------------------------------------------------------------------- #
def _texte(valeur, longueur):
	valeur = str(valeur or "").strip()
	if longueur < 1000:
		valeur = " ".join(valeur.split())
	return valeur[:longueur]


def _tableau(lignes):
	return "<table cellpadding='6' style='border-collapse:collapse;font-size:14px'>" + "".join(
		f"<tr><td style='color:#475467;vertical-align:top'><b>{escape_html(k)}</b></td>"
		f"<td>{escape_html(v) if v else '—'}</td></tr>" for k, v in lignes) + "</table>"


def _cadre(titre, corps, r):
	return f"""<div style="font-family:Segoe UI,Roboto,Helvetica,Arial,sans-serif;max-width:620px;margin:auto;
		border:1px solid #e4e7ec;border-radius:10px;overflow:hidden">
		<div style="background:#14306b;color:#fff;padding:18px 24px;font-size:17px;font-weight:600">{escape_html(titre)}</div>
		<div style="padding:22px 24px;color:#344054;font-size:14px;line-height:1.6">{corps}</div>
		<div style="background:#f9fafb;border-top:1px solid #e4e7ec;padding:12px 24px;font-size:12px;color:#667085">
		{NOM_PRODUIT} — {escape_html(r.raison_sociale)} · {escape_html(r.email_public)}</div></div>"""


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=60 * 60)
def envoyer_demande(type_demande=None, nom=None, fonction=None, etablissement=None, email=None, telephone=None,
					pays=None, effectif=None, hebergement=None, modules=None, message=None, consentement=None,
					page_origine=None, site_web=None):
	"""Point d'entrée des formulaires « Demander une démo » et « Contact »."""
	# Champ piège invisible : un humain ne le remplit jamais. On répond comme si tout allait bien.
	if site_web:
		return {"ok": True}

	v = {cle: _texte(val, LONGUEURS[cle]) for cle, val in {
		"nom": nom, "fonction": fonction, "etablissement": etablissement, "email": email, "telephone": telephone,
		"pays": pays, "effectif": effectif, "hebergement": hebergement, "message": message,
		"page_origine": page_origine}.items()}
	type_demande = type_demande if type_demande in TYPES else "Question"
	if isinstance(modules, str):
		modules = [m.strip() for m in modules.split(",")]
	modules = [m for m in (modules or []) if m in MODULES]

	if not v["nom"] or not v["email"]:
		frappe.throw("Merci d'indiquer votre nom et votre adresse e-mail.", title="Formulaire incomplet")
	if not validate_email_address(v["email"]):
		frappe.throw("Cette adresse e-mail n'est pas valide.", title="Formulaire incomplet")
	if type_demande in ("Démonstration", "Devis") and not v["etablissement"]:
		frappe.throw("Merci d'indiquer votre établissement.", title="Formulaire incomplet")
	if type_demande not in ("Démonstration", "Devis") and not v["message"]:
		frappe.throw("Merci d'écrire votre message.", title="Formulaire incomplet")
	if not cint(consentement):
		frappe.throw("Merci d'accepter que vos informations soient utilisées pour vous répondre.",
					 title="Formulaire incomplet")

	demande = frappe.get_doc({
		"doctype": "Demande Contact", "type_demande": type_demande, "statut": "Nouvelle", **v,
		"modules": ", ".join(modules), "consentement": 1,
	}).insert(ignore_permissions=True)

	r = reglages()
	lignes = [("Type", type_demande), ("Nom", v["nom"]), ("Fonction", v["fonction"]),
			  ("Établissement", v["etablissement"]), ("Pays", v["pays"]), ("E-mail", v["email"]),
			  ("Téléphone", v["telephone"]), ("Nombre d'étudiants", v["effectif"]),
			  ("Hébergement souhaité", v["hebergement"]), ("Modules", ", ".join(modules)),
			  ("Page", v["page_origine"])]
	corps = _tableau(lignes)
	if v["message"]:
		corps += f"<p><b>Message</b><br>{escape_html(v['message']).replace(chr(10), '<br>')}</p>"
	corps += f"<p><a href='{get_url('/desk/demande-contact/' + demande.name)}'>Ouvrir la demande {demande.name}</a></p>"
	sujet = f"[{NOM_PRODUIT}] {type_demande} — {v['etablissement'] or v['nom']}"
	try:
		frappe.sendmail(recipients=[r.email_reception], subject=sujet, message=_cadre(sujet, corps, r),
						reply_to=v["email"], reference_doctype="Demande Contact", reference_name=demande.name,
						delayed=True)
		if cint(r.get("accuse_reception", 1)):
			merci = (f"<p>Bonjour {escape_html(v['nom'])},</p><p>Nous avons bien reçu votre demande "
					 f"({escape_html(type_demande.lower())}). Un membre de l'équipe {NOM_PRODUIT} vous répond "
					 f"rapidement, en général sous un jour ouvré.</p><p>Référence : <b>{demande.name}</b></p>"
					 f"<p>Pour compléter votre demande, répondez simplement à ce message.</p>")
			frappe.sendmail(recipients=[v["email"]], subject=f"{NOM_PRODUIT} : nous avons bien reçu votre demande",
							message=_cadre("Demande bien reçue", merci, r), reply_to=r.email_public,
							reference_doctype="Demande Contact", reference_name=demande.name, delayed=True)
		demande.db_set("envoyee", 1)
	except Exception as e:
		# La demande reste enregistrée : l'équipe la retrouve dans « Demandes reçues ».
		demande.db_set("erreur_envoi", str(e)[:500])
		frappe.log_error(title="udshed_admin: envoi d'une demande du site")
	return {"ok": True, "reference": demande.name}


@frappe.whitelist(methods=["POST"])
def creer_prospect(demande):
	"""Crée (ou retrouve) le prospect « Client Udshed » d'une demande et l'y rattache."""
	frappe.only_for(("Administrateur Udshed", "Commercial Udshed"))
	d = frappe.get_doc("Demande Contact", demande)
	if d.client:
		return d.client
	nom = " ".join((d.etablissement or "").split())
	if not nom:
		frappe.throw("La demande n'indique pas d'établissement.", title="Prospect")
	client = frappe.db.get_value("Client Udshed", {"etablissement": nom}, "name")
	if not client:
		client = frappe.get_doc({
			"doctype": "Client Udshed", "etablissement": nom, "statut": "Prospect", "pays": d.pays or None,
			"contact_nom": d.nom, "contact_fonction": d.fonction, "contact_email": d.email,
			"contact_telephone": d.telephone,
			"notes": f"<p>Créé depuis la demande {d.name} ({d.type_demande}).</p>"
					 + (f"<p>{escape_html(d.message)}</p>" if d.message else ""),
		}).insert().name
	d.db_set({"client": client, "statut": "En cours" if d.statut == "Nouvelle" else d.statut})
	return client
