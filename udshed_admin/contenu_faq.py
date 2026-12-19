# Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
# For license information, please see license.txt

"""Questions fréquentes du site public (page /faq, accueil et données structurées FAQPage)."""

FAQ = [
	("Udshed et votre établissement", [
		("Udshed convient-il à mon établissement ?",
		 "Udshed est conçu pour les universités, instituts et grandes écoles organisés en facultés ou écoles, "
		 "filières et niveaux (Licence, Master, BTS…), avec des unités "
		 "d'enseignement, des crédits et des sessions d'examen. Il s'adapte aussi bien à un institut de "
		 "quelques centaines d'étudiants qu'à une université de plusieurs facultés."),
		("Udshed applique-t-il le système LMD ?",
		 "Oui. Les grilles sont organisées en UE et en crédits. Udshed calcule les moyennes d'UE, de semestre "
		 "et d'année, applique la compensation, gère les dettes (UE non acquises reportées), conserve les "
		 "acquis d'un redoublant et prépare les décisions du jury de délibération."),
		("Peut-on adapter Udshed à nos propres règles ?",
		 "Les règles qui varient d'un établissement à l'autre sont des réglages : formule de calcul par "
		 "matière, pondération des contrôles continus, seuils de validation, calendrier, modèles de documents, "
		 "format du matricule, droits par rôle. Les besoins spécifiques se discutent pendant la démonstration."),
		("Combien de temps faut-il pour démarrer ?",
		 "Cela dépend de la taille de l'établissement et des données à reprendre. Le paramétrage du socle et "
		 "la reprise des grilles se font en quelques semaines ; nous fixons ensemble un calendrier aligné sur "
		 "votre rentrée."),
	]),
	("Fonctionnalités", [
		("Peut-on reprendre nos grilles et nos listes d'étudiants existantes ?",
		 "Oui. Les grilles d'enseignement, les enseignants et les inscriptions s'importent depuis Excel, avec "
		 "une prévisualisation complète et la liste des anomalies avant toute validation. D'une année sur "
		 "l'autre, les grilles se reprennent en quelques clics."),
		("Comment Udshed évite-t-il les conflits d'emploi du temps ?",
		 "Chaque séance est contrôlée au moment où elle est programmée : la classe, l'enseignant et la salle "
		 "doivent être libres. Les cours communs à plusieurs classes sont planifiés une seule fois, et les "
		 "événements (examens, jours fériés, cérémonies) bloquent automatiquement les créneaux concernés."),
		("Les copies peuvent-elles être corrigées de façon anonyme ?",
		 "Oui. Udshed attribue des codes d'anonymat par matière ; les enseignants saisissent les notes face aux "
		 "codes, et l'anonymat n'est levé qu'une fois la correction terminée."),
		("Comment vérifier qu'un relevé de notes est authentique ?",
		 "Chaque acte officiel porte un QR code et un code de vérification. En le scannant, un employeur ou une "
		 "autre université ouvre la page de vérification de votre établissement, qui confirme le document."),
		("Les étudiants et les enseignants ont-ils leur propre espace ?",
		 "Oui. L'étudiant consulte son planning, ses notes publiées, ses frais et télécharge ses documents ; "
		 "l'enseignant retrouve son planning, saisit les notes de ses matières et remplit son cahier de texte. "
		 "Tout fonctionne depuis un navigateur, y compris sur téléphone."),
		("Udshed gère-t-il les frais de scolarité ?",
		 "Avec le module Finances : frais par filière et par niveau, échéanciers, retards, moratoires accordés "
		 "par l'autorité compétente, tickets de paiement, et blocage de certains services en cas d'impayé si "
		 "vous le souhaitez."),
	]),
	("Hébergement, sécurité et données", [
		("Faut-il installer quelque chose sur les ordinateurs ?",
		 "Non. Udshed s'utilise depuis un navigateur web récent, sur ordinateur, tablette ou téléphone."),
		("Où sont hébergées nos données ?",
		 "Au choix : nous hébergeons votre plateforme, ou nous l'installons sur vos propres serveurs. Dans les "
		 "deux cas, les données de vos étudiants appartiennent à votre établissement."),
		("Udshed fonctionne-t-il sans connexion internet ?",
		 "Oui, s'il est installé sur un serveur de votre réseau : tous les postes connectés à ce réseau "
		 "l'utilisent normalement. La licence est vérifiée sur place, sans appel extérieur."),
		("Qui peut voir quelles données ?",
		 "Les droits sont attribués par rôle et par périmètre : un agent de scolarité ne voit que ses filières, "
		 "un enseignant ses matières, un étudiant son propre dossier. Les modifications sensibles sont "
		 "historisées."),
		("Que se passe-t-il à l'échéance de la licence ?",
		 "Des rappels sont envoyés dès 30 jours avant l'échéance, puis un délai de grâce de 30 jours s'ouvre. "
		 "Ensuite, la plateforme passe en lecture seule : rien n'est supprimé et tout reste consultable jusqu'au "
		 "renouvellement."),
	]),
	("Offres et accompagnement", [
		("Comment Udshed est-il facturé ?",
		 "Par une licence annuelle, sur devis : le socle académique, plus les modules que vous choisissez, "
		 "selon la taille de l'établissement et le mode d'hébergement. Demandez une démonstration pour recevoir "
		 "une proposition adaptée."),
		("Peut-on commencer avec quelques modules et en ajouter plus tard ?",
		 "Oui. Un module s'active par simple mise à jour de la licence, sans réinstallation ni migration des "
		 "données. Il peut aussi être désactivé : ses données sont conservées."),
		("Formez-vous nos équipes ?",
		 "Oui. La mise en place comprend une formation par profil (scolarité, enseignants, direction) et un "
		 "accompagnement pendant la première année académique."),
		("Comment demander une démonstration ?",
		 "Remplissez le formulaire de la page « Demander une démo » : nous vous proposons un créneau en "
		 "visioconférence, centré sur vos filières et votre calendrier."),
	]),
]

FAQ_ACCUEIL = [FAQ[0][1][1], FAQ[1][1][1], FAQ[2][1][1], FAQ[2][1][2], FAQ[3][1][0]]
