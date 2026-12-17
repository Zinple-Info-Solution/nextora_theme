/*
 * Nextora Theme — desk enhancements
 * ---------------------------------------------------------------
 * Additive only. This file registers no overrides of existing theme
 * functions; if any block throws, the rest of the desk is unaffected.
 *
 *   1. Ctrl/Cmd + K            focus the command bar
 *   2. Row density toggle      comfortable <-> compact, remembered
 *   3. Appearance toggle       light <-> dark, remembered per user
 *   4. Sidebar collapse        remembered across reloads
 *   5. Back to top             for long item tables and reports
 *
 * Preferences live in localStorage under the "nxt:" namespace.
 */

(function ($) {
	"use strict";

	if (!window.frappe || !$) return;

	var STORE = {
		density: "nxt:density",
		sidebar: "nxt:sidebar-collapsed",
	};

	function read(key, fallback) {
		try {
			var v = window.localStorage.getItem(key);
			return v === null ? fallback : v;
		} catch (e) {
			return fallback;
		}
	}

	function write(key, value) {
		try {
			window.localStorage.setItem(key, value);
		} catch (e) {
			/* private mode / quota — preference just won't persist */
		}
	}

	function t(text) {
		return typeof window.__ === "function" ? window.__(text) : text;
	}

	/* ----------------------------------------------------------
	 * 1. Density
	 * -------------------------------------------------------- */

	function isCompact() {
		return read(STORE.density, "comfortable") === "compact";
	}

	function applyDensity(compact) {
		$("body").toggleClass("nxt-density-compact", !!compact);
		$(".nxt-density-toggle")
			.attr(
				"title",
				compact ? t("Comfortable rows") : t("Compact rows")
			)
			.find("i")
			.attr(
				"class",
				compact ? "far fa-expand-alt" : "far fa-compress-alt"
			);
	}

	function toggleDensity() {
		var next = !isCompact();
		write(STORE.density, next ? "compact" : "comfortable");
		applyDensity(next);
	}

	/* ----------------------------------------------------------
	 * 2. Appearance
	 * -------------------------------------------------------- */

	function currentTheme() {
		return document.documentElement.getAttribute("data-theme") === "dark"
			? "dark"
			: "light";
	}

	function paintTheme(mode) {
		var root = document.documentElement;
		root.setAttribute("data-theme", mode);
		root.setAttribute("data-theme-mode", mode);
		root.setAttribute("data-nx-theme", mode);
		$("body")
			.toggleClass("nx-theme-dark", mode === "dark")
			.toggleClass("nx-theme-light", mode !== "dark")
			.toggleClass("nx-dark-style", mode === "dark");

		$(".nxt-theme-toggle")
			.attr(
				"title",
				mode === "dark" ? t("Switch to light") : t("Switch to dark")
			)
			.find("i")
			.attr("class", mode === "dark" ? "far fa-sun" : "far fa-moon");
	}

	function toggleTheme() {
		var next = currentTheme() === "dark" ? "light" : "dark";
		paintTheme(next);

		// Persist against the User record so the choice survives a new
		// session and other devices. Purely best-effort.
		try {
			frappe
				.xcall("frappe.core.doctype.user.user.switch_theme", {
					theme: next === "dark" ? "Dark" : "Light",
				})
				.catch(function () {});
		} catch (e) {
			/* endpoint absent on this version — visual toggle still works */
		}
	}

	/* ----------------------------------------------------------
	 * 3. Navbar controls
	 * -------------------------------------------------------- */

	function button(cls, icon, label, handler) {
		return $(
			'<li class="nav-item nxt-icon-action ' +
				cls +
				'">' +
				'<button type="button" class="nav-link" title="' +
				label +
				'" aria-label="' +
				label +
				'">' +
				'<i class="' +
				icon +
				'"></i>' +
				"</button>" +
				"</li>"
		).on("click", "button", function (e) {
			e.preventDefault();
			handler();
		});
	}

	/* Navbar Extras (Theme Settings):
	 *   "Grouped"  — one tools menu   (default; keeps the bar quiet)
	 *   "Icons"    — a button each    (the older behaviour)
	 *   "Hidden"   — nothing added
	 */
	function extrasMode() {
		var s = window.frappe.theme_settings;
		var v = s && s.navbar_extras ? String(s.navbar_extras).trim() : "";
		if (v === "Grouped Menu") return "grouped";
		if (v === "Separate Icons") return "icons";
		if (v === "Hidden") return "hidden";
		// Default: the light/dark switch on its own. It is the only one of
		// these controls people use often enough to earn a permanent slot;
		// row density is set once and the shortcut sheet has the ? key.
		return "theme";
	}

	function mountToolsMenu($list) {
		var $li = $(
			'<li class="nav-item dropdown nxt-icon-action nxt-tools">' +
				'<button type="button" class="nav-link" data-toggle="dropdown" ' +
				'aria-haspopup="true" aria-expanded="false" title="' +
				t("Display options") +
				'" aria-label="' +
				t("Display options") +
				'"><i class="far fa-sliders-h"></i></button>' +
				'<div class="dropdown-menu dropdown-menu-right nxt-tools-menu">' +
				'<button type="button" class="dropdown-item nxt-tool-theme">' +
				'<i class="far fa-moon"></i>' +
				t("Appearance") +
				'<span class="nxt-tool-value"></span>' +
				"</button>" +
				'<button type="button" class="dropdown-item nxt-tool-density">' +
				'<i class="far fa-compress-alt"></i>' +
				t("Row density") +
				'<span class="nxt-tool-value"></span>' +
				"</button>" +
				"</div>" +
				"</li>"
		);

		function sync() {
			$li.find(".nxt-tool-theme .nxt-tool-value").text(
				currentTheme() === "dark" ? t("Dark") : t("Light")
			);
			$li.find(".nxt-tool-density .nxt-tool-value").text(
				isCompact() ? t("Compact") : t("Comfortable")
			);
		}

		$li.on("click", ".nxt-tool-theme", function (e) {
			e.preventDefault();
			toggleTheme();
			sync();
		});

		$li.on("click", ".nxt-tool-density", function (e) {
			e.preventDefault();
			toggleDensity();
			sync();
		});

		$list.append($li);
		sync();
	}

	function mountNavbarControls() {
		var $list = $(".nx-navbar .nx-nav-right > ul");
		if (!$list.length || $list.find(".nxt-icon-action").length) return;

		var mode = extrasMode();

		if (mode === "theme") {
			$list.append(
				button(
					"nxt-theme-toggle",
					"far fa-moon",
					t("Switch to dark"),
					toggleTheme
				)
			);
		} else if (mode === "grouped") {
			mountToolsMenu($list);
		} else if (mode === "icons") {
			$list.append(
				button(
					"nxt-theme-toggle",
					"far fa-moon",
					t("Switch to dark"),
					toggleTheme
				)
			);
			$list.append(
				button(
					"nxt-density-toggle",
					"far fa-compress-alt",
					t("Compact rows"),
					toggleDensity
				)
			);
		}

		// No keyboard hint chip here. Frappe's own placeholder already
		// ends in the shortcut ("Search or type a command (Ctrl + G)"), so
		// adding a second one printed it twice and the padding reserved
		// for the chip truncated the placeholder itself.
		$(".nx-navbar .nxt-kbd-hint").remove();

		// Broken logo images. Both the app logo and the runtime company
		// logo point at whatever path Theme Settings holds; if that file is
		// missing the browser paints its own torn-page placeholder, which is
		// the grey box at each end of the bar. Hide the image (and an empty
		// company-logo <li>) rather than show it.
		$(".nx-navbar .logo img, .nx-navbar .navbar-company-logo-li img")
			.off("error.nxtLogo")
			.on("error.nxtLogo", function () {
				$(this).css("display", "none");
				$(this).closest(".navbar-company-logo-li").remove();
			})
			.each(function () {
				// complete && naturalWidth === 0 means it already failed
				// before the handler was bound.
				if (this.complete && this.naturalWidth === 0) {
					$(this).trigger("error.nxtLogo");
				}
			});

		applyDensity(isCompact());
		paintTheme(currentTheme());
	}

	/* ----------------------------------------------------------
	 * 4. Back to top
	 * -------------------------------------------------------- */

	function mountBackToTop() {
		if ($(".nxt-to-top").length) return;

		var $btn = $(
			'<button type="button" class="nxt-to-top" aria-label="' +
				t("Back to top") +
				'" title="' +
				t("Back to top") +
				'"><i class="far fa-arrow-up"></i></button>'
		).on("click", function () {
			window.scrollTo({ top: 0, behavior: "smooth" });
		});

		$("body").append($btn);

		var ticking = false;
		$(window).on("scroll.nxtToTop", function () {
			if (ticking) return;
			ticking = true;
			window.requestAnimationFrame(function () {
				$btn.toggleClass("is-visible", window.scrollY > 500);
				ticking = false;
			});
		});
	}

	/* ----------------------------------------------------------
	 * 5. Sidebar collapse memory
	 * -------------------------------------------------------- */

	function restoreSidebar() {
		// Theme Settings > "Always Close Sub Menu" already forces the
		// collapsed state; don't fight an explicit admin setting.
		if ($("body").data("close-sub-menu") == "1") return;

		if (read(STORE.sidebar, "0") === "1") {
			$(".btn-toggle-main-menu").removeClass("menu-shown");
			$("body").addClass("hide-main-menu");
		}
	}

	function watchSidebar() {
		$(document).on("click.nxtSidebar", ".btn-toggle-main-menu", function () {
			// Runs after the theme's own handler has flipped the class.
			window.setTimeout(function () {
				write(
					STORE.sidebar,
					$("body").hasClass("hide-main-menu") ? "1" : "0"
				);
			}, 0);
		});
	}

	/* ----------------------------------------------------------
	 * 6. Keyboard
	 * -------------------------------------------------------- */

	function bindKeys() {
		$(document).on("keydown.nxtKeys", function (e) {
			if (!(e.ctrlKey || e.metaKey) || e.altKey) return;
			if (String(e.key).toLowerCase() !== "k") return;

			var $input = $("#navbar-search");
			if (!$input.length) return;

			e.preventDefault();
			$(".nx-navbar .nx-nav-search").show();
			$input.trigger("focus").trigger("select");
		});
	}

	/* ----------------------------------------------------------
	 * Boot
	 * -------------------------------------------------------- */

	function boot() {
		try {
			mountNavbarControls();
		} catch (e) {
			console.warn("[nextora] navbar controls:", e);
		}
		try {
			mountBackToTop();
		} catch (e) {
			console.warn("[nextora] back to top:", e);
		}
		try {
			restoreSidebar();
		} catch (e) {
			console.warn("[nextora] sidebar state:", e);
		}
	}

	// Apply density before first paint so rows don't reflow visibly.
	try {
		applyDensity(isCompact());
	} catch (e) {}

	$(document).on("toolbar_setup nx-app-loaded", function () {
		window.setTimeout(boot, 0);
	});

	$(document).ready(function () {
		bindKeys();
		watchSidebar();
		// The navbar is rendered by the Vue bundle; retry once in case
		// this file finished loading before the toolbar existed.
		window.setTimeout(boot, 1200);
	});
})(window.jQuery);
