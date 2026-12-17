import subprocess, pathlib, json
P = pathlib.Path(__file__).resolve().parents[2] / 'nextora_theme/public/scss'

# tokens + the three partials that touch the navbar, in real import order
tokens = """
:root{--nxt-navy-900:#0c447c;--nxt-navy-700:#185fa5;--nxt-navy-500:#378add;
--nxt-navy-300:#85b7eb;--nxt-navy-200:#b5d4f4;--nxt-navy-050:#e6f1fb;
--nxt-ink:#16222e;--nxt-ink-2:#44566b;--nxt-ink-3:#7e8fa1;
--nxt-line:#e3e9ef;--nxt-line-soft:#eef2f6;--nxt-surface:#fff;
--nxt-surface-2:#f7f9fb;--nxt-canvas:#f4f7fa;
--nxt-sh-1:0 1px 2px rgba(16,34,51,.05),0 1px 3px rgba(16,34,51,.04);
--nxt-sh-2:0 4px 12px rgba(16,34,51,.07),0 12px 28px rgba(16,34,51,.07);
--nxt-r-sm:6px;--nxt-r:9px;--nxt-r-lg:13px;--nxt-rail:3px;
--nxt-ease:cubic-bezier(.2,0,0,1);--nxt-fast:.15s;--nxt-slow:.24s;--primary:#185fa5;
--nxt-font-ui:"Inter",sans-serif;--nxt-font-mono:"JetBrains Mono",monospace;
--nxt-fs-micro:11px;--nxt-fs-sm:12px;--nxt-fs-base:13.5px;
--nxt-tracking-caps:.055em;--nxt-env-h:22px;
--nxt-st-warn-fg:#96620d;--nxt-st-warn-bg:#fbf1de;}
$imp: !important;
"""

src = tokens
# the ORIGINAL header partial (floats) comes first, exactly as in the real bundle
src += (P/'partials/_header.scss').read_text()
src += (P/'partials/_nextora-erp.scss').read_text()
src += (P/'partials/_nextora-navbar.scss').read_text()

pathlib.Path('navfull.scss').write_text(src)
r = subprocess.run(['sass','--quiet','--no-source-map','navfull.scss','navfull.css'],
                   capture_output=True, text=True)
print("sass rc", r.returncode, r.stderr[:600])
print("css bytes", pathlib.Path('navfull.css').stat().st_size)
