exec(Path('finish_uv.py').read_text())
def build():
    if 'pipes' in args or 'parts' not in args:piping();duct()
    if 'rotors' in args or 'parts' not in args:turbine();pump()
    if 'fit' in args or 'parts' not in args:tank();reel()
    if 'electric' in args or 'parts' not in args:switchgear();desk()
    if 'lift' in args or 'parts' not in args:crane()
high_stage='draft' not in args and 'fast' not in args
if high_stage:
    build()
    exec(Path('high.py').read_text())
    bake_masters()
    high_stage=False
build()
exec(Path('audit.py').read_text())
exec(Path("inspect_density.py").read_text())
exec(Path('proof.py').read_text())
if 'reference' in args:exec(Path('verify_tangents.py').read_text())
if 'draft' in args:
    for i,m in enumerate(assets):grid([m],'new-'+m,740,540,[(30,19),(-136,20)])
else:
    exec(Path('deliver.py').read_text())
if 'inspect' in args:
    for i,group in enumerate([list(limits)[:5],list(limits)[5:]]):
        grid(group,'study'+str(i),360,245,[(0,0),(90,0),(180,0),(-90,0),(58,44)])
    exec(Path('gamescan.py').read_text())
cd.type='ORTHO'
cam.rotation_euler=(0,0,0)
if 'draft' not in args and 'quick' not in args:exec(Path('lettering.py').read_text())
