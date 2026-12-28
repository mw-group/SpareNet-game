shots=snapshots([('idle',29,0,-.91,0),('walk',4,8,.42,0)]+[('walk' if i%2 else 'attack',i+2,13,1.4+i*.96,0) for i in range(10)])
for i in range(12):
    for o in shots[2*i:2*i+2]:
        X=[-.755,-.045,.42,.67,.855,1.04,.34,.52,.70,.88,1.06,1.25][i]
        Z=[0,0,0,0,0,0,.47,.47,.47,.47,.47,.47][i]
        s=[1,.52,.27,.20,.175,.162,.135,.135,.135,.135,.135,.135][i]
        o.scale=(s,s,s)
        o.location=(X,0,Z)
sc.render.engine='BLENDER_WORKBENCH'
cam_render('distance.png',[],[],1400,920,2.82,.839,.04)
