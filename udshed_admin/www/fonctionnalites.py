from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/fonctionnalites",
		"Fonctionnalités d'Udshed : admissions, grilles LMD, planning, notes, actes",
		"Candidatures et concours, inscriptions, grilles LMD, emplois du temps sans conflit, notes anonymes, "
		"délibérations, relevés vérifiables, frais et stages.",
	)
