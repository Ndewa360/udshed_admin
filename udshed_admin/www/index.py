from udshed_admin.contenu_faq import FAQ_ACCUEIL
from udshed_admin.site_public import contexte

sitemap = 0  # l'accueil est publié à « / » par le plan du site d'udshed_admin


def get_context(context):
	contexte(
		context, "/",
		"Udshed — Logiciel de gestion académique pour universités et grandes écoles",
		"Udshed gère toute la scolarité : candidatures, inscriptions, grilles LMD, emplois du temps, notes, "
		"délibérations et relevés vérifiables. Hébergé ou sur vos serveurs.",
	)
	context.faq = FAQ_ACCUEIL
	return context
