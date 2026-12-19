from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/contact",
		"Contacter l'équipe Udshed",
		"Une question sur Udshed, un devis, un partenariat ou de l'assistance ? Écrivez à l'équipe Udshed : "
		"formulaire, e-mail et coordonnées.",
	)
