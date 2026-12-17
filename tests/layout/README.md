# Navbar layout tests

Headless Chromium checks against a faithful copy of `frappe.templates.navbar`
(taken from `nextora_theme.app.min.js`), compiled with the real cascade:
`_header.scss` -> `_nextora-erp.scss` -> `_nextora-navbar.scss`.

These exist because the navbar has two traps that CSS review alone missed:

1. `.nx-nav-left`, `.nx-nav-right` and `form.nx-nav-search` are all floats,
   and the search form is a *later sibling* that floats right. Removing any
   float turns them into full-width blocks and the search box drops out of
   the bar.
2. `.navbar-breadcrumbs` is offset with `position: relative; left: 75px`,
   so its layout box sits 75px left of where it renders. Anything placed
   after it gets silently overlapped.

## Run

    pip install playwright && playwright install chromium
    python build_nav.py     # compile the three partials together
    python stress.py        # 25 layout assertions
    python check.py         # per-width measurement dump

## What is asserted

* every icon control shares one centre line (spread < 0.6px)
* the search form stays on the bar's centre line and inside the 60px strip
* left / search / right never overlap, in LTR and RTL
* the placeholder is not clipped
* no horizontal page scroll
* no overlap between logo, breadcrumbs and the context chips

Across 1920 / 1600 / 1440 / 1280 / 1100 / 1024 / 900px, with variants for a
long breadcrumb, a production site (no context chips), RTL, the runtime
company-logo `<li>`, and Navbar Extras set to Hidden.

---

# Sidebar layout tests

    python build_side.py                      # compiles with AND without the fix
    python side_check.py sidefull.css   AFTER
    python side_check.py sidebefore.css BEFORE   # shows the original bugs

## The bugs these catch

`_side-menu.scss` positions all three list variants absolutely with a
hand-measured offset from the top of the panel:

    .links-list      top: 115px
    .dropdown-list   top: 165px
    .shortcuts-list  top: 170px

They sit under the same header, so they should share one value. They differ
by 55px, and nothing recalculates when the header changes height. Measured:
the links list **overlapped the tabs by 43px**. `_nextora-sidebar.scss`
replaces the offsets with a flex column, so the lists start where the header
actually ends in any language.

Two more the harness found:

* rail tiles were **73px and 87px** with an uneven 79/93px pitch, because the
  label was a single ellipsised line ("Recruitme..."). Now two clamped lines
  at a whole-pixel line-height, so every tile is 93px.
* the open group header was `color:#fff` on a background `_nextora-ui.scss`
  had reset to white — **contrast ratio 1.0**, an invisible label. The
  contrast guard fails the old stylesheet and passes the new one.

## Asserted

* no overlap between the tabs and whichever list is showing
* no dead gap under the tabs (<= 24px)
* the list stays inside the panel and scrolls
* rail tiles share one height and one pitch; no clipped labels
* no text below a 2.0 contrast ratio against its painted background

Cases: dropdown list, links list, shortcuts list, tabs hidden, a long
translated module name, and RTL.
