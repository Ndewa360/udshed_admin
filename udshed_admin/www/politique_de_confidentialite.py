from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	return contexte(
		context, "/politique-de-confidentialite",
		"Politique de confidentialité du site Udshed",
		"Données collectées par les formulaires du site Udshed, utilisation, durée de conservation, cookies et "
		"exercice de vos droits.",
	)
