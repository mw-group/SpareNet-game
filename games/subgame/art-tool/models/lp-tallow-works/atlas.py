"""Bake common trim sheet from the four painted material boards.
Tile coordinates in this file and in the modelling helpers run bottom to top.
"""
import bpy, numpy as np, os
slots={}
def bake():
    canvas=np.zeros((1024,1024,3),np.float32)
    sources={}
    for name in ['foundry','joinery','bands','tallow']:
        im=bpy.data.images.load(os.path.abspath(name+'.png'))
        rgba=np.empty(np.prod(im.size)*4,'f')
        im.pixels.foreach_get(rgba)
        sources[name]=rgba.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
        bpy.data.images.remove(im)
    def tile(x,y,w,h,key,source,box,light=1,paint=None):
        pad=5
        l,t,r,b=box
        ww,hh=w-2*pad,h-2*pad
        u,v=np.meshgrid(np.linspace(0,1,ww),np.linspace(0,1,hh))
        # area sample; the atlas is painted and shaded in display space
        col=np.zeros(u.shape+(3,))
        for i in range(5):
            for j in range(5):
                xx=(l+(r-l)*(u+(i-2)/5/ww)).round().astype(int)
                yy=(t+(b-t)*(v+(j-2)/5/hh)).round().astype(int)
                col+=sources[source][yy.clip(0,1253),xx.clip(0,1253)]
        col*=np.array(light)/25
        if paint:col=paint(col,u,v)
        col=np.minimum(255,np.maximum(2,col))
        canvas[y:y+h,x:x+w,:]=np.pad(col,[(pad,pad),(pad,pad),(0,0)],'edge')
        slots[key]=(x+pad+.5,y+pad+.5,ww-1,hh-1)
    def fog(z):return np.expand_dims(z,-1)
    def glow(z,r,s):return np.exp(-((z-r)/s)**2)
    def cast(col,u,v):
        # top and bottom ambient occlusion, softly pooled cool and reflected warmth
        return col*.66*fog(.90+.32*np.sin(v*3.14)) + fog(.47+.53*np.sin(v*3.14))*[19,23,31]+fog(glow(u,.92,.09))*[14,6,1]
    def castlight(col,u,v,hot):
        # shared cylindrical coordinates around the firing door and around the gauge
        edge=np.minimum(1,8*np.minimum(u,1-u))
        c=cast(col,u,v)*fog(edge)+[43,48,64]*fog(1-edge)
        r=np.sqrt(((u-.515)*1.27)**2+((v-.52)*( .83 if hot else .64))**2)
        bloom=glow(r,.30,.142) if hot else glow(r,.25,.057)
        c+=fog(bloom*edge)*([47,16,3] if hot else [12,6,1])
        penumbra=glow(r,.283,.07) if hot else glow(r,.196,.056)
        c*=fog(1-.62*penumbra*(.7+.31*np.sin(np.pi*u)))
        c*=fog(1-.37*glow(v,0,.107)-.18*glow(v,1,.079))
        c+=fog((1-.67*v)*glow(u,.125,.03))*[8,7,6]
        return c
    def drench(col,u,v):
        c=planks(col,u,v)
        # Soft cast shadows and scalloped, raised pools over the outside plank
        for x,y,r in [(.197,1-v,.178),(.81,v,.168)]:
            w=(u-x)/r
            z=y/.238
            def distance(t):
                return np.sqrt(w*w+(z+t)**2)+.055*np.sin(10*w+1.3*z)+.062*np.sin(17*w-z)+.03*np.cos(25*z+2*w)
            d=distance(0)
            m=np.clip(14*(1-d),0,1)
            c*=fog(1-.56*glow(d,1.015,.11))
            wax=sources['tallow'][(78+461*z).astype(int)%620,630+(300+256*w).astype(int)%610]
            p=wax*[.71,.63,.61]+[72,94,82]-fog(glow(d,.949,.081))*[33,60,52]
            p+=fog(glow(d,.82,.076)*(1+.45*np.cos(w*18)))*[28,42,47]
            c=c*fog(1-m)+p*fog(m)
        return c
    def barrel(col,u,v):
        return (col*.55+[27,30,42])*fog((.72+.37*np.sin(v*3.14))*(.62+.60*glow(u,.35,.27)+.38*glow(u,.96,.08)))+fog(glow(u,.06,.04))*[50,31,15]
    def wax(col,u,v):
        return col*[.95,.85,.75]+[17,37,45]+fog(glow(v,.1,.15))*[10,15,22]
    def dip(col,u,v):
        result=(col*.23+[183,133,80])*fog(.75+.19*np.sin(np.pi*u)+.1*np.cos(np.pi*v))
        return result+fog(glow(u,.37,.22))*[33,32,21]+fog(glow(u,.33,.085)*(glow(v,.33,.27)+glow(v,.83,.088)))*[89,111,117]+fog(glow(v,.96,.06))*[39,30,13]
    def metal(col,u,v):
        return (col*.54+[86,90,93])*fog(.68+.68*glow(u,.29,.16)+.22*glow(u,.86,.08))+fog(glow(u,.2,.04))*[50,40,22]
    def screw(col,u,v):
        helix=(v*5-u)%1
        lighting=.82-.54*glow(helix,.68,.19)+.36*glow(helix,.235,.095)
        return metal(col,u,v)*fog(lighting)+fog(glow(helix,.28,.066))*[38,31,14]
    def books(col,u,v):
        return col*fog(.76+.23*np.sin(np.pi*v)**.4)+fog(glow(v,.035,.024))*[19,14,8]
    def pipe(col,u,v):
        return (col*.49+[91,36,20])*fog(.65+.64*glow(u,.29,.15)+.24*glow(u,.86,.1))+fog(glow(u,.22,.055))*[65,71,42]
    def blue(col,u,v):
        return col*.64+[13,16,23]
    def planks(col,u,v):
        return (col*.87+[10,9,7])*fog(.83+.27*np.sin(np.pi*v)**.5)+fog(glow(v,.975,.012))*[35,24,11]
    def recess(col,u,v):
        return col*[.34,.34,.37]*fog(.25+.72*np.sin(np.pi*u)**.44*np.sin(np.pi*v)**.35)+[16,10,14]
    def tank(col,u,v):
        q=(col*.54+[26,25,33])*fog((.75+.47*v)*(.68+.32*np.sin(u*np.pi)**.5))
        for s in [0,.5,1]:
            w=u-s
            stripe=(abs(w)<.038)
            data=sources['bands'][(700-1550*w).astype(int).clip(638,755),(181+v*214).astype(int)]
            q[stripe]=data[stripe]*.72+[18,21,28]
            q+=fog(glow(abs(w),.034,.005))*[51,42,33]
        q*=fog(1-.45*glow(v,0,.14)-.27*glow(v,1,.1))
        q+=fog(glow(v,0,.20))*[31,14,4]
        return q
    def page(col,u,v):
        return col*.25+[162,120,76]+fog(8*np.sin(337*u)+6*np.sin(223*u)-50*(abs(u-.5)*2)**8)*[1,.84,.5]
    def glass(col,u,v):
        z=1.0*glow(u,.29,.14)+.35*glow(u,.79,.08)+.22*glow(v,.9,.09)
        return (col*.18+[15,40,36])+fog(z)*[48,105,82]+fog(glow(u,.25,.039)*glow(v,.36,.28))*[114,118,100]
    def logo(col,u,v):
        return col*[.86,.85,.83]+[9,6,9]
    F='foundry';J='joinery';B='bands';T='tallow';I=(9,23,400,393);C=(860,863,1234,1235);O=(850,420,1246,833)
    def row(y,h,items):
        x=0
        for w,key,src,box,*rest in items:
            tile(x,y,w,h,key,src,box,*rest); x+=w
        assert x==1024,x
    row(0,170,[
        (194,'iron',F,(22,63,404,394),1,cast),(174,'fire',F,(420,2,833,413)),(147,'dial',F,(839,2,1250,414)),
        (130,'hatch',F,(6,423,410,826)),(110,'gem',F,(422,420,830,830),[.92,1,1.24]),
        (136,'wheel',F,(840,420,1250,830)),(133,'fan',F,(4,840,411,1249))])
    row(170,166,[
        (135,'vent',F,(421,840,830,1248),1,blue),(194,'window',J,(4,3,414,411),[1.08,1.12,1.19]),
        (156,'car',J,(424,4,828,410),1,logo),(159,'candle',J,(5,424,413,830)),(145,'door',J,(422,423,831,831)),
        (119,'drawer',J,(839,837,1250,1251)),(116,'red',J,(843,31,1246,386),[1.22,1.35,1.28])])
    row(336,196,[
        (289,'worktop',J,O,1.1,drench),(222,'pool',T,(6,6,620,620),[1.04,1.06,1.29]),(155,'wax',T,(637,9,1240,618),1,wax),
        (122,'oak',J,O,1,planks),(118,'books0',J,(3,841,416,1250),1.11,books),(118,'books1',J,(421,840,834,1251),1.13,books)])
    row(532,180,[
        (198,'tank',F,(33,69,399,391),1,tank),(193,'halo',F,(61,52,392,401),1,lambda c,u,v:castlight(c,u,v,True)),(171,'shroud',F,(27,77,409,392),1,lambda c,u,v:castlight(c,u,v,False)),
        (142,'drum',F,(46,73,393,390),1,barrel),(134,'back',J,O,1,recess),(82,'glass',F,I,1,glass),(104,'pages',J,(838,440,1249,482),1,page)])
    for j,(n,y0,y1,light) in enumerate([('stud',3,148,1.1),('gold',161,307,1.07),('shell',316,470,1.09),('steel',474,615,1.09),
                         ('rivet',630,765,1.18),('scroll',784,933,1.09),('wood',944,1085,1.1),('carve',1093,1249,1.05)]):
        tile((j%2)*512,712+56*(j//2),512,56,n,B,(8,y0,1241,y1),light)
    row(936,88,[(148,'drop',T,(668,21,1010,620),1,dip),(186,'pipe',F,C,1,pipe),(82,'silver',F,I,1,metal),(74,'screw',F,I,1,screw),
        (201,'blue',F,(13,77,381,379),1,blue),(169,'umber',B,(12,980,1236,1075),[.58,.59,.66]),
        (164,'soot',F,I,[.35,.34,.37])])
    import json
    json.dump(slots,open('tmp/charts.json','w'))
    im=bpy.data.images.new('Chandler',1024,1024,alpha=False,float_buffer=False)
    rgba=np.ones((1024,1024,4),'f');rgba[:,:,:3]=canvas[::-1]/255
    im.pixels.foreach_set(rgba.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=97
    sc.render.image_settings.color_mode='RGB'
    im.save_render(os.path.abspath('tmp/chandler.jpg'),scene=sc)
    bpy.data.images.remove(im)
def uv(key,u,v):
    a,b,w,h=slots[key]
    u,v=min(1,max(u,0)),min(1,max(v,0))
    return ((a+w*u)/1024,1-(b+h*(1-v))/1024)
