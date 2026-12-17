from playwright.sync_api import sync_playwright
import nav_dom, pathlib, json

css = pathlib.Path('navfull.css').read_text()

def measure(page):
    return page.evaluate("""() => {
      const r = s => { const e=document.querySelector(s); if(!e) return null;
        const b=e.getBoundingClientRect();
        return {t:+b.top.toFixed(1),l:+b.left.toFixed(1),w:+b.width.toFixed(1),
                h:+b.height.toFixed(1),cy:+(b.top+b.height/2).toFixed(1)}; };
      const many = s => [...document.querySelectorAll(s)].map(e=>{
        const b=e.getBoundingClientRect();
        return {cls:e.parentElement.className.split(' ').filter(c=>c&&c!=='nav-item'&&c!=='dropdown').join('.'),
                cy:+(b.top+b.height/2).toFixed(1), h:+b.height.toFixed(1), w:+b.width.toFixed(1),
                l:+b.left.toFixed(1),
                border:getComputedStyle(e).borderTopWidth,
                bg:getComputedStyle(e).backgroundColor};
      });
      return {
        navbar: r('.nx-navbar'),
        left:   r('.nx-nav-left'),
        right:  r('.nx-nav-right'),
        search: r('.nx-nav-search'),
        controls: many('.nx-nav-right > ul > li > a, .nx-nav-right > ul > li > button'),
        placeholder_clipped: (()=>{ const i=document.querySelector('#navbar-search');
          return i.scrollWidth > i.clientWidth + 1; })(),
        doc_scroll_x: document.documentElement.scrollWidth > window.innerWidth,
      };
    }""")

with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1920, 1600, 1440, 1280, 1100, 1024, 900):
        pg = b.new_page(viewport={'width':w,'height':400})
        pg.set_content(nav_dom.page(css), wait_until='load')
        pg.wait_for_timeout(700)
        m = measure(pg)
        print(f"\n{'='*62}\nVIEWPORT {w}px\n{'='*62}")
        print(f"  navbar  h={m['navbar']['h']}")
        for k in ('left','right','search'):
            v=m[k]; print(f"  {k:<8} top={v['t']:>6}  left={v['l']:>7}  w={v['w']:>6}  h={v['h']:>5}")
        print("  -- icon controls (centre-y must all match) --")
        for c in m['controls']:
            print(f"     {c['cls']:<28} cy={c['cy']:>5}  h={c['h']:>5}  w={c['w']:>6}  border={c['border']:<5} bg={c['bg']}")
        cys=[c['cy'] for c in m['controls']]
        print(f"  centre-y spread : {max(cys)-min(cys):.1f}px   {'PASS' if max(cys)-min(cys)<0.6 else 'FAIL'}")
        navcy = m['navbar']['h']/2
        wrapped = abs((m['search']['t']+m['search']['h']/2) - navcy) > 3
        print(f"  search on the bar's centre line : {'FAIL' if wrapped else 'PASS'}")
        print(f"  search inside navbar       : {'PASS' if m['search']['t']>=0 and m['search']['t']+m['search']['h']<=m['navbar']['h']+1 else 'FAIL'}")
        print(f"  placeholder clipped        : {'FAIL' if m['placeholder_clipped'] else 'PASS'}")
        print(f"  horizontal page scroll     : {'FAIL' if m['doc_scroll_x'] else 'PASS'}")
        if w==1600:
            pg.screenshot(path='shot_after.png', clip={'x':0,'y':0,'width':1600,'height':62})
        pg.close()
    b.close()
