from udshed_admin.contenu_faq import FAQ
from udshed_admin.site_public import contexte

sitemap = 1


def get_context(context):
	contexte(
		context, "/faq",
		"Questions fréquentes sur Udshed, logiciel de gestion académique LMD",
		"Udshed convient-il à mon établissement ? Applique-t-il le LMD ? Fonctionne-t-il sans internet ? "
		"Comment se passe la licence ? Les réponses aux questions les plus fréquentes.",
	)
	context.faq = FAQ
	return context
