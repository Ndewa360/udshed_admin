from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/offres",
		"Offres et hébergement d'Udshed : licence sur devis, socle et modules",
		"Un socle académique et six modules à la carte, en licence annuelle sur devis. Hébergé par Ndewa360 "
		"ou installé sur vos serveurs.",
	)
