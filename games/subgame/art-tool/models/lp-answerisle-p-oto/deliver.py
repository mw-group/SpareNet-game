cam=camera()
def plain():
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='BOTH'
    for i,a in enumerate([0,60,120,180,90]):
        aim(cam,a,5,(0,0,.79),1.72,720,720)
        render('tmp/clay%d.png'%i)
if 'clay' in args:plain()
else:
    sc.display.shading.color_type='TEXTURE'
    for i,a in enumerate([0,56,180,90,145,-35]):
        aim(cam,a,5 if i<5 else 34,(0,0,.79),1.77,800,800)
        render('tmp/show%d.png'%i)
    if 'export' in args or not {'pose','test','see'}.intersection(args):
        script('pack')
        script('sheet')
    else:script('motion')
