sourcepart('show',None,"if 'test' in args:")
sourcepart('show','def fitpose','stress=')
def stand():
    ds={k:np.eye(4) for k in allbones}
    def bend(k,ang,axis,parent):
        p=GL@home[k]
        A=GL@np.array(Matrix.Rotation(radians(ang),3,axis))@GL.T
        M=np.eye(4);M[:3,:3]=A;M[:3,3]=p-A@p
        ds[k]=ds[parent]@M
    for k,s in sides.items():
        bend('arm'+k,33*s,'Y','chest')
        bend('fore'+k,7*s,'Y','arm'+k)
        bend('hand'+k,-2*s,'Y','fore'+k)
        p=GL@home['hand'+k];A=GL@np.array(Matrix.Rotation(radians(-51*s),3,Vector(home['grip'+k]-home['hand'+k])))@GL.T
        M=np.eye(4);M[:3,:3]=A;M[:3,3]=p-A@p;ds['hand'+k]=ds['hand'+k]@M
        bend('leg'+k,-3.6*s,'Y','hips')
        bend('shin'+k,1.7*s,'Y','leg'+k)
        bend('foot'+k,1.9*s,'Y','shin'+k)
        bend('toe'+k,-8*s,'Z','foot'+k)
    return ds
for o in old.values():
    o.make()
    o.obj.data.uv_layers[0].data.foreach_set('uv',(o.uv/1024).astype('f').ravel())
    o.obj.hide_render=True
material(old.values(),'Washi','tmp/original.jpg')
whole=list(models.values())+list(old.values())
def pose(n='stand',t=0,active=None):
    ds=stand() if n=='stand' else ({name:np.eye(4) for name in allbones} if n=='bind' else coords(n,t))
    for m in whole:
        m.obj.hide_render=m not in (active if active!=None else models.values())
        if m.obj.hide_render:continue
        p=deformed(m,ds)@MIR*.001
        m.obj.data.vertices.foreach_set('co',p.astype('f').ravel())
        m.obj.data.update()
    bpy.context.view_layer.update()
stress=[('ready',13),('run',6.5),('roll',12),('heavy',22),('climb',9),('sit-down',40)]
pose()
if 'test' in args:
    a=sheet(1600,1340)
    for i,ang in enumerate([0,90,180,-42]):
        paste(a,render(400,784,ang,3,1.96),i*400,0)
    for i,ang in enumerate([0,65,175]):paste(a,render(530,556,ang,6,.547,(0,0,1.56)),i*530,784)
    output(a,'tmp/test.png')
if 'motion' in args:
    a=sheet(1600,1920)
    for j,(name,t) in enumerate(stress):
        pose(name,t)
        for i,ang in enumerate([0,90,180,270]):
            paste(a,fitpose(400,320,ang,5,1.09),i*400,j*320)
    output(a,'tmp/motion.png')
if 'mix' in args:
    a=sheet(1600,1680)
    for j,name in enumerate(models):
        pose(active=[(models if name==k else old)[k] for k in models])
        for i,ang in enumerate([0,90,180,-42]):
            paste(a,render(400,420,ang,4,1.97),i*400,j*420)
    output(a,'tmp/mix.png')
if 'sheet' in args or not args:run('sheet.py')
if 'auditview' in args:
    A=sheet(1600,1900)
    for j,(name,t) in enumerate([('ready',10),('run',0),('run',10),('run',14),('roll',4),('roll',10),('heavy',22),('heavy',26),('sit-down',21),('sit-down',37)]):
        pose(name,t)
        for h,k in enumerate([0,180,-118,80]):
            paste(A,fitpose(400,190,k,14,1.055),400*h,j*190)
    output(A,'tmp/auditview.png')
