// Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
// For license information, please see license.txt

// Licence émise : la clé est signée à l'enregistrement ; ensuite, plus rien ne change.
frappe.ui.form.on("Licence Client", {
	refresh(frm) {
		const couleurs = { Active: "green", "Remplacée": "gray", "Révoquée": "red" };
		if (frm.is_new()) {
			frm.set_intro(__("À l'enregistrement, la clé est signée et la licence active du site passe « Remplacée ». Une licence émise ne se modifie plus."), "blue");
			return;
		}
		frm.disable_save();
		frm.page.set_indicator(__(frm.doc.statut), couleurs[frm.doc.statut] || "gray");
		frm.set_intro(frm.doc.statut === "Révoquée"
			? __("Révoquée : le centre ne la livre plus. Une clé déjà installée reste valable jusqu'à son échéance (vérification hors ligne).")
			: "", "red");

		frm.add_custom_button(__("Copier la clé"), () => {
			frappe.utils.copy_to_clipboard(frm.doc.cle);
		});
		if (!frappe.user.has_role("Administrateur Udshed")) return;

		frm.add_custom_button(__("Renouveler"), () => {
			const copie = frappe.model.copy_doc(frm.doc);
			const depart = frm.doc.echeance && frm.doc.echeance > frappe.datetime.get_today()
				? frm.doc.echeance : frappe.datetime.get_today();
			copie.echeance = frm.doc.echeance ? frappe.datetime.add_months(depart, 12) : null;
			frappe.set_route("Form", "Licence Client", copie.name);
		}, __("Actions"));
		if (frm.doc.statut !== "Active") return;

		frm.add_custom_button(__("Envoyer au site"), () => {
			frappe.call({ method: "udshed_admin.udshed_admin.doctype.licence_client.licence_client.envoyer",
				args: { name: frm.doc.name }, freeze: true, freeze_message: __("Envoi…") })
				.then((r) => {
					const m = r.message || {};
					frappe.msgprint({
						title: __("Envoi"),
						indicator: m.installee ? "green" : "orange",
						message: m.installee ? __("Licence installée sur le site.") : __("Le site n'a pas installé la clé : {0}.", [m.motif]),
					});
					frm.reload_doc();
				});
		}, __("Actions"));
		frm.add_custom_button(__("Révoquer"), () => {
			frappe.confirm(__("Révoquer cette licence ? Le centre ne la livrera plus ; une clé déjà installée reste valable jusqu'à son échéance."), () => {
				frappe.call({ method: "udshed_admin.udshed_admin.doctype.licence_client.licence_client.revoquer",
					args: { name: frm.doc.name } }).then(() => frm.reload_doc());
			});
		}, __("Actions"));
	},
});
