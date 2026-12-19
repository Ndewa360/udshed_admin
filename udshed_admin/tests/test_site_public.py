# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Site public : formulaires de démo et de contact, prospects, plan du site, robots.txt, pages."""

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.website.serve import get_response_content

from udshed_admin import site_public
from udshed_admin.site_public import PAGES, creer_prospect, envoyer_demande

DEMO = {"type_demande": "Démonstration", "nom": "Awa Essai", "email": "awa.essai@example.com",
		"etablissement": "Institut  d'essai   du site", "pays": "Cameroun", "effectif": "Moins de 500",
		"modules": "Planning,Finances,Inexistant", "message": "Bonjour", "consentement": "1", "page_origine": "/demo"}


class TestSitePublic(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Guest")
		frappe.db.set_single_value("Site Public", "email_reception", "reception@example.com")
		frappe.db.set_single_value("Site Public", "accuse_reception", 1)
		frappe.clear_document_cache("Site Public", "Site Public")

	def tearDown(self):
		frappe.set_user("Administrator")

	def _envoyer(self, **modif):
		with patch("frappe.sendmail") as envoi:
			r = envoyer_demande(**{**DEMO, **modif})
		return r, envoi

	def test_demande_enregistree_et_envoyee(self):
		r, envoi = self._envoyer()
		self.assertTrue(r["ok"])
		d = frappe.get_doc("Demande Contact", r["reference"])
		self.assertEqual((d.type_demande, d.statut, d.modules, d.envoyee), ("Démonstration", "Nouvelle", "Planning, Finances", 1))
		self.assertEqual(envoi.call_count, 2)
		equipe, accuse = envoi.call_args_list
		self.assertEqual(equipe.kwargs["recipients"], ["reception@example.com"])
		self.assertEqual(equipe.kwargs["reply_to"], "awa.essai@example.com")
		self.assertIn(d.name, equipe.kwargs["message"])
		self.assertEqual(accuse.kwargs["recipients"], ["awa.essai@example.com"])

	def test_sans_accuse_de_reception(self):
		frappe.db.set_single_value("Site Public", "accuse_reception", 0)
		frappe.clear_document_cache("Site Public", "Site Public")
		_, envoi = self._envoyer()
		self.assertEqual(envoi.call_count, 1)

	def test_echec_d_envoi_conserve_la_demande(self):
		with patch("frappe.sendmail", side_effect=Exception("pas de compte d'envoi")):
			r = envoyer_demande(**DEMO)
		d = frappe.get_doc("Demande Contact", r["reference"])
		self.assertEqual(d.envoyee, 0)
		self.assertIn("pas de compte", d.erreur_envoi)

	def test_champ_piege(self):
		avant = frappe.db.count("Demande Contact")
		r, envoi = self._envoyer(site_web="http://spam.example")
		self.assertEqual(r, {"ok": True})
		self.assertEqual(frappe.db.count("Demande Contact"), avant)
		envoi.assert_not_called()

	def test_validations(self):
		for modif in ({"nom": ""}, {"email": "pas-un-email"}, {"etablissement": ""}, {"consentement": "0"},
					  {"type_demande": "Question", "message": "  "}):
			with self.subTest(modif=modif), self.assertRaises(frappe.ValidationError):
				self._envoyer(**modif)

	def test_type_inconnu_et_texte_borne(self):
		r, _ = self._envoyer(type_demande="Piratage", message="x" * 10000)
		d = frappe.get_doc("Demande Contact", r["reference"])
		self.assertEqual(d.type_demande, "Question")
		self.assertEqual(len(d.message), 4000)

	def test_creer_prospect(self):
		r, _ = self._envoyer()
		frappe.set_user("Administrator")
		client = creer_prospect(r["reference"])
		self.assertEqual(frappe.db.get_value("Client Udshed", client, ["statut", "contact_email"]),
						 ("Prospect", "awa.essai@example.com"))
		self.assertEqual(frappe.db.get_value("Demande Contact", r["reference"], ["client", "statut"]), (client, "En cours"))
		# Une seconde demande du même établissement retrouve le prospect.
		frappe.set_user("Guest")
		r2, _ = self._envoyer(email="autre@example.com")
		frappe.set_user("Administrator")
		self.assertEqual(creer_prospect(r2["reference"]), client)

	def test_creer_prospect_interdit_au_visiteur(self):
		r, _ = self._envoyer()
		with self.assertRaises(frappe.PermissionError):
			creer_prospect(r["reference"])

	def test_reglages_par_defaut_et_liens(self):
		frappe.db.set_single_value("Site Public", {"whatsapp": "+237 6 99 00 00 00", "telephone": "+237 222 00 00 00"})
		frappe.clear_document_cache("Site Public", "Site Public")
		r = site_public.reglages()
		self.assertEqual(r.whatsapp_lien, "https://wa.me/237699000000")
		self.assertEqual(r.telephone_lien, "tel:+237222000000")
		self.assertTrue(r.raison_sociale and r.email_public)

	def test_liens_sociaux_en_https(self):
		frappe.set_user("Administrator")
		doc = frappe.get_doc("Site Public")
		doc.linkedin = "http://linkedin.example/ndewa"
		with self.assertRaises(frappe.ValidationError):
			doc.save()

	def test_pages_publiques(self):
		for chemin in PAGES:
			with self.subTest(chemin=chemin):
				html = get_response_content(chemin.strip("/") or "index")
				self.assertIn("<h1", html)
				self.assertIn('rel="canonical"', html)
				self.assertIn("application/ld+json", html)

	def test_plan_du_site_et_robots(self):
		plan = get_response_content("sitemap.xml")
		for chemin in PAGES:
			self.assertIn(frappe.utils.get_url(chemin) + "<", plan)
		self.assertNotIn("/login", plan)
		robots = get_response_content("robots.txt")
		self.assertIn("Disallow: /desk", robots)
		self.assertIn("Sitemap: " + frappe.utils.get_url("/sitemap.xml"), robots)
