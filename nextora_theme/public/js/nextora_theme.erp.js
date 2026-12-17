/*
 * Nextora Theme — ERP workflow layer
 * ---------------------------------------------------------------
 * Companion to nextora_theme.enhance.js. Same rules apply: additive
 * only, nothing here overrides a Frappe or theme function, and every
 * mount point is wrapped so a failure in one feature cannot take the
 * desk down with it.
 *
 *   1. Environment badge     "you are on STAGING, not production"
 *   2. Company context chip  active company + fiscal year, always visible
 *   3. Recents & pinned      jump back to the document you just left
 *   4. Unsaved pill          a dirty form is visible from the navbar
 *   5. Shortcut sheet        press ? for everything the desk can do
 *
 * Each feature can be switched off in Theme Settings. When a setting has
 * never been saved the field is absent from the Singles table, so an
 * absent value is treated as ON — a fresh install gets the full theme.
 *
 * State lives in localStorage under "nxt:" and is per browser, per user.
 */

(function ($) {
	"use strict";

	if (!window.frappe || !$) return;

	var STORE = {
		recents: "nxt:recents",
		pinned: "nxt:pinned",
		envDismissed: "nxt:env-dismissed",
	};

	var MAX_RECENTS = 12;
	var MAX_PINNED = 12;

	/* ----------------------------------------------------------
	 * Small helpers
	 * -------------------------------------------------------- */

	function t(text) {
		return typeof window.__ === "function" ? window.__(text) : text;
	}

	function esc(text) {
		return frappe.utils && frappe.utils.escape_html
			? frappe.utils.escape_html(String(text == null ? "" : text))
			: String(text == null ? "" : text).replace(/[&<>"']/g, function (c) {
					return {
						"&": "&amp;",
						"<": "&lt;",
						">": "&gt;",
						'"': "&quot;",
						"'": "&#39;",
					}[c];
			  });
	}

	function readJSON(key, fallback) {
		try {
			var raw = window.localStorage.getItem(key);
			if (!raw) return fallback;
			var parsed = JSON.parse(raw);
			return Array.isArray(parsed) ? parsed : fallback;
		} catch (e) {
			return fallback;
		}
	}

	function writeJSON(key, value) {
		try {
			window.localStorage.setItem(key, JSON.stringify(value));
		} catch (e) {
			/* private mode or quota — the feature degrades to session-only */
		}
	}

	// Theme Settings values arrive as strings ("0" / "1") and are absent
	// until the admin saves the form once.
	function enabled(field) {
		var s = window.frappe.theme_settings;
		if (!s || !(field in s) || s[field] === null || s[field] === "") {
			return true;
		}
		return String(s[field]) === "1";
	}

	function settingValue(field) {
		var s = window.frappe.theme_settings;
		if (!s || !(field in s) || s[field] === null) return "";
		return String(s[field]).trim();
	}

	/* ----------------------------------------------------------
	 * 1. Environment badge
	 * ------------------------------------------------------------
	 * Order of precedence: an explicit label in Theme Settings wins,
	 * then developer_mode, then a hostname heuristic. Production sites
	 * get nothing at all — the absence of a badge is the signal.
	 * -------------------------------------------------------- */

	function detectEnvironment() {
		var manual = settingValue("environment_label");
		if (manual) {
			return { label: manual, tone: toneFor(manual) };
		}

		var host = String(window.location.hostname || "").toLowerCase();
		var patterns = [
			{ re: /(^|[.\-_])local(host)?([.\-_]|$)/, label: "Local", tone: "dev" },
			{ re: /(^|[.\-_])dev([.\-_]|$)/, label: "Development", tone: "dev" },
			{ re: /(^|[.\-_])(stag|staging)([.\-_]|$)/, label: "Staging", tone: "staging" },
			{ re: /(^|[.\-_])(uat|qa)([.\-_]|$)/, label: "UAT", tone: "staging" },
			{ re: /(^|[.\-_])(test|sandbox)([.\-_]|$)/, label: "Test", tone: "staging" },
			{ re: /(^|[.\-_])(demo|training)([.\-_]|$)/, label: "Demo", tone: "dev" },
		];

		for (var i = 0; i < patterns.length; i++) {
			if (patterns[i].re.test(host)) {
				return { label: patterns[i].label, tone: patterns[i].tone };
			}
		}

		if (frappe.boot && frappe.boot.developer_mode) {
			return { label: "Developer", tone: "dev" };
		}

		return null;
	}

	function toneFor(label) {
		var l = String(label).toLowerCase();
		if (/prod|live/.test(l)) return "danger";
		if (/stag|uat|qa|test|sandbox/.test(l)) return "staging";
		return "dev";
	}

	function mountEnvironmentBadge($context) {
		if (!enabled("enable_environment_badge")) return;
		if ($context.find(".nxt-env-badge").length) return;

		var env = detectEnvironment();
		if (!env) return;

		$context.append(
			'<span class="nxt-chip nxt-env-badge" data-env-tone="' +
				esc(env.tone) +
				'" title="' +
				esc(t("This site is not production")) +
				'">' +
				'<i class="far fa-exclamation-triangle"></i>' +
				esc(env.label) +
				"</span>"
		);

		$("body")
			.addClass("nxt-has-env")
			.attr("data-nxt-env-tone", env.tone);
	}

	/* ----------------------------------------------------------
	 * 2. Company / fiscal year chip
	 * ------------------------------------------------------------
	 * In a multi-company book the difference between two invoices is
	 * often only which company they were posted against.
	 * -------------------------------------------------------- */

	function mountCompanyChip($context) {
		if (!enabled("enable_company_chip")) return;
		if ($context.find(".nxt-company-chip").length) return;

		var company = "";
		var fiscalYear = "";

		try {
			company =
				(frappe.defaults && frappe.defaults.get_user_default("Company")) ||
				(frappe.boot && frappe.boot.sysdefaults && frappe.boot.sysdefaults.company) ||
				"";
			fiscalYear =
				(frappe.defaults && frappe.defaults.get_user_default("fiscal_year")) ||
				(frappe.boot && frappe.boot.sysdefaults && frappe.boot.sysdefaults.fiscal_year) ||
				"";
		} catch (e) {
			/* ERPNext not installed on this site — chip simply won't mount */
		}

		if (!company) return;

		var html =
			'<span class="nxt-chip nxt-company-chip" title="' +
			esc(t("Active company") + ": " + company) +
			'">' +
			'<i class="far fa-building"></i>' +
			'<span class="nxt-company-name">' +
			esc(company) +
			"</span>";

		if (fiscalYear) {
			html +=
				'<span class="nxt-chip-sep">/</span>' +
				'<span class="nxt-fy">' +
				esc(fiscalYear) +
				"</span>";
		}

		html += "</span>";
		$context.append(html);
	}

	/* ----------------------------------------------------------
	 * 3. Recents & pinned
	 * -------------------------------------------------------- */

	function routeKey(route) {
		return route.join("/");
	}

	function describeRoute(route) {
		// Returns null for routes not worth remembering (Workspaces, the
		// desk home, modal-driven sub-routes).
		if (!route || !route.length) return null;

		var kind = route[0];

		if (kind === "Form" && route.length >= 3) {
			var name = route.slice(2).join("/");
			if (name === "new") return null;
			return {
				key: routeKey(route),
				route: route.slice(),
				title: decodeURIComponent(name),
				meta: decodeURIComponent(route[1]),
				icon: "far fa-file-alt",
				isId: true,
			};
		}

		if ((kind === "List" || kind === "list") && route.length >= 2) {
			var view = route[2] && route[2] !== "List" ? route[2] : "";
			return {
				key: routeKey(route),
				route: route.slice(),
				title: decodeURIComponent(route[1]),
				meta: view ? t("List") + " \u00b7 " + view : t("List"),
				icon: "far fa-list-ul",
				isId: false,
			};
		}

		if (kind === "query-report" && route.length >= 2) {
			return {
				key: routeKey(route),
				route: route.slice(),
				title: decodeURIComponent(route[1]),
				meta: t("Report"),
				icon: "far fa-chart-bar",
				isId: false,
			};
		}

		if (kind === "dashboard-view" && route.length >= 2) {
			return {
				key: routeKey(route),
				route: route.slice(),
				title: decodeURIComponent(route[1]),
				meta: t("Dashboard"),
				icon: "far fa-tachometer-alt",
				isId: false,
			};
		}

		return null;
	}

	function recordRoute() {
		if (!enabled("enable_recent_documents")) return;

		var entry;
		try {
			entry = describeRoute(frappe.get_route() || []);
		} catch (e) {
			return;
		}
		if (!entry) return;

		var list = readJSON(STORE.recents, []).filter(function (item) {
			return item && item.key !== entry.key;
		});

		entry.ts = Date.now();
		list.unshift(entry);
		writeJSON(STORE.recents, list.slice(0, MAX_RECENTS));
	}

	function isPinned(key) {
		return readJSON(STORE.pinned, []).some(function (item) {
			return item && item.key === key;
		});
	}

	function togglePin(entry) {
		var pinned = readJSON(STORE.pinned, []);
		var next = pinned.filter(function (item) {
			return item && item.key !== entry.key;
		});

		if (next.length === pinned.length) {
			next.unshift(entry);
			next = next.slice(0, MAX_PINNED);
		}

		writeJSON(STORE.pinned, next);
	}

	function itemHTML(entry, pinnedFlag) {
		return (
			'<li class="nxt-recent-item" tabindex="0" data-key="' +
			esc(entry.key) +
			'">' +
			'<span class="nxt-recent-icon"><i class="' +
			esc(entry.icon || "far fa-file-alt") +
			'"></i></span>' +
			'<span class="nxt-recent-text">' +
			'<span class="nxt-recent-title' +
			(entry.isId ? " is-id" : "") +
			'">' +
			esc(entry.title) +
			"</span>" +
			'<span class="nxt-recent-meta">' +
			esc(entry.meta || "") +
			"</span>" +
			"</span>" +
			'<button type="button" class="nxt-recent-pin' +
			(pinnedFlag ? " is-pinned" : "") +
			'" title="' +
			esc(pinnedFlag ? t("Unpin") : t("Pin")) +
			'" aria-label="' +
			esc(pinnedFlag ? t("Unpin") : t("Pin")) +
			'"><i class="' +
			(pinnedFlag ? "fas" : "far") +
			' fa-star"></i></button>' +
			"</li>"
		);
	}

	function renderRecents($menu) {
		var pinned = readJSON(STORE.pinned, []);
		var recents = readJSON(STORE.recents, []).filter(function (item) {
			return (
				item &&
				!pinned.some(function (p) {
					return p && p.key === item.key;
				})
			);
		});

		var $list = $menu.find(".nxt-recents-list").empty();

		if (!pinned.length && !recents.length) {
			$list.append(
				'<li class="nxt-recents-empty">' +
					esc(t("Documents you open will appear here.")) +
					"</li>"
			);
			return;
		}

		if (pinned.length) {
			$list.append(
				'<li class="nxt-recents-section-label">' + esc(t("Pinned")) + "</li>"
			);
			pinned.forEach(function (entry) {
				$list.append(itemHTML(entry, true));
			});
		}

		if (recents.length) {
			$list.append(
				'<li class="nxt-recents-section-label">' + esc(t("Recent")) + "</li>"
			);
			recents.forEach(function (entry) {
				$list.append(itemHTML(entry, false));
			});
		}
	}

	function lookupEntry(key) {
		var all = readJSON(STORE.pinned, []).concat(readJSON(STORE.recents, []));
		for (var i = 0; i < all.length; i++) {
			if (all[i] && all[i].key === key) return all[i];
		}
		return null;
	}

	function mountRecents($navRight) {
		if (!enabled("enable_recent_documents")) return;
		var mode = extrasMode();
		// "theme" keeps the bar to a single extra control, so recents is not
		// mounted there. Switch Navbar Extras to Grouped Menu or Separate
		// Icons to get it back.
		if (mode === "hidden" || mode === "theme") return;
		if ($navRight.find(".nxt-recents").length) return;

		var $li = $(
			'<li class="nav-item dropdown nxt-icon-action nxt-recents">' +
				'<button type="button" class="nav-link" data-toggle="dropdown" ' +
				'aria-haspopup="true" aria-expanded="false" title="' +
				esc(t("Recent documents")) +
				'" aria-label="' +
				esc(t("Recent documents")) +
				'"><i class="far fa-history"></i></button>' +
				'<div class="dropdown-menu dropdown-menu-right nxt-recents-menu">' +
				'<div class="nxt-recents-head">' +
				"<span>" +
				esc(t("Jump back to")) +
				"</span>" +
				'<button type="button" class="nxt-recents-clear">' +
				esc(t("Clear")) +
				"</button>" +
				"</div>" +
				'<ul class="nxt-recents-list"></ul>' +
				"</div>" +
				"</li>"
		);

		$navRight.append($li);

		var $menu = $li.find(".nxt-recents-menu");

		// Render on open so the list is never stale.
		$li.on("click", '[data-toggle="dropdown"]', function () {
			renderRecents($menu);
		});

		$menu.on("click", ".nxt-recents-clear", function (e) {
			e.stopPropagation();
			writeJSON(STORE.recents, []);
			renderRecents($menu);
		});

		$menu.on("click", ".nxt-recent-pin", function (e) {
			e.preventDefault();
			e.stopPropagation();
			var key = $(this).closest(".nxt-recent-item").data("key");
			var entry = lookupEntry(key);
			if (entry) togglePin(entry);
			renderRecents($menu);
		});

		function open($item) {
			var entry = lookupEntry($item.data("key"));
			if (!entry) return;
			try {
				frappe.set_route(entry.route);
			} catch (err) {
				window.location.hash = "#" + entry.route.join("/");
			}
		}

		$menu.on("click", ".nxt-recent-item", function () {
			open($(this));
		});

		$menu.on("keydown", ".nxt-recent-item", function (e) {
			if (e.key === "Enter" || e.key === " ") {
				e.preventDefault();
				open($(this));
			}
		});

		renderRecents($menu);
	}

	/* ----------------------------------------------------------
	 * 4. Unsaved pill
	 * ------------------------------------------------------------
	 * Polled rather than hooked: Frappe's dirty state is set from a
	 * dozen places (grid edits, child table paste, quick entry) and
	 * wrapping them all would mean overriding form internals.
	 * -------------------------------------------------------- */

	var dirtyTimer = null;

	function currentDirtyForm() {
		var frm = window.cur_frm;
		if (!frm || !frm.doc) return null;
		if (!frm.doc.__unsaved) return null;
		// A form that isn't on screen (stale cur_frm after routing away)
		// shouldn't raise the flag.
		if (!frm.page || !frm.page.wrapper || !$(frm.page.wrapper).is(":visible")) {
			return null;
		}
		return frm;
	}

	function paintDirty($context) {
		var frm = currentDirtyForm();
		var $pill = $context.find(".nxt-dirty-pill");

		if (!frm) {
			$pill.remove();
			return;
		}

		if (!$pill.length) {
			$pill = $(
				'<span class="nxt-chip nxt-dirty-pill" title="' +
					esc(t("Unsaved changes — click to save")) +
					'"><span>' +
					esc(t("Unsaved")) +
					"</span></span>"
			).on("click", function () {
				var f = window.cur_frm;
				if (f && typeof f.save === "function") {
					f.save();
				}
			});
			$context.append($pill);
		}
	}

	function watchDirty($context) {
		if (!enabled("enable_unsaved_indicator")) return;
		if (dirtyTimer) window.clearInterval(dirtyTimer);

		dirtyTimer = window.setInterval(function () {
			try {
				paintDirty($context);
			} catch (e) {
				window.clearInterval(dirtyTimer);
				dirtyTimer = null;
			}
		}, 900);
	}

	/* ----------------------------------------------------------
	 * 5. Shortcut sheet
	 * -------------------------------------------------------- */

	var SHORTCUTS = [
		{
			group: "Navigation",
			keys: [
				["Ctrl K", "Open the command bar"],
				["G then H", "Go to the workspace home"],
				["Ctrl G", "Switch workspace"],
				["Ctrl \u2191 / \u2193", "Previous / next document"],
			],
		},
		{
			group: "Documents",
			keys: [
				["Ctrl S", "Save"],
				["Ctrl B", "Submit"],
				["Ctrl D", "Duplicate"],
				["Ctrl P", "Print"],
				["Esc", "Close dialog"],
			],
		},
		{
			group: "Lists & reports",
			keys: [
				["Ctrl Shift F", "Focus the filter row"],
				["Ctrl R", "Refresh the list"],
				["Ctrl Enter", "Apply filters"],
			],
		},
		{
			group: "This theme",
			keys: [
				["?", "Show this sheet"],
				["Ctrl K", "Focus the desk search"],
			],
		},
	];

	function showShortcutSheet() {
		var html = '<div class="nxt-keys-grid">';

		SHORTCUTS.forEach(function (section) {
			html += "<div><h6>" + esc(t(section.group)) + "</h6><dl>";
			section.keys.forEach(function (pair) {
				html +=
					'<div class="nxt-key-row"><dd>' +
					esc(t(pair[1])) +
					"</dd><dt><kbd>" +
					esc(pair[0]) +
					"</kbd></dt></div>";
			});
			html += "</dl></div>";
		});

		html += "</div>";

		try {
			var d = new frappe.ui.Dialog({
				title: t("Keyboard shortcuts"),
				size: "large",
			});
			$(d.body).html(html);
			d.show();
		} catch (e) {
			/* Dialog class missing — silently skip rather than break the key */
		}
	}

	// Matches nextora_theme.enhance.js — see Theme Settings > Navbar Extras.
	function extrasMode() {
		var s = window.frappe.theme_settings;
		var v = s && s.navbar_extras ? String(s.navbar_extras).trim() : "";
		if (v === "Grouped Menu") return "grouped";
		if (v === "Separate Icons") return "icons";
		if (v === "Hidden") return "hidden";
		return "theme"; // light/dark switch only
	}

	function mountHelpButton($navRight) {
		var mode = extrasMode();
		// The ? key still opens the sheet in every mode; this is only about
		// whether it also earns a navbar icon.
		if (mode === "hidden" || mode === "theme") return;

		// Grouped mode: ride along inside the tools menu enhance.js built,
		// so the bar gains a menu item rather than a fourth loose icon.
		var $tools = $navRight.find(".nxt-tools-menu");
		if (mode === "grouped" && $tools.length) {
			// An earlier retry may have added the standalone button before
			// enhance.js finished building the menu.
			$navRight.find(".nxt-keys-btn").remove();
			if ($tools.find(".nxt-tool-keys").length) return;
			$tools
				.append(
					'<div class="dropdown-divider"></div>' +
						'<button type="button" class="dropdown-item nxt-tool-keys">' +
						'<i class="far fa-keyboard"></i>' +
						esc(t("Keyboard shortcuts")) +
						'<span class="nxt-tool-value">?</span>' +
						"</button>"
				)
				.on("click", ".nxt-tool-keys", function (e) {
					e.preventDefault();
					showShortcutSheet();
				});
			return;
		}

		if ($navRight.find(".nxt-keys-btn").length) return;

		$(
			'<li class="nav-item nxt-icon-action nxt-keys-btn">' +
				'<button type="button" class="nav-link" title="' +
				esc(t("Keyboard shortcuts")) +
				'" aria-label="' +
				esc(t("Keyboard shortcuts")) +
				'"><i class="far fa-keyboard"></i></button>' +
				"</li>"
		)
			.on("click", "button", function (e) {
				e.preventDefault();
				showShortcutSheet();
			})
			.appendTo($navRight);
	}

	function bindHelpKey() {
		$(document).on("keydown.nxtHelp", function (e) {
			if (e.key !== "?" || e.ctrlKey || e.metaKey || e.altKey) return;

			// Never steal the key from an input, textarea or rich-text field.
			var tag = (e.target && e.target.tagName) || "";
			if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
			if (e.target && $(e.target).closest('[contenteditable="true"]').length) {
				return;
			}

			e.preventDefault();
			showShortcutSheet();
		});
	}

	/* ----------------------------------------------------------
	 * Boot
	 * -------------------------------------------------------- */

	function contextStrip() {
		var $left = $(".nx-navbar .nx-nav-left");
		if (!$left.length) return null;

		var $strip = $left.find(".nxt-context");
		if (!$strip.length) {
			$strip = $('<div class="nxt-context"></div>').appendTo($left);
		}
		return $strip;
	}

	function boot() {
		var $strip = contextStrip();
		var $navRight = $(".nx-navbar .nx-nav-right > ul");

		if ($strip) {
			try {
				mountEnvironmentBadge($strip);
			} catch (e) {
				console.warn("[nextora] environment badge:", e);
			}
			try {
				mountCompanyChip($strip);
			} catch (e) {
				console.warn("[nextora] company chip:", e);
			}
			try {
				watchDirty($strip);
			} catch (e) {
				console.warn("[nextora] unsaved indicator:", e);
			}
		}

		if ($navRight.length) {
			try {
				mountRecents($navRight);
			} catch (e) {
				console.warn("[nextora] recents:", e);
			}
			try {
				mountHelpButton($navRight);
			} catch (e) {
				console.warn("[nextora] shortcut sheet:", e);
			}
		}
	}

	$(document).on("toolbar_setup nx-app-loaded", function () {
		window.setTimeout(boot, 0);
	});

	$(document).ready(function () {
		bindHelpKey();

		// The navbar is rendered by the Vue bundle, which may finish after
		// this file does. One retry covers a cold cache.
		window.setTimeout(boot, 1200);

		try {
			if (frappe.router && typeof frappe.router.on === "function") {
				frappe.router.on("change", function () {
					window.setTimeout(recordRoute, 120);
				});
			} else {
				$(document).on("page-change", function () {
					window.setTimeout(recordRoute, 120);
				});
			}
			window.setTimeout(recordRoute, 800);
		} catch (e) {
			console.warn("[nextora] route tracking:", e);
		}
	});
})(window.jQuery);
