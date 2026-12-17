# Mirrors the Vue render tree in nextora_theme.app.min.js:
#   .side-menu > .side-menu-icons.menu-icons-with-label > ul.list-unstyled > li > a > div>i + span
#             > .side-menu-items > ul.list-unstyled > li.navigation-divider
#                                > .side-menu-search > input + i.far.fa-search
#                                > .side-menu-tabs > ul > li > a
#                                > ul.dropdown-list | ul.links-list | ul.shortcuts-list
MODULES = ["Home","Accounting","Payables","Recruitment","Receivables","Buying",
           "Financial Reports","Selling","Employee Lifecycle","Manufacturing",
           "Quality Management","Asset Management"]

def rail(active=0):
    out=[]
    for i,m in enumerate(MODULES):
        cls=' class="active"' if i==active else ''
        out.append(f'<li{cls}><a href="#"><div><i class="fal">&#9635;</i></div>'
                   f'<span>{m}</span></a></li>')
    return '<div class="side-menu-icons menu-icons-with-label"><ul class="list-unstyled">'+''.join(out)+'</ul></div>'

GROUPS = {"ACCOUNTING":["Chart of Accounts","Company","Journal Entry","Payment Entry"],
          "STOCK":["Item","Warehouse","Stock Entry"],
          "CRM":["Lead","Customer Group","Territory"],
          "DATA IMPORT AND SETTINGS":["Data Import","Bulk Update"]}

def dropdown_list():
    li=[]
    for i,(g,links) in enumerate(GROUPS.items()):
        sub=''.join(f'<li><a href="#">{l}</a></li>' for l in links)
        cls=' class="active"' if i==0 else ''
        li.append(f'<li{cls}><a href="#">{g}<i class="far fa-angle-down sub-menu-arrow">&#9662;</i></a>'
                  f'<ul class="list-unstyled desktop-list-menu">{sub}</ul></li>')
    return '<ul class="dropdown-list list-unstyled">'+''.join(li)+'</ul>'

def links_list():
    return '<ul class="links-list list-unstyled">'+''.join(
        f'<li><a href="#">Link {i}</a></li>' for i in range(1,15))+'</ul>'

def shortcuts_list():
    return '<ul class="shortcuts-list list-unstyled">'+''.join(
        f'<li><a href="#">Shortcut {i}<i class="far fa-external-link-alt">&#8599;</i></a></li>'
        for i in range(1,9))+'</ul>'

HEADER = '''<ul class="list-unstyled"><li class="navigation-divider">
  <div class="d-flex align-items-center">
    <span class="navigation-divider-module-name"><span class="sub-menu-icon"><i>&#8962;</i></span>HOME</span>
    <div class="ml-auto dropdown"><button type="button" class="btn-edit-menu"><i class="far fa-cog">&#9881;</i></button></div>
  </div></li></ul>'''

SEARCH = ('<div class="side-menu-search"><input type="text" class="form-control" '
          'placeholder="Search ..."><i class="far fa-search">&#9906;</i></div>')

TABS = '''<div class="side-menu-tabs"><ul class="list-unstyled">
  <li class="active"><a href="#"><i class="far fa-bars mr-1">&#9776;</i>Menu</a></li>
  <li><a href="#"><i class="far fa-star mr-1">&#9734;</i>Shortcuts</a></li>
</ul></div>'''

def sidebar(list_html, tabs=True, header_text="HOME"):
    h = HEADER.replace(">HOME<", f">{header_text}<")
    return ('<div class="side-menu" id="side-menu">' + rail() +
            '<div class="side-menu-items">' + h + SEARCH +
            (TABS if tabs else '') + list_html + '</div></div>')

SHIM = """
body{margin:0;background:var(--nxt-canvas);font-family:var(--nxt-font-ui);}
.side-menu{top:0 !important;height:720px;}
.side-menu .side-menu-icons{background:#0c447c;color:#fff;}
.side-menu .side-menu-icons > ul > li > a{color:#cfe0f2 !important;}
.side-menu .side-menu-icons > ul > li > a > div{background:rgba(255,255,255,.10);color:#e8f1fb;}
.side-menu .side-menu-icons > ul > li.active > a > div{background:#fff !important;color:#0c447c !important;}
.side-menu .side-menu-icons > ul > li.active > a > span{color:#fff !important;}
.side-menu .side-menu-icons > ul > li.active{color:#8fc0f0;}
.side-menu .side-menu-items .dropdown-list > li.active > ul{display:block !important;}
.side-menu .side-menu-items .dropdown-list > li > ul{display:none;}
.side-menu-icons a{color:#cfe0f2 !important;text-decoration:none;}
.side-menu-icons li.active > a > div{background:#fff;color:#0c447c;}
.side-menu-icons li.active > a > span{color:#fff;}
.side-menu-icons > ul{list-style:none;padding:0;overflow-y:auto;}
.side-menu-icons a > div{display:grid;place-items:center;}
.side-menu-items{background:#fff;border-right:1px solid var(--nxt-line);}
.side-menu-items ul{list-style:none;padding:0;margin:0;}
.side-menu-items a{text-decoration:none;}
.side-menu-items .form-control{width:100%;box-sizing:border-box;outline:none;font-family:inherit;}
.side-menu i{font-style:normal;}
.d-flex{display:flex;} .align-items-center{align-items:center;} .ml-auto{margin-left:auto;}
.btn-edit-menu{background:transparent;border:0;cursor:pointer;}
.navigation-divider-module-name{display:flex;align-items:center;}
"""

def page(css, list_html=None, tabs=True, header_text="HOME", rtl=False, fonts=True):
    if list_html is None: list_html = dropdown_list()
    f=('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
       'family=Inter:wght@400;500;600;700&display=swap">') if fonts else ''
    body_cls = ' class="frappe-rtl" dir="rtl"' if rtl else ''
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8">{f}<style>{css}{SHIM}</style>'
            f'</head><body{body_cls}>{sidebar(list_html,tabs,header_text)}</body></html>')
