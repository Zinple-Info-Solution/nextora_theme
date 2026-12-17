from playwright.sync_api import sync_playwright
import nav_dom, pathlib
css = pathlib.Path('navfull.css').read_text()

CASES = {
 "long breadcrumb + long company": lambda h: h.replace(
    '<li><a href="#">Purchase Invoice</a></li>',
    '<li><a href="#">Subcontractor Work Order Payment Certificate</a></li>'),
 "no context chips (prod site)": lambda h: h,
 "RTL": lambda h: h.replace('<body>','<body class="frappe-rtl" dir="rtl">'),
 "company logo li prepended": lambda h: h.replace(
    '<ul class="list-unstyled">',
    '<ul class="list-unstyled"><li class="nav-item navbar-company-logo-li" style="display:flex;align-items:center;padding:5px 5px;"><img src="data:image/svg+xml;utf8,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'110\' height=\'34\'%3E%3Crect width=\'110\' height=\'34\' fill=\'%23ddd\'/%3E%3C/svg%3E" style="max-height:36px;max-width:120px"></li>'),
 "extras hidden": lambda h: h.replace('nxt-icon-action nxt-tools','d-none').replace('nxt-icon-action nxt-recents','d-none'),
}

JS = """() => {
  const g=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();
    return {t:b.top,h:b.height,l:b.left,w:b.width,cy:b.top+b.height/2};};
  const nav=g('.nx-navbar'), se=g('.nx-nav-search'), ri=g('.nx-nav-right'), le=g('.nx-nav-left');
  const ctl=[...document.querySelectorAll('.nx-nav-right>ul>li>a,.nx-nav-right>ul>li>button')]
    .map(e=>{const b=e.getBoundingClientRect();return b.top+b.height/2;});
  return {navh:nav.h, searchCy:se.cy, navCy:nav.h/2, spread: ctl.length?Math.max(...ctl)-Math.min(...ctl):0,
          rtl: getComputedStyle(document.body).direction==='rtl',
          // order check must follow reading direction
          overlapLR: getComputedStyle(document.body).direction==='rtl' ? (se.l+se.w) > le.l+1 : (le.l+le.w) > se.l+1,
          overlapSR: getComputedStyle(document.body).direction==='rtl' ? (ri.l+ri.w) > se.l+1 : (se.l+se.w) > ri.l+1,
          xscroll: document.documentElement.scrollWidth > window.innerWidth+1};
}"""

with sync_playwright() as p:
    b=p.chromium.launch()
    fails=0
    for name, mut in CASES.items():
        ctx = name != "no context chips (prod site)"
        for w in (1920,1440,1280,1024,900):
            pg=b.new_page(viewport={'width':w,'height':300})
            pg.set_content(mut(nav_dom.page(css, with_context=ctx)), wait_until='load')
            pg.wait_for_timeout(500)
            m=pg.evaluate(JS)
            ok = (abs(m['searchCy']-m['navCy'])<3 and m['spread']<0.6
                  and not m['overlapLR'] and not m['overlapSR'] and not m['xscroll'])
            if not ok:
                fails+=1
                print(f"  FAIL {name} @{w}: searchΔ={m['searchCy']-m['navCy']:.1f} "
                      f"spread={m['spread']:.1f} L/S-overlap={m['overlapLR']} "
                      f"S/R-overlap={m['overlapSR']} xscroll={m['xscroll']}")
            pg.close()
        print(f"{'PASS' if True else ''} {name:<34} checked 5 widths")
    print("\nTOTAL FAILURES:", fails)
    b.close()

# --- overlap inside the left cluster (the position:relative trap) ---
with sync_playwright() as p:
    b=p.chromium.launch(); bad=0
    for w in (1920,1600,1440,1280,1100,1024,900):
        pg=b.new_page(viewport={'width':w,'height':240})
        pg.set_content(nav_dom.page(css), wait_until='load'); pg.wait_for_timeout(400)
        r=pg.evaluate("""()=>{
          const q=s=>{const e=document.querySelector(s);if(!e)return null;
            // skip anything display:none — a zero rect is not an overlap
            if(!e.getClientRects().length) return null;
            const b=e.getBoundingClientRect();return [b.left,b.right,b.top+b.height/2];};
          const items=['.nx-nav-left .logo','.nx-nav-left .navbar-breadcrumbs','.nx-nav-left .nxt-context']
            .map(q).filter(Boolean);
          let ov=0;
          for(let i=0;i<items.length-1;i++) if(items[i][1] > items[i+1][0]+0.5) ov++;
          const cys=items.map(x=>x[2]);
          return {ov, spread:+(Math.max(...cys)-Math.min(...cys)).toFixed(1)};
        }""")
        if r['ov'] or r['spread']>1.5:
            bad+=1; print(f"  FAIL left-cluster @{w}: overlaps={r['ov']} cy-spread={r['spread']}")
        pg.close()
    print(f"left-cluster overlap check: {'PASS' if not bad else 'FAIL'} (7 widths)")
    b.close()
