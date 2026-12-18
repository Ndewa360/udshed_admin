// Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
// For license information, please see license.txt

frappe.ui.form.on("Site Client", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.set_df_property("domaine", "read_only", 1);

		if (frappe.user.has_role("Administrateur Udshed")) {
			frm.add_custom_button(__("Émettre une licence"), () => {
				frappe.new_doc("Licence Client", { site: frm.doc.name });
			}).addClass("btn-primary");
		}
		frm.add_custom_button(__("Procédure d'installation"), () => {
			frappe.call("udshed_admin.udshed_admin.doctype.site_client.site_client.procedure", { site: frm.doc.name })
				.then((r) => {
					const d = new frappe.ui.Dialog({
						title: __("Installer Udshed sur {0}", [frm.doc.domaine]),
						size: "extra-large",
						fields: [{ fieldname: "code", fieldtype: "Code", read_only: 1 }],
						primary_action_label: __("Copier"),
						primary_action() { frappe.utils.copy_to_clipboard(r.message); },
					});
					d.set_value("code", r.message);
					d.show();
				});
		});
		if (frm.doc.connexion === "En ligne") {
			frm.add_custom_button(__("Relever les indicateurs"), () => {
				frappe.call({ method: "udshed_admin.releves.relever_maintenant", args: { site: frm.doc.name },
					freeze: true, freeze_message: __("Relevé…") })
					.then((r) => frappe.set_route("Form", "Releve Indicateurs", r.message));
			});
		}
	},
});
