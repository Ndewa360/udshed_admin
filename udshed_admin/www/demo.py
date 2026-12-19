from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/demo",
		"Demander une démonstration d'Udshed, logiciel de gestion académique",
		"Une démonstration gratuite d'Udshed en visioconférence, sur vos propres cas : admissions, inscriptions, "
		"emplois du temps, notes, délibérations et actes. Sans engagement.",
	)
