from playwright.sync_api import sync_playwright
import side_dom, pathlib, sys

JS = """() => {
  const q=s=>{const e=document.querySelector(s); if(!e||!e.getClientRects().length) return null;
    const b=e.getBoundingClientRect(); return {t:+b.top.toFixed(1),b:+b.bottom.toFixed(1),
      l:+b.left.toFixed(1),r:+b.right.toFixed(1),h:+b.height.toFixed(1),w:+b.width.toFixed(1)};};
  const tabs=q('.side-menu-tabs'), search=q('.side-menu-search'), hdr=q('.navigation-divider');
  const list=q('.side-menu-items > ul.dropdown-list')||q('.side-menu-items > ul.links-list')
           ||q('.side-menu-items > ul.shortcuts-list');
  const panel=q('.side-menu-items');
  // rail tiles must be identical height and evenly pitched
  const tiles=[...document.querySelectorAll('.side-menu-icons > ul > li')].map(e=>{
    const b=e.getBoundingClientRect(); return {t:b.top,h:b.height};});
  const heights=[...new Set(tiles.map(t=>+t.h.toFixed(1)))];
  const pitches=tiles.slice(1).map((t,i)=>+(t.t-tiles[i].t).toFixed(1));
  const uniqPitch=[...new Set(pitches)];
  // label clipping
  const clipped=[...document.querySelectorAll('.side-menu-icons > ul > li > a > span')]
    .filter(e=>e.scrollHeight > e.clientHeight+1).map(e=>e.textContent);
  const railW=q('.side-menu-icons'), items=q('.side-menu-items');
  return {
    gap_tabs_to_list: list && tabs ? +(list.t - tabs.b).toFixed(1) : null,
    list_overlaps_tabs: !!(list && tabs && list.t < tabs.b - 0.5),
    list_bottom_inside: !!(list && panel && list.b <= panel.b + 1),
    list_scrolls: (()=>{const e=document.querySelector('.side-menu-items > ul[class*="-list"]');
       return e? getComputedStyle(e).overflowY : null;})(),
    tile_heights: heights, tile_pitches: uniqPitch, clipped_labels: clipped,
    rail_panel_gap: railW && items ? +(items.l - railW.r).toFixed(1) : null,
    header_h: hdr && hdr.h, search_h: search && search.h, tabs_h: tabs && tabs.h,
  };
}"""

CASES = [
  ("dropdown list (Menu tab)",  dict(list_html=side_dom.dropdown_list())),
  ("links list",                dict(list_html=side_dom.links_list())),
  ("shortcuts list",            dict(list_html=side_dom.shortcuts_list())),
  ("no tabs",                   dict(list_html=side_dom.links_list(), tabs=False)),
  ("long module name (i18n)",   dict(list_html=side_dom.dropdown_list(),
                                     header_text="VERWALTUNGSEINSTELLUNGEN")),
  ("RTL",                       dict(list_html=side_dom.dropdown_list(), rtl=True)),
]

css = pathlib.Path(sys.argv[1]).read_text()
label = sys.argv[2]
print(f"\n{'='*66}\n{label}\n{'='*66}")
fails=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,kw in CASES:
        pg=b.new_page(viewport={'width':1440,'height':760})
        pg.set_content(side_dom.page(css,**kw), wait_until='load'); pg.wait_for_timeout(500)
        m=pg.evaluate(JS)
        problems=[]
        if m['list_overlaps_tabs']: problems.append("list OVERLAPS tabs")
        g=m['gap_tabs_to_list']
        if g is not None and g > 24: problems.append(f"dead gap under tabs {g}px")
        if not m['list_bottom_inside']: problems.append("list overflows panel")
        if len(m['tile_heights'])>1: problems.append(f"rail tiles differ {m['tile_heights']}")
        if len(m['tile_pitches'])>1: problems.append(f"rail pitch uneven {m['tile_pitches']}")
        if m['clipped_labels']: problems.append(f"clipped {m['clipped_labels']}")
        # -2..0 is the rail's 1px right border tucking under the panel edge,
        # which is invisible against the dark/light colour change. A positive
        # gap would be a real hole between the two columns.
        if m['rail_panel_gap'] is not None and not (-2 <= m['rail_panel_gap'] <= 0):
            problems.append(f"rail/panel gap {m['rail_panel_gap']}")
        status = "FAIL" if problems else "pass"
        if problems: fails+=1
        print(f"  [{status}] {name:<26} gap={str(g):>7}  tileH={m['tile_heights']}  "
              f"pitch={m['tile_pitches']}  scroll={m['list_scrolls']}")
        for pr in problems: print(f"          -> {pr}")
        pg.close()
    b.close()
print(f"\n  {label}: {fails} failing case(s) of {len(CASES)}")

# --- contrast guard: no text may sit on a background it can't be read on ---
# The open group header was white-on-white because _side-menu.scss set
# `color:#fff` for .active and _nextora-ui.scss later reset the background
# but not the colour.
CJS = """() => {
  const lum = c => { const m=c.match(/[\\d.]+/g).map(Number);
    const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4);};
    return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2]); };
  const bgOf = el => { let e=el;
    while(e){ const c=getComputedStyle(e).backgroundColor;
      if(c && !/rgba\\(0, 0, 0, 0\\)|transparent/.test(c)) return c; e=e.parentElement; }
    return 'rgb(255,255,255)'; };
  const out=[];
  document.querySelectorAll('.side-menu a, .side-menu span, .side-menu .navigation-divider')
    .forEach(e=>{ if(!e.getClientRects().length) return;
      // only elements that render their OWN text; a wrapper's colour is
      // not what the user sees if the words live in a child span
      const own=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).length;
      if(!own) return;
      const fg=getComputedStyle(e).color, bg=bgOf(e);
      const L1=lum(fg), L2=lum(bg);
      const ratio=(Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
      if(ratio < 2.0) out.push({t:e.textContent.trim().slice(0,24), fg, bg, r:+ratio.toFixed(2)});
    });
  return out;
}"""
with sync_playwright() as p:
    b=p.chromium.launch(); bad=0
    for name,kw in CASES:
        pg=b.new_page(viewport={'width':1440,'height':760})
        pg.set_content(side_dom.page(css,**kw), wait_until='load'); pg.wait_for_timeout(450)
        low=pg.evaluate(CJS)
        if low:
            bad+=1
            for x in low[:4]: print(f"  UNREADABLE [{name}] '{x['t']}' ratio={x['r']} fg={x['fg']} bg={x['bg']}")
        pg.close()
    print(f"  contrast guard: {'PASS' if not bad else 'FAIL'} ({len(CASES)} cases)")
    b.close()
