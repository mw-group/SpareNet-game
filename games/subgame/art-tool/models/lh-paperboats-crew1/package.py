import glb
glb.write(mesh,ob,rig)
glb.audit()
if 'write' not in args:
    exec(open('sheet.py').read())
