"""robots.txt du site public : les pages de présentation sont ouvertes, l'application et l'API ne le sont pas."""

from frappe.utils import get_url

no_cache = 1
base_template_path = "www/robots.txt"
sitemap = 0

BLOQUES = ("/desk", "/app", "/api/", "/login", "/update-password", "/me", "/printview", "/files/", "/private/")


def get_context(context):
	lignes = ["User-agent: *", "Allow: /"] + [f"Disallow: {c}" for c in BLOQUES] + ["", f"Sitemap: {get_url('/sitemap.xml')}"]
	return {"robots_txt": "\n".join(lignes) + "\n"}
