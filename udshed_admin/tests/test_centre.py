# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Centre de licences : clients, sites, émission, remplacement, livraison, relevés."""

import json
from unittest.mock import MagicMock, patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, add_months, today

from udshed.licence import signature, verification
from udshed_admin import api, releves
from udshed_admin.udshed_admin.doctype.licence_client import licence_client
from udshed_admin.udshed_admin.doctype.site_client.site_client import procedure


class TestCentre(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

		cls.secretes = {"production": Ed25519PrivateKey.generate(), "developpement": Ed25519PrivateKey.generate()}
		cls.patches = [
			patch("udshed_admin.cles.secrete", side_effect=lambda t: cls.secretes[t]),
			patch.dict(verification.CLES_PUBLIQUES, {t: signature.publique_de(k) for t, k in cls.secretes.items()}),
		]
		for p in cls.patches:
			p.start()
			cls.addClassCleanup(p.stop)

	def setUp(self):
		frappe.set_user("Administrator")
		self.client = frappe.get_doc({"doctype": "Client Udshed", "etablissement": "Université  de Test",
									  "sigle": "ut", "statut": "Actif"}).insert()
		self.site = frappe.get_doc({"doctype": "Site Client", "client": self.client.name,
									"domaine": "https://Scolarite.Univ-Test.cm/", "url": "",
									"autres_domaines": "univ-test.udshed.com\nscolarite.univ-test.cm\n"}).insert()

	def tearDown(self):
		frappe.db.rollback()

	def emettre(self, **kw):
		args = {"doctype": "Licence Client", "site": self.site.name, "type_cle": "production",
				"echeance": add_months(today(), 12), "module_admission": 1, "module_planning": 1}
		args.update(kw)
		return frappe.get_doc(args).insert()

	# ------------------------------------------------------------ sites
	def test_site_normalise(self):
		self.assertEqual(self.client.etablissement, "Université de Test")
		self.assertEqual(self.client.sigle, "UT")
		self.assertEqual(self.site.name, "scolarite.univ-test.cm")
		self.assertEqual(self.site.domaines(), ["scolarite.univ-test.cm", "univ-test.udshed.com"])
		self.assertEqual(self.site.url, "https://scolarite.univ-test.cm")
		self.assertEqual(self.site.site_frappe, "scolarite.univ-test.cm")
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc({"doctype": "Site Client", "client": self.client.name, "domaine": "pas un domaine !"}).insert()

	# ------------------------------------------------------------ émission
	def test_emission_signee(self):
		lic = self.emettre(module_finances=1, sans_filigrane=1)
		d = verification.lire(lic.cle)
		self.assertEqual(d["numero"], lic.name)
		self.assertEqual(d["client"], "Université de Test")
		self.assertEqual(d["domaines"], ["scolarite.univ-test.cm", "univ-test.udshed.com"])
		self.assertEqual(d["modules"], ["admission", "planning", "finances"])
		self.assertEqual(d["type"], "production")
		self.assertTrue(d["sans_filigrane"])
		self.assertEqual(str(d["echeance"]), str(lic.echeance))
		self.assertEqual(lic.client, self.client.name)
		self.assertEqual(lic.statut, "Active")
		site = frappe.get_doc("Site Client", self.site.name)
		self.assertEqual(site.licence_active, lic.name)
		# Illimitée.
		self.assertIsNone(verification.lire(self.emettre(echeance=None).cle)["echeance"])

	def test_emission_refusee(self):
		with self.assertRaisesRegex(frappe.ValidationError, "Planning"):
			self.emettre(module_planning=0, module_partenariats=1)
		with self.assertRaisesRegex(frappe.ValidationError, "sites locaux"):
			self.emettre(type_cle="developpement")
		with self.assertRaisesRegex(frappe.ValidationError, "passée"):
			self.emettre(echeance=add_days(today(), -1))

	def test_licence_de_developpement(self):
		local = frappe.get_doc({"doctype": "Site Client", "client": self.client.name, "domaine": "univ.localhost"}).insert()
		lic = self.emettre(site=local.name, type_cle="developpement")
		self.assertEqual(verification.lire(lic.cle)["type"], "developpement")

	def test_remplacement_et_revocation(self):
		premiere = self.emettre()
		seconde = self.emettre(module_stages=1)
		premiere.reload()
		self.assertEqual((premiere.statut, premiere.remplacee_par), ("Remplacée", seconde.name))
		self.assertEqual(frappe.db.get_value("Site Client", self.site.name, "licence_active"), seconde.name)
		with self.assertRaises(frappe.ValidationError):
			premiere.delete()

		# Le site qui a encore la première licence reçoit la seconde.
		r = api.licence_courante(premiere.name)
		self.assertEqual((r["statut"], r["numero"], r["cle"]), ("active", seconde.name, seconde.cle))
		self.assertTrue(frappe.db.get_value("Licence Client", seconde.name, "livree_le"))
		self.assertEqual(api.licence_courante("UD-INCONNU"), {"statut": "inconnue"})
		self.assertEqual(api.licence_courante(None), {"statut": "inconnue"})

		licence_client.revoquer(seconde.name)
		self.assertEqual(api.licence_courante(premiere.name), {"statut": "revoquee"})
		self.assertFalse(frappe.db.get_value("Site Client", self.site.name, "licence_active"))

	def test_renouvellement_par_copie(self):
		lic = self.emettre()
		copie = frappe.copy_doc(lic)
		copie.echeance = add_months(lic.echeance, 12)
		copie.insert()
		self.assertNotEqual(copie.name, lic.name)
		self.assertEqual(verification.lire(copie.cle)["modules"], ["admission", "planning"])
		self.assertEqual(frappe.db.get_value("Licence Client", lic.name, "statut"), "Remplacée")

	# ------------------------------------------------------------ livraison
	def test_envoi_au_site(self):
		lic = self.emettre()
		reponse = MagicMock(status_code=200)
		reponse.json.return_value = {"message": {"installee": True, "motif": "installée", "statut": "valide"}}
		with patch("requests.post", return_value=reponse) as post:
			r = licence_client.envoyer(lic.name)
		self.assertTrue(r["installee"])
		self.assertEqual(post.call_args.args[0],
						 "https://scolarite.univ-test.cm/api/method/udshed.licence.livraison.recevoir")
		self.assertEqual(post.call_args.kwargs["data"], {"cle": lic.cle})
		self.assertTrue(frappe.db.get_value("Licence Client", lic.name, "livree_le"))

		with patch("requests.post", side_effect=OSError("injoignable")):
			with self.assertRaises(frappe.ValidationError):
				licence_client.envoyer(lic.name)
		self.assertIn("injoignable", frappe.db.get_value("Site Client", self.site.name, "derniere_erreur"))

	def test_procedure(self):
		self.assertIn("Émettez d'abord", procedure(self.site.name))
		lic = self.emettre()
		texte = procedure(self.site.name, centre="https://admin.udshed.com/")
		self.assertIn("bench new-site scolarite.univ-test.cm --install-app udshed", texte)
		self.assertIn("bench setup add-domain --site scolarite.univ-test.cm univ-test.udshed.com", texte)
		self.assertIn(f"udshed-licence-installer {lic.cle} --centre https://admin.udshed.com", texte)
		self.site.reload()
		self.site.connexion = "Hors ligne"
		self.site.save()
		self.assertNotIn("--centre", procedure(self.site.name))

	# ------------------------------------------------------------ tableau
	def test_tableau(self):
		from udshed_admin import tableau

		def ligne():
			return next(l for l in tableau.donnees()["lignes"] if l["site"] == self.site.name)

		self.assertEqual(ligne()["alertes"], ["sans licence", "jamais relevé"])
		self.emettre(echeance=add_days(today(), 30))
		l = ligne()
		self.assertEqual(l["alertes"], ["échéance dans 30 j", "jamais relevé"])
		self.assertTrue(l["muet"])
		resume = tableau.donnees()["resume"]
		self.assertGreaterEqual(resume["a_renouveler"], 1)
		self.assertGreaterEqual(resume["muets"], 1)

		frappe.get_doc({"doctype": "Releve Indicateurs", "site": self.site.name, "releve_le": frappe.utils.now_datetime(),
						"etudiants": 321}).insert(ignore_permissions=True)
		self.site.db_set("dernier_releve", frappe.utils.now_datetime())
		self.emettre(echeance=add_months(today(), 12))
		l = ligne()
		self.assertEqual((l["alertes"], l["etudiants"], l["muet"]), ([], 321, False))

	# ------------------------------------------------------------ relevés
	def test_releve(self):
		donnees = {
			"site": "scolarite.univ-test.cm", "version": "1.2.0", "genere_le": "2026-12-18T10:00:00",
			"licence": {"numero": "UD-1", "statut": "valide", "cause": None, "echeance": "2027-12-31", "type": "production"},
			"modules_actifs": ["admission", "planning"], "annee_academique": "2026-2027", "etudiants": 1200,
			"inscriptions_annee": {"Validée": 900, "En attente": 40}, "enseignants": 85, "comptes_actifs": 1300,
			"comptes_connectes_30_jours": 700, "derniere_connexion": "2026-12-18 09:30:00",
		}
		reponse = MagicMock(status_code=200)
		reponse.json.return_value = {"message": donnees}
		with patch("requests.get", return_value=reponse) as get:
			releve = releves.relever(self.site.name)
		params = get.call_args.kwargs["params"]
		# La demande est signée par la clé de production, pour ce site.
		self.secretes["production"].public_key().verify(
			verification.b64_decoder(params["signature"]),
			f"UDSHED-INDICATEURS|scolarite.univ-test.cm|{params['horodatage']}|{params['nonce']}".encode())
		self.assertEqual((releve.etudiants, releve.inscriptions, releve.enseignants), (1200, 940, 85))
		self.assertEqual((releve.statut_licence, releve.modules), ("valide", "admission, planning"))
		self.assertEqual(json.loads(releve.donnees)["site"], "scolarite.univ-test.cm")
		site = frappe.get_doc("Site Client", self.site.name)
		self.assertEqual(site.version_udshed, "1.2.0")
		self.assertFalse(site.derniere_erreur)

		refus = MagicMock(status_code=403, text="refus")
		refus.json.return_value = {"_server_messages": json.dumps([json.dumps({"message": "Signature invalide."})])}
		with patch("requests.get", return_value=refus):
			self.assertIsNone(releves.relever(self.site.name))
		self.assertIn("Signature invalide", frappe.db.get_value("Site Client", self.site.name, "derniere_erreur"))
