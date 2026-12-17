# Faithful copy of frappe.templates.navbar from nextora_theme.app.min.js
NAVBAR = """
<div class="nx-navbar-overlay"></div>
<div class="nx-navbar nextoratheme-nav">
  <div class="container-fluid">
    <div class="nx-nav-left">
      <button type="button" class="btn-open-mobile-menu"><i class="fa">&#9776;</i></button>
      <button type="button" class="btn-open-modules"><i class="fa">&#9638;</i></button>
      <div class="logo" id="nextoratheme-app-logo">
        <a href="#"><img src="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='104' height='24'%3E%3Ctext x='0' y='18' font-family='Inter' font-size='17' font-weight='700' fill='%23185fa5'%3ENextora%3C/text%3E%3C/svg%3E"></a>
      </div>
      <div class="navbar-breadcrumbs">
        <ul class="nav navbar-nav d-none d-sm-flex" id="navbar-breadcrumbs">
          <li><a href="#">Accounts</a></li><li><a href="#">Purchase Invoice</a></li>
        </ul>
      </div>
      __CONTEXT__
    </div>
    <div class="nx-nav-right">
      <ul class="list-unstyled">
        <li class="nav-item dropdown dropdown-user">
          <a class="nav-link dropdown-toggle dropdown-user-link" data-toggle="dropdown">
            <span class="nx-nav-avatar"><span class="av">A</span></span>
            <span class="nx-user-info">
              <span class="user-name">Administrator</span>
              <span class="user-status">System Manager</span>
            </span>
            <span class="avatar-status-online"></span>
          </a>
        </li>
        <li class="nav-item dropdown nx-dropdown-notifications">
          <a class="nav-link notifications-unseen" data-toggle="dropdown"><i class="fa">&#9737;</i><span class="badge">3</span></a>
        </li>
        <li class="nav-item dropdown dropdown-language">
          <a class="dropdown-lang-link" data-toggle="dropdown"><span class="nx-lang-flag lang-en"></span>EN</a>
        </li>
        <li class="nav-item dropdown-full-screen"><button type="button"><i class="fa">&#11036;</i></button></li>
        __EXTRAS__
      </ul>
    </div>
    <form class="nx-nav-search" onsubmit="return false;">
      <input id="navbar-search" type="text" class="form-control"
             placeholder="Search or type a command (Ctrl + G)">
      <span class="search-icon"><i class="fa">&#9906;</i></span>
      <button type="button" class="nx-nav-search-close"><i class="fa">&times;</i></button>
    </form>
  </div>
</div>
"""

CONTEXT = """<div class="nxt-context">
  <span class="nxt-chip nxt-env-badge" data-env-tone="staging"><i>&#9888;</i>UAT</span>
  <span class="nxt-chip nxt-company-chip"><i>&#9974;</i><span>Infraholic Innovations</span><span class="nxt-chip-sep">/</span><span class="nxt-fy">2026-2027</span></span>
  <span class="nxt-chip nxt-dirty-pill"><span>Unsaved</span></span>
</div>"""

EXTRAS = """
<li class="nav-item dropdown nxt-icon-action nxt-tools"><button type="button" class="nav-link"><i class="fa">&#9881;</i></button></li>
<li class="nav-item dropdown nxt-icon-action nxt-recents"><button type="button" class="nav-link"><i class="fa">&#8635;</i></button></li>
"""

SHIM = """
body{margin:0;background:var(--nxt-canvas);font-family:var(--nxt-font-ui);}
.container-fluid{padding:0 12px;}
.container-fluid::after{content:"";display:table;clear:both;}
.nx-navbar{position:relative !important;}
.nx-navbar .fa{font-style:normal;}
.nx-navbar a{text-decoration:none;color:var(--nxt-ink-2);cursor:pointer;}
.navbar-breadcrumbs ul{list-style:none;margin:0;padding:0;display:flex;gap:6px;}
.navbar-breadcrumbs li>a{font-size:13px;font-weight:550;}
.navbar-breadcrumbs li+li::before{content:"\\203A";margin-right:6px;color:var(--nxt-ink-3);}
.nx-nav-avatar .av{width:30px;height:30px;border-radius:50%;background:#1f9d55;color:#fff;
  display:grid;place-items:center;font-size:13px;font-weight:640;}
.nx-lang-flag.lang-en{background:linear-gradient(180deg,#b22234 0 33%,#fff 33% 66%,#3c3b6e 66%) !important;}
.nxt-chip i{font-style:normal;}
.nx-nav-search .form-control{font-family:inherit;outline:none;}
"""

def page(css, with_context=True, with_extras=True, fonts=True):
    nav = NAVBAR.replace("__CONTEXT__", CONTEXT if with_context else "")
    nav = nav.replace("__EXTRAS__", EXTRAS if with_extras else "")
    f = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap">') if fonts else ''
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{f}
<style>{css}{SHIM}</style></head><body>{nav}</body></html>"""
