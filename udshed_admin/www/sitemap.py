"""Plan du site public : les seules pages de présentation d'Udshed, avec la date de leur dernière modification."""

import datetime
import os

from frappe.utils import get_url

from udshed_admin.site_public import PAGES

no_cache = 1
base_template_path = "www/sitemap.xml"
sitemap = 0


def get_context(context):
	dossier = os.path.dirname(__file__)
	liens = []
	for chemin in PAGES:
		fichier = os.path.join(dossier, (chemin.strip("/") or "index") + ".html")
		horodatage = os.path.getmtime(fichier) if os.path.exists(fichier) else None
		lastmod = datetime.date.fromtimestamp(horodatage) if horodatage else datetime.date.today()
		liens.append({
			"loc": get_url(chemin),
			"lastmod": f"{lastmod:%Y-%m-%d}",
			"priorite": "1.0" if chemin == "/" else ("0.3" if chemin in LEGAL else "0.8"),
		})
	return {"links": liens}


LEGAL = {"/mentions-legales", "/politique-de-confidentialite", "/conditions-utilisation"}
