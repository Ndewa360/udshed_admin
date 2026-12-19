from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/securite",
		"Sécurité et hébergement d'Udshed : droits par périmètre, traçabilité, mode hors ligne",
		"Droits limités au périmètre de chacun, historique des modifications, documents vérifiables par QR code, "
		"et un mode hors ligne sur vos serveurs.",
	)
