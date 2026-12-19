/* Site public d'Udshed : animations (sans bibliothèque).
   - [data-anim] : apparition au défilement (haut, zoom, gauche, droite, flou) ; [data-cascade] décale les enfants.
   - [data-3d] : scène inclinée selon le pointeur, couches [data-z] en profondeur.
   - [data-incline] : visuel qui se redresse en 3D en entrant à l'écran.
   - [data-compte] : compteur animé.  .sp-vitrine : onglets à défilement automatique.
   - .sp-magnetique : bouton attiré par le pointeur.  .sp-cta-collant : barre d'appel sur mobile.
   Tout est désactivé si l'utilisateur demande moins d'animations. */
(function () {
	"use strict";
	const doux = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
	const tactile = window.matchMedia("(hover: none)").matches;
	const $$ = (sel, racine = document) => Array.from(racine.querySelectorAll(sel));
	const lerp = (a, b, t) => a + (b - a) * t;
	document.documentElement.classList.add("sp-js");

	/* En-tête, barre de progression, menu mobile */
	const entete = document.getElementById("sp-entete");
	const progression = document.querySelector(".sp-progression");
	const bouton = document.querySelector(".sp-menu-bouton");
	const nav = document.getElementById("sp-nav");
	if (bouton) bouton.addEventListener("click", () => {
		const ouvert = nav.classList.toggle("ouvert");
		bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
		document.body.classList.toggle("sp-menu-ouvert", ouvert);
	});

	/* Barre d'appel collante (mobile) : visible après le héros, cachée près de l'appel final et du pied. */
	const collant = document.querySelector(".sp-cta-collant");
	const heros = document.querySelector(".sp-heros, .sp-tete-page");
	const finaux = $$(".sp-appel-final, .sp-pied, .sp-formulaire");

	let tickDefile = false;
	function surDefile() {
		const y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
		if (entete) entete.classList.toggle("defile", y > 8);
		if (progression) progression.style.transform = `scaleX(${h > 0 ? Math.min(1, y / h) : 0})`;
		if (collant && heros) {
			const apresHeros = heros.getBoundingClientRect().bottom < 0;
			const presFin = finaux.some((el) => { const r = el.getBoundingClientRect(); return r.top < window.innerHeight && r.bottom > 0; });
			collant.classList.toggle("visible", apresHeros && !presFin);
		}
		inclinaisons();
		tickDefile = false;
	}
	window.addEventListener("scroll", () => { if (!tickDefile) { tickDefile = true; requestAnimationFrame(surDefile); } }, { passive: true });
	window.addEventListener("resize", () => requestAnimationFrame(surDefile));

	/* Apparitions */
	$$("[data-cascade]").forEach((parent) => {
		const pas = parseInt(parent.dataset.cascade, 10) || 90;
		Array.from(parent.children).forEach((enfant, i) => {
			if (!enfant.hasAttribute("data-anim")) enfant.setAttribute("data-anim", parent.dataset.animEnfants || "haut");
			enfant.style.setProperty("--delai", `${i * pas}ms`);
		});
	});
	$$(".sp-apparait").forEach((el) => el.hasAttribute("data-anim") || el.setAttribute("data-anim", "haut"));
	const animes = $$("[data-anim]");
	if (doux || !("IntersectionObserver" in window)) {
		animes.forEach((el) => el.classList.add("vu"));
	} else {
		const obs = new IntersectionObserver((entrees) => entrees.forEach((e) => {
			if (e.isIntersecting) { e.target.classList.add("vu"); obs.unobserve(e.target); }
		}), { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
		animes.forEach((el) => obs.observe(el));
	}

	/* Compteurs */
	const formater = (n, dec) => n.toLocaleString("fr-FR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
	function compter(el) {
		const cible = parseFloat(el.dataset.compte), dec = parseInt(el.dataset.decimales || "0", 10);
		if (doux) { el.textContent = formater(cible, dec); return; }
		const duree = 1400, debut = performance.now();
		const pas = (t) => {
			const p = Math.min(1, (t - debut) / duree), e = 1 - Math.pow(1 - p, 4);
			el.textContent = formater(cible * e, dec);
			if (p < 1) requestAnimationFrame(pas);
		};
		requestAnimationFrame(pas);
	}
	const compteurs = $$("[data-compte]");
	if ("IntersectionObserver" in window) {
		const obsC = new IntersectionObserver((entrees) => entrees.forEach((e) => { if (e.isIntersecting) { compter(e.target); obsC.unobserve(e.target); } }), { threshold: 0.6 });
		compteurs.forEach((el) => obsC.observe(el));
	} else compteurs.forEach(compter);

	/* Visuels qui se redressent en 3D au défilement */
	const inclines = $$("[data-incline]");
	function inclinaisons() {
		if (doux) return;
		const vh = window.innerHeight;
		inclines.forEach((el) => {
			const r = el.getBoundingClientRect();
			if (r.bottom < -100 || r.top > vh + 100) return;
			// 0 quand le haut du visuel entre en bas de l'écran, 1 quand son centre atteint 55 % de la hauteur
			const p = Math.max(0, Math.min(1, (vh - r.top) / (vh * 0.45 + r.height * 0.5)));
			const e = 1 - Math.pow(1 - p, 3);
			const angle = parseFloat(el.dataset.incline) || 22;
			el.style.setProperty("--incl-x", `${(1 - e) * angle}deg`);
			el.style.setProperty("--incl-s", `${0.9 + 0.1 * e}`);
			el.style.setProperty("--incl-o", `${0.35 + 0.65 * e}`);
		});
	}

	/* Scènes 3D suivant le pointeur, avec inertie */
	if (!doux && !tactile) $$("[data-3d]").forEach((scene) => {
		const force = parseFloat(scene.dataset["3d"]) || 10;
		let cx = 0, cy = 0, tx = 0, ty = 0, actif = false;
		const boucle = () => {
			cx = lerp(cx, tx, 0.08); cy = lerp(cy, ty, 0.08);
			scene.style.setProperty("--rx", `${(-cy * force).toFixed(3)}deg`);
			scene.style.setProperty("--ry", `${(cx * force).toFixed(3)}deg`);
			scene.style.setProperty("--px", cx.toFixed(4));
			scene.style.setProperty("--py", cy.toFixed(4));
			if (actif || Math.abs(cx - tx) > 0.001 || Math.abs(cy - ty) > 0.001) requestAnimationFrame(boucle);
			else scene.classList.remove("anime");
		};
		const lancer = () => { if (!scene.classList.contains("anime")) { scene.classList.add("anime"); requestAnimationFrame(boucle); } };
		const zone = scene.closest("[data-zone-3d]") || scene;
		zone.addEventListener("pointermove", (e) => {
			const r = zone.getBoundingClientRect();
			tx = ((e.clientX - r.left) / r.width - 0.5) * 2;
			ty = ((e.clientY - r.top) / r.height - 0.5) * 2;
			actif = true; lancer();
		});
		zone.addEventListener("pointerleave", () => { tx = 0; ty = 0; actif = false; lancer(); });
	});

	/* Cartes : légère inclinaison et reflet sous le pointeur */
	if (!doux && !tactile) $$("[data-reflet]").forEach((carte) => {
		carte.addEventListener("pointermove", (e) => {
			const r = carte.getBoundingClientRect();
			const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
			carte.style.setProperty("--mx", `${x * 100}%`);
			carte.style.setProperty("--my", `${y * 100}%`);
			carte.style.setProperty("--trx", `${(0.5 - y) * 6}deg`);
			carte.style.setProperty("--try", `${(x - 0.5) * 8}deg`);
		});
		carte.addEventListener("pointerleave", () => { carte.style.setProperty("--trx", "0deg"); carte.style.setProperty("--try", "0deg"); });
	});

	/* Boutons magnétiques */
	if (!doux && !tactile) $$(".sp-magnetique").forEach((b) => {
		b.addEventListener("pointermove", (e) => {
			const r = b.getBoundingClientRect();
			b.style.setProperty("--bx", `${(e.clientX - r.left - r.width / 2) * 0.18}px`);
			b.style.setProperty("--by", `${(e.clientY - r.top - r.height / 2) * 0.3}px`);
		});
		b.addEventListener("pointerleave", () => { b.style.setProperty("--bx", "0px"); b.style.setProperty("--by", "0px"); });
	});

	/* Vitrine à onglets : défilement automatique, pause au survol ou hors écran */
	$$(".sp-vitrine").forEach((vitrine) => {
		const onglets = $$("[role=tab]", vitrine), panneaux = $$("[role=tabpanel]", vitrine);
		const duree = parseInt(vitrine.dataset.duree || "6000", 10);
		let courant = 0, minuteur = null, visible = false, survol = false;
		vitrine.style.setProperty("--duree", `${duree}ms`);
		const montrer = (i, focus) => {
			courant = (i + onglets.length) % onglets.length;
			onglets.forEach((o, j) => { o.setAttribute("aria-selected", j === courant ? "true" : "false"); o.tabIndex = j === courant ? 0 : -1; });
			panneaux.forEach((p, j) => { p.classList.toggle("actif", j === courant); p.hidden = false; p.setAttribute("aria-hidden", j === courant ? "false" : "true"); });
			if (focus) onglets[courant].focus();
			relancer();
		};
		const relancer = () => {
			clearTimeout(minuteur);
			vitrine.classList.remove("en-cours"); void vitrine.offsetWidth;
			if (doux || survol || !visible) return;
			vitrine.classList.add("en-cours");
			minuteur = setTimeout(() => montrer(courant + 1), duree);
		};
		onglets.forEach((o, i) => {
			o.addEventListener("click", () => montrer(i));
			o.addEventListener("keydown", (e) => {
				if (e.key === "ArrowRight") { e.preventDefault(); montrer(i + 1, true); }
				if (e.key === "ArrowLeft") { e.preventDefault(); montrer(i - 1, true); }
			});
		});
		vitrine.addEventListener("pointerenter", () => { survol = true; relancer(); });
		vitrine.addEventListener("pointerleave", () => { survol = false; relancer(); });
		if ("IntersectionObserver" in window) new IntersectionObserver((e) => { visible = e[0].isIntersecting; relancer(); }, { threshold: 0.35 }).observe(vitrine);
		montrer(0);
	});

	surDefile();
})();
