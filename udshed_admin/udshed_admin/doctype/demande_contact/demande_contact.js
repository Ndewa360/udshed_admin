// Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
// For license information, please see license.txt

frappe.ui.form.on("Demande Contact", {
	refresh(frm) {
		const couleurs = { Nouvelle: "blue", "En cours": "orange", "Traitée": "green", "Indésirable": "gray" };
		frm.page.set_indicator(__(frm.doc.statut), couleurs[frm.doc.statut] || "gray");
		if (frm.is_new()) return;
		frm.add_custom_button(__("Répondre par e-mail"), () => {
			new frappe.views.CommunicationComposer({
				doc: frm.doc, frm, recipients: frm.doc.email,
				subject: __("Udshed : votre demande {0}", [frm.doc.name]),
			});
		});
		if (frm.doc.client) {
			frm.add_custom_button(__("Ouvrir le prospect"), () => frappe.set_route("Form", "Client Udshed", frm.doc.client));
		} else if (frm.doc.etablissement) {
			frm.add_custom_button(__("Créer le prospect"), () => {
				frappe.call({ method: "udshed_admin.site_public.creer_prospect", args: { demande: frm.doc.name } })
					.then((r) => { frm.reload_doc(); frappe.show_alert({ message: __("Prospect {0}", [r.message]), indicator: "green" }); });
			}).addClass("btn-primary");
		}
		for (const statut of ["En cours", "Traitée", "Indésirable"]) {
			if (frm.doc.statut !== statut) {
				frm.add_custom_button(__(statut), () => frm.set_value("statut", statut).then(() => frm.save()), __("Marquer"));
			}
		}
	},
});
