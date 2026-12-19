// Copyright (c) 2026, Cédric Nguendap Bedjama and contributors
// For license information, please see license.txt

// Tableau du centre : par site, licence et échéance, derniers chiffres relevés, alertes.
// Données : udshed_admin.tableau.donnees.
frappe.pages["tableau-centre"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Tableau du centre"), single_column: true });
	const esc = (v) => frappe.utils.escape_html(v === null || v === undefined ? "" : String(v));
	const date = (v) => (v ? frappe.datetime.str_to_user(String(v).slice(0, 10)) : "");
	const nombre = (v) => (v === null || v === undefined ? "" : Number(v).toLocaleString("fr-FR"));
	const lien = (doctype, name) => name ? `<a href="/desk/${frappe.router.slug(doctype)}/${encodeURIComponent(name)}">${esc(name)}</a>` : "";

	$(`<style>
		.tdc { max-width: 1320px; margin: 0 auto; padding: 4px 0 40px; font-size: 14px; }
		.tdc-tuiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; margin-bottom: 18px; }
		.tdc-tuile { background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 10px; padding: 12px 14px; }
		.tdc-tuile .v { font-size: 24px; font-weight: 600; line-height: 1.2; }
		.tdc-tuile .l { color: var(--text-muted); font-size: 12.5px; }
		.tdc-tuile.alerte .v { color: var(--red-600, #d92d20); }
		.tdc-filtres { display: flex; gap: 8px; align-items: center; margin-bottom: 10px; }
		.tdc table { width: 100%; border-collapse: collapse; background: var(--card-bg); border: 1px solid var(--border-color); }
		.tdc th { text-align: left; font-weight: 600; color: var(--text-muted); font-size: 12.5px; padding: 8px 10px; background: var(--subtle-fg); white-space: nowrap; }
		.tdc td { padding: 8px 10px; border-top: 1px solid var(--border-color); vertical-align: top; }
		.tdc td.n { text-align: right; font-variant-numeric: tabular-nums; }
		.tdc .pill { display: inline-block; padding: 1px 8px; border-radius: 999px; font-size: 12px; margin: 1px 2px 1px 0; background: var(--orange-50, #fff4e5); color: var(--orange-700, #b54708); }
		.tdc .pill.ko { background: var(--red-50, #fef3f2); color: var(--red-700, #b42318); }
		.tdc .muted { color: var(--text-muted); font-size: 12.5px; }
		.tdc .vide { padding: 28px; text-align: center; color: var(--text-muted); border: 1px dashed var(--border-color); border-radius: 10px; }
	</style>`).appendTo(page.body);
	const $corps = $(`<div class="tdc"></div>`).appendTo(page.body);
	let donnees = null;
	let seulement_alertes = false;

	function tuile(valeur, libelle, alerte) {
		return `<div class="tdc-tuile ${alerte && valeur ? "alerte" : ""}"><div class="v">${nombre(valeur)}</div><div class="l">${esc(libelle)}</div></div>`;
	}

	function rendre() {
		const r = donnees.resume;
		const lignes = donnees.lignes.filter((l) => !seulement_alertes || l.alertes.length);
		const corps = lignes.map((l) => `<tr>
			<td>${lien("Site Client", l.site)}<div class="muted">${lien("Client Udshed", l.client)}</div></td>
			<td>${esc(__(l.connexion))}<div class="muted">${esc(__(l.hebergement))}</div></td>
			<td>${lien("Licence Client", l.licence)}<div class="muted">${l.echeance ? __("jusqu'au {0}", [date(l.echeance)]) : (l.licence ? __("illimitée") : "")}</div></td>
			<td class="n">${nombre(l.etudiants)}</td>
			<td class="n">${nombre(l.inscriptions)}</td>
			<td class="n">${nombre(l.comptes_connectes_30_jours)}</td>
			<td>${date(l.derniere_connexion)}</td>
			<td>${date(l.dernier_releve)}<div class="muted">${esc(l.version || "")}</div></td>
			<td>${l.alertes.map((a) => `<span class="pill ${/expirée|sans licence/.test(a) ? "ko" : ""}">${esc(a)}</span>`).join("")}
				${l.erreur ? `<div class="muted" title="${esc(l.erreur)}">${esc(l.erreur.slice(0, 80))}</div>` : ""}</td>
		</tr>`).join("");
		$corps.html(`
			<div class="tdc-tuiles">
				${tuile(r.clients_actifs, __("Clients actifs"))}
				${tuile(r.prospects, __("Prospects"))}
				${tuile(r.sites, __("Sites"))}
				${tuile(r.etudiants, __("Étudiants (derniers relevés)"))}
				${tuile(r.a_renouveler, __("Licences à renouveler ({0} j)", [donnees.jours_echeance]), true)}
				${tuile(r.sans_licence, __("Sites sans licence"), true)}
				${tuile(r.muets, __("Sites sans relevé récent"), true)}
				<a href="/desk/demande-contact?statut=Nouvelle" style="text-decoration:none;color:inherit">${tuile(r.demandes, __("Demandes à traiter"), true)}</a>
			</div>
			<div class="tdc-filtres">
				<label class="mb-0"><input type="checkbox" class="tdc-alertes" ${seulement_alertes ? "checked" : ""}> ${__("Seulement les sites à surveiller")}</label>
			</div>
			${lignes.length ? `<table>
				<thead><tr><th>${__("Site")}</th><th>${__("Connexion")}</th><th>${__("Licence")}</th>
					<th class="text-right">${__("Étudiants")}</th><th class="text-right">${__("Inscriptions")}</th>
					<th class="text-right">${__("Actifs 30 j")}</th><th>${__("Dernière connexion")}</th>
					<th>${__("Dernier relevé")}</th><th>${__("À surveiller")}</th></tr></thead>
				<tbody>${corps}</tbody></table>`
				: `<div class="vide">${seulement_alertes ? __("Aucun site à surveiller.") : __("Aucun site. Créez un client puis son site.")}</div>`}`);
		$corps.find(".tdc-alertes").on("change", (e) => { seulement_alertes = e.target.checked; rendre(); });
	}

	function charger() {
		frappe.xcall("udshed_admin.tableau.donnees").then((d) => { donnees = d; rendre(); });
	}

	page.set_primary_action(__("Actualiser"), charger, "refresh");
	page.add_inner_button(__("Nouveau client"), () => frappe.new_doc("Client Udshed"));
	charger();
};
