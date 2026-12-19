from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/mentions-legales",
		"Mentions légales du site Udshed",
		"Mentions légales du site Udshed : éditeur, responsable de la publication, hébergement et propriété intellectuelle.",
	)
