import subprocess, pathlib
P = pathlib.Path(__file__).resolve().parents[2] / 'nextora_theme/public/scss'
tokens = open('navfull.scss').read().split('$imp: !important;')[0] + '$imp: !important;\n'
src = tokens
src += (P/'partials/_side-menu.scss').read_text()
src += (P/'partials/_nextora-ui.scss').read_text()
src += (P/'partials/_nextora-sidebar.scss').read_text()
pathlib.Path('sidefull.scss').write_text(src)
r=subprocess.run(['sass','--quiet','--no-source-map','sidefull.scss','sidefull.css'],
                 capture_output=True,text=True)
print("sass rc",r.returncode, r.stderr[:800])
print("bytes", pathlib.Path('sidefull.css').stat().st_size)

# also compile WITHOUT the fix, to show the before state
src_before = tokens + (P/'partials/_side-menu.scss').read_text() + (P/'partials/_nextora-ui.scss').read_text()
pathlib.Path('sidebefore.scss').write_text(src_before)
r=subprocess.run(['sass','--quiet','--no-source-map','sidebefore.scss','sidebefore.css'],
                 capture_output=True,text=True)
print("before rc",r.returncode)
