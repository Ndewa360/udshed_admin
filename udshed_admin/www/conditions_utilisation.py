from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/conditions-utilisation",
		"Conditions d'utilisation du site Udshed",
		"Conditions d'utilisation du site de présentation d'Udshed : accès, informations publiées, formulaires, "
		"propriété intellectuelle et responsabilité.",
	)
