# Pack the tailored patterns into a single mip-safe JPEG, then paint in rest space.
import mathutils
runpart('islands.py')
def pack(scale,mode):
    free=[(0,0,1024,1024)]
    result={}
    for k in sorted(tiles,key=lambda n:-[max(tiles[n]),np.prod(tiles[n]),sum(tiles[n])][mode]):
        w,h=[int(v*scale)+10 for v in tiles[k]]
        fits=[]
        for x,y,X,Y in free:
            for a,b,r in [(w,h,0),(h,w,1)]:
                dx=X-x-a;dy=Y-y-b
                if min(dx,dy)>=0:fits.append((min(dx,dy),max(dx,dy),x,y,a,b,r))
        if not fits:return None
        _,_,u,v,a,b,r=min(fits);U=u+a;H=v+b
        result[k]=(u+5,v+5,w-10,h-10,r)
        cut=[]
        for x,y,X,Y in free:
            if x>=U or y>=H or X<=u or Y<=v:cut.append((x,y,X,Y));continue
            if u>x:cut.append((x,y,u,Y))
            if U<X:cut.append((U,y,X,Y))
            if v>y:cut.append((x,y,X,v))
            if H<Y:cut.append((x,H,X,Y))
        free=[t for t in set(cut) if not any(t!=c and t[0]>=c[0] and t[1]>=c[1] and t[2]<=c[2] and t[3]<=c[3] for c in cut)]
    return result
for scale in range(125,90,-1):
    packed=pack(scale/100,0) or pack(scale/100,1) or pack(scale/100,2)
    if packed:break
print('pack',scale, 'coverage',sum(p[2]*p[3] for p in packed.values())/1024**2)
tex=me.uv_layers.new(name="UVMap")
meshtris=defaultdict(list)
me.calc_loop_triangles()
for j,p in enumerate(me.polygons):
    X,Y,w,h,r=packed[tag[j]]
    for l in p.loop_indices:
        u,v=UV[j][F[j].index(me.loops[l].vertex_index)]
        a,b=(v*h,u*w) if r else (u*w,v*h)
        tex.data[l].uv=((X+a)/1024,(Y+b)/1024)
for tr in me.loop_triangles:
    j=tr.polygon_index
    meshtris[tag[j]].append((list(tr.vertices),[UV[j][F[j].index(v)] for v in tr.vertices],lights[j]))
verts=np.asarray(V,dtype=float)
norms=np.array([list(v.normal) for v in me.vertices])
ao=np.ones(len(V))
if 'fast' not in sys.argv:
    tree=mathutils.bvhtree.BVHTree.FromPolygons(V,F)
    for index,(pos,n) in enumerate(zip(V,norms)):
        nn=Vector(n); src=Vector(pos)+nn*1.9
        tangent=nn.orthogonal().normalized();cross=nn.cross(tangent)
        for k in range(36):
            a=k*2.39996;t=(k+.5)/36
            v=nn*sqrt(1-t)+(tangent*cos(a)+cross*sin(a))*sqrt(t)
            dist=tree.ray_cast(src,v,155)[3]
            if dist!=None:ao[index]-=(1-dist/155)**1.22/36
attrs=np.column_stack((verts,norms,ao))
img=bpy.data.images.load(os.path.abspath('portrait.png'));img.colorspace_settings.name='Non-Color'
portrait=np.empty(img.size[1]*img.size[0]*4,np.float32)
img.pixels.foreach_get(portrait);portrait=portrait.reshape(img.size[1],img.size[0],4)[::-1,:,:3]*255
canvas=np.full((1024,1024,4),.105,dtype=np.float32);canvas[:,:,3]=1
def clip(t):return np.clip(t,0.,1.)
def smoothstep(t):
    a=clip(t);return a*a*(3-2*a)
def g(t):return np.exp(-np.square(t))
def stripe(t,wd):return abs(t)<wd
def colorize(a,b,t):return a+(np.asarray(b)-a)*np.asarray(t)[...,None]
def paint(mask,col,amt=1):
    global rgb
    rgb=colorize(rgb,col,np.multiply(mask,amt))
ink=np.array([31,29,43]);white=np.array([240,230,213]);teal=np.array([73,248,255]);pink=np.array([255,39,146])
for key,(ox,oy,Wd,Ht,rotated) in packed.items():
    ss=1 if 'fast' in sys.argv else 2
    w,h=Wd*ss,Ht*ss
    buf=np.zeros((h,w,8),np.float32)
    for indices,coord,em in meshtris[key]:
        p=np.array(coord)*[w,h]-.5
        A,B,C=p
        d=B-A;e=C-A
        det=d[0]*e[1]-d[1]*e[0]
        if abs(det)<1e-7:continue
        x0,y0=np.maximum(np.ceil(p.min(axis=0)).astype(int),0)
        x1,y1=np.minimum(np.floor(p.max(axis=0)).astype(int)+1,[w,h])
        yy,xx=np.ogrid[y0:y1,x0:x1]
        b=((xx-A[0])*e[1]-(yy-A[1])*e[0])/det
        c=((yy-A[1])*d[0]-(xx-A[0])*d[1])/det
        ok=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1.000001)
        a1,a2,a3=attrs[indices]
        buf[y0:y1,x0:x1,:7][ok]=a1+(a2-a1)*b[ok,None]+(a3-a1)*c[ok,None]
        buf[y0:y1,x0:x1,7][ok]=em
    valid=(buf[:,:,2]!=0)|(buf[:,:,4]!=0)|(buf[:,:,6]!=0)
    I,J=valid.nonzero(); u=(J+.5)/w;v=(I+.5)/h
    corner,span=bounds[key]
    u=u*span[0]+corner[0];v=v*span[1]+corner[1]
    key=key.partition('@')[0]
    x,y,z,nx,ny,nz,occ,em=buf[valid].T
    l=np.maximum(.01,np.sqrt(nx**2+ny**2+nz**2))
    nx=nx/l;ny=ny/l;nz=nz/l
    s=1 if key.endswith('L') else -1
    X=x*s
    angle=(u-.5)*2*pi
    diffuse=clip(nz*.74-ny*.62+.15*nx)
    rimP=clip(-nx)**3.6;rimB=clip(nx)**3.6
    shade=.79+.26*diffuse+.115*nz+.045*(diffuse>.54)
    light=teal
    rgb=np.array([190,111,81.])
    if key=='face':
        # registration follows the forehead, eyes, mouth and chin
        ix=np.interp(z,[1490,1521,1547,1594,1616,1651],[5.25,5.58,5.36,5.5,5.44,5.52])
        # avoid carrying cheek rim into the jaw in profile
        safe=np.interp(z,[1490,1506,1522,1540,1550,1575,1590,1615,1634,1651],[55,145,253,302,317,347,361,376,345,283])
        fx=627+np.clip(x*ix,-safe,safe)
        fy=np.interp(z,[1490,1499,1511,1521,1530,1540,1547,1554,1566,1578,1594,1605,1616,1634,1651],[1174,1125,1010,944,891,848,813,776,719,650,578,520,454,335,218])
        col=portrait[fy.astype(int),fx.astype(int)]
        facemix=smoothstep((-y-38)/33)*smoothstep((76-abs(x))/13)*smoothstep((safe+49-abs(x*ix))/52)
        facemix*=smoothstep((abs(y)+z-1547)/32)
        rgb=colorize(np.array([171.,97,68]),col,facemix)
        paint(g((z-1571)/14)*g((abs(x)-57)/12),[231,132,102],.2)
        shade=.989+.045*(-ny)-.04*(1-abs(nz))
        occ=.60+.4*occ
        edge=smoothstep((z-1543)/89)
        hairmask=(abs(angle)>(1.52-.61*edge))&(z>1522+10*np.sin(angle*4))
        hairmask|=z>1661-11*g((x+14)/8)-.0065*x*x+1.2*np.sin(x*.45)
        paint(hairmask,[24,22,35])
        paint((z>1638)&(x>-35)&(x<26)&(y<-80)&~hairmask,[75,34,27],.35*clip((z-1638)/16))
        rimP*=.32;rimB*=.29
    elif key in ('ear','jaw'):
        rgb=np.array([199,120,86])
        if key=='ear':paint(g((v-.54)/.24),[111,51,41],.85)
        if key=="jaw":
            rgb=np.array([177.,98,69])
            shade=.85+.13*v
            paint((v<.23)&(z<1507),ink)
    elif key=='moon':light=pink
    elif key in ('crown','part') or key.startswith('lock'):
        k=int(key[4:]) if key.startswith('lock') else -1
        rgb=np.array([20.,19,32])
        t=(v-.07)/.86
        if k>=0:
            wave=np.sin(12*pi*u+k*5+v*4)*.02
            line=(u+.04*np.sin(v*4+k)*np.sin(pi*u)+.04*v)%1
            gloss=g((v-.42-.12*np.sin(6.28*line+k))/.115)
            streak=(.15+.85*abs(np.sin(2*pi*line))**2)*(.72+.2*np.cos(20*pi*line)+.09*np.cos(36*pi*line+v))
            rgb=rgb+np.array([41,53,86])*(streak*(.38+.87*gloss))[:,None]
            paint((np.sin(28*pi*line+v)>.80)*g((v-.39)/.18),[125,139,179],.27)
            paint((np.cos(12*pi*line)>.93)*np.sin(pi*v),[7,7,18],.5)
            blue=clip((t+wave-[.85,.73,.38,.28,.57,1,.97,.83,.59,.52,.64,1][k])/.45)
            rgb=colorize(rgb,colorize(np.array([0.,110,151]),[18,239,255],clip(blue+streak-.37)),blue)
        else:
            paint(g((z-1701)/16)*(.45+.4*np.cos(angle*13)),[66,73,107],.64)
            paint((z<1661-11*g((x+14)/8)-.0065*x*x+1.2*np.sin(x*.45))&(y<-76),[170,92,68])
        shade=.9+.27*diffuse
    elif key=='core':
        a=abs(angle)*12/pi
        rgb=np.array([35.,32,45])
        # knit, high-neck compression top
        rgb=rgb+np.array([16,16,18])*g((z-1325)/54)[:,None]
        paint(g((z-1250+6*abs(a))/10),[11,10,18],.46)
        paint((v<.2),[72,67,83])
        paint((v<.2)*stripe(a-.78-1.6*v,.045),[23,22,32],.63)
        paint((v<.2)*stripe(a-.87-1.6*v,.021),[175,164,176],.37)
        paint((v<.19)&(a<.042),ink,.59)
        belt=(v>=.19)&(v<.294)
        paint(belt,[38,34,49]);paint(belt&stripe(v-.238,.028),[61,56,69])
        paint(belt&(abs((a+.2)%2.43-.5)<.135),ink)
        paint(belt&(abs((a+.2)%2.43-.39)<.027),[134,128,142])
        light=colorize(pink,np.array([255.,157,205]),stripe((u-.5)*24-.55+.24*np.cos(v*68),.14))
        jacket=(v>.505)&(a>=2)
        paint(jacket,white);paint(jacket&(v<.56),[79,62,73])
        panel=(((a-4.6)+(v-.80)*6>.0)&(a<8.65+np.maximum(0,v-.81)*3.5))|((v<.81)&(a>5.3-1.6*g((v-.786)/.04))&(a<8.65+2.9*g((v-.765)/.028)))
        paint(jacket&panel,[42,39,54])
        paint(jacket&(a<3),[121,110,109])
        paint(jacket&stripe(a-2.90,.065),[44,36,48])
        paint(jacket&stripe(a-3.13,.034),[255,255,247])
        paint(jacket&stripe(v-.604,.004),[64,51,57],.67)
        paint(jacket&stripe(v-.611,.003),[255,252,234])
        paint(jacket&(v>.64)&(v<.98)&stripe(a-4.07+v,.026),[122,100,95],.6)
        paint(jacket&stripe(a-3.06,.06)&(v% .022<.011),[73,62,70])
        # Faceted yoke and angled darts at the jacket hem
        paint(jacket&(a>8.6)&(v>.675)&(v<.82)&(v<.691+(12-a)*.035),[55,51,65])
        paint(jacket&(a>8.7)&(v>.81)&(v<.922),[255,241,217],clip((a-8.7)/5))
        paint(jacket&stripe(v-.719-.061*abs(a-11.9),.003)&(a>=9),[74,64,71],.52)
        paint(jacket&(a>=3.39)&(a<4.32)&stripe(v-.628-(a-3.39)*.05,.006),ink)
        paint(jacket&stripe(v-.632-(a-3.39)*.05,.002)&(a>3.4)&(a<4.25),[243,234,229])
        paint(jacket&stripe(a-3.62,.1)&stripe(v-.574,.012),ink)
        paint((a<2)&(v>.29)&(v<.6)&stripe(v-.43+.018*a,.002),[113,103,116],.65)
        paint((v<.185)&(a>8)&stripe(v-.175+.025*(12-a),.007),[34,30,43],.73)
        paint((v>.07)&(v<.13)&(a>7.9)&(a<10.6)&stripe(v-.103-.013*(a-9),.012),ink,.9)
    elif key=='collar':
        a=abs(angle)*12/pi
        rgb=ink
        paint((v<.665)&(a>=2),white)
        paint((v<.665)&(a>=2)&(a<3),[54,47,59])
        paint((v>.44)&(v<.666)&(a>=2),[129,120,128])
        paint((v>.444)&(v<.48)&(a>=2),[53,154,173])
        paint(stripe(v-.885,.009),[12,11,19],.8)
    elif key.startswith('sleeve'):
        a=u*16-8.5
        rgb=white.astype(float)
        paint((v<(.18+.048*np.cos(1.55*a)-.011*abs(a)))|((v<.215)&(abs(a)>5)),[40,38,53])
        paint(stripe(v-.209-.035*np.cos(1.55*a),.003),ink,.65)
        paint((v<.706)&stripe(a,.73),[44,49,63])
        paint((v<.706)&stripe(a,.53),[41,212,235])
        paint((v>.32)&(v<.5)&(a<-2)&(a>-4),[48,46,59])
        paint((v>.33)&(v<.487)&stripe(a+3.8,.055),white,.73)
        paint((v>.36)&(v<.38)&stripe(a+3,.59),[127,125,145])
        paint((v>.736),[37,34,47]);paint((v>.756)&(v<.819),[64,57,72],.7)
        paint((v>.76)&(v<.817)&(u*63%1<.33),ink,.63)
        # Narrow shadow / bright return on rolled nylon folds
        for p,centre,dir in [(.714,1.1,1),(.646,-2.3,-1),(.581,3.6,-1),(.516,-1.9,1),(.392,2.4,-1),(.309,-2.4,1)]:
            ds=a-centre
            b=v-p-.028*ds*dir
            taper=clip(1-abs(ds)/2.42)
            foldmask=(abs(a)>.79)&(v<.72)&(v>.247)
            paint(foldmask*g((b+.017)/(.003+.019*taper))*taper,[98,79,83],.61)
            paint(foldmask*g((b-.016)/(.004+.012*taper))*taper,[255,249,230],.92)
        if s<0:
            paint(v>.842,[211,129,91])
            paint(v>.95,ink)
            paint(stripe(v-.973,.008),[91,82,97])
        else:
            spec=.75+.19*np.cos(6*angle)+.16*np.cos(3*angle)
            metal=np.array([227.,222,228])[None,:]*spec[:,None]+40*g((a+2.25)/.38)[:,None]
            paint((v>.839),metal)
            for path in [.866+.023*np.cos(2*angle),.927+.029*np.cos(angle),.956+.012*np.cos(2*angle)]:
                paint(stripe(v-path,.0037),ink)
                paint(stripe(v-path-.006,.003),[255,253,244])
            paint(v>.981,ink)
            paint((v>.982)&(v<.995),[183,167,178])
    elif key.startswith('palm') or key.startswith('digits'):
        rgb=np.array([219.,133,94])
        if key.startswith('palm'):
            if s<0:
                rgb=ink
                light=pink
                paint(stripe(v-.73+u,.067),pink)
                paint(stripe(v-.89+u,.018),[199,169,178])
                paint(stripe(v-.147,.022),[103,93,107])
        else:
            if s<0:paint(v<.32,ink)
            paint((v>.65)&(v<.81)&stripe((u%.212)-.038,.024),[243,177,151])
            paint(stripe(v-.42,.016),[155,82,72],.26)
    elif key.startswith('cargo'):
        a=u*18-5
        rgb=np.array([74.,70,88])
        rgb=rgb+np.array([12,12,15])*(np.cos(a*1.77+np.sin(v*11))*g((v-.65)/.45))[:,None]
        paint(stripe(a+.8-.7*v,.053),ink,.8)
        paint(stripe(a+.69-.7*v,.022),[137,130,145],.78)
        paint(stripe(a-6.8,.053),ink,.85)
        paint(stripe(a-3.5,.6),[28,27,43])
        paint((v>.58)&(v<.63)&(a>1.7)&(a<6.2),[21,17,34],.79)
        pocket=(v>=.608)&(v<.844)&(a>=1)&(a<=7)
        paint(pocket,[52,49,68])
        paint(pocket&stripe(a-4,2),[82,78,97])
        paint(pocket&stripe(a-2.1+(v-.658)*2,.053),ink)
        paint(pocket&((a<2)|(a>=6)),[175,14,91])
        paint(pocket&stripe(a-1.76,.15),[244,31,126])
        paint(pocket&(v<.659),[37,33,52])
        paint(pocket&stripe(v-.759,.024),[31,26,41],.86)
        paint(pocket&(v>.765),[71,66,86])
        paint(pocket&stripe(v-.771,.0036),[150,131,146])
        paint(pocket&stripe(v-.78,.0021),ink)
        paint((v>.85)&(a>1.2)&(a<5)&stripe(v-.947+.02*(a-2),.01),ink)
        paint(v<.085,ink)
        paint((v>.021)&(v<.052),[55,51,69])
        paint(stripe(v-.025,.003),[111,106,125])
        # Large tapering pleats and compression folds
        for p,centre,direction,width,wide in [
            (.193,1.8,1,.035,3.1),(.235,.4,-1,.039,2.9),(.3,2.5,1,.025,3.4),
            (.398,.08,-1,.038,2.56),(.49,-1.2,1,.025,2.7),(.55,2.4,-1,.026,2.4),
            (.193,8.8,-1,.031,3.4),(.346,8,1,.04,3.7),(.449,9.5,-1,.03,3.4),
            (.557,8.9,1,.03,2.5),(.85,-.6,1,.028,1.9),(.94,1.8,-1,.021,1.8)]:
            ds=a-centre+.23*np.sin(v*46)
            b=(v-p)+direction*.028*ds+.005*abs(ds)+.008*np.sin(a*1.45+v*53)
            tap=clip(1-abs(ds)/wide)
            ok=~pocket&(v>.088)&(abs(a-3.5)>.53)
            paint(ok*tap*g((b+.007)/(.003+width*tap)),[19,16,32],.59)
            paint(ok*tap*g((b-.013)/(.002+width*.65*tap)),[133,127,146],.39)
        paint((a>1.28)&(a<6.47)&stripe(v-.788,.002),[153,144,158],.75)
        paint(pocket&stripe(v-.794,.004)&(a%.28<.125),ink,.38)
        paint(pocket&stripe(a-3.96,.48)&(v>.748)&(v<.84),ink,.82)
        paint(pocket&stripe(a-3.96,.29)&stripe(v-.774,.009),[164,148,159])
        paint(pocket&stripe(a-3.96,.16)&stripe(v-.774,.005),ink)
        paint((v>.613)&(v<.759)&(a>1.34)&(a<2.2-(v-.613)*3.5),[209,18,103])
        paint((v>.63)&(v<.759)&stripe(a-1.4,.042),[250,72,155])
        light=colorize(teal,pink,v<.076)
    elif key.startswith('shoe'):
        a=abs(u*18-6);a=np.minimum(a,18-a)
        b=v*13
        rgb=white.astype(float)
        paint(b<3.28,ink);paint(stripe(b-3.7,.073),[164,154,154])
        paint((b>4)&(b<5)&(a>3)&(a<8),[49,44,60])
        paint((b>5)&(a>2)&(a<6.4+.67*np.cos(v*12)),ink)
        paint((b>5)&(b<7.2)&(a<4.6),white)
        paint((b>6)&(a<2.5)&(b<8+.26*a),ink)
        paint((b>6.32)&(a<1.88)&(b<10.9),white)
        paint((b>7.2)&(a<1.4)&(b<11),[46,39,52])
        for m in range(4):
            paint((a<1.62)&stripe(b-7.49-.71*m-.19*a*(-1)**m,.13),[229,217,201])
        paint((a<2.2)&(a>1.68)&(b>7.3)&(b<10.6),ink)
        paint((b>8.84+.41*a)&(b<10.34+.28*a)&(a>2.3),white)
        paint((a>2.2)&(a<5.8)&(b>5.6)&(b<9.8)&stripe(b-6.2-.64*(a-2.2),.41),white)
        paint((a>3)&(a<7)&(b>5)&stripe(b-6.04,.12),[103,99,117])
        paint((b>3)&(b<4.3)&(a%1.45<.19),ink,.49)
        paint((b<1.1)&(a%1.17<.24),[113,104,126],.68)
        paint((b>11.35),ink)
        paint((b>11.8)&stripe(a%1-.5,.2),[52,47,61])
        paint((b>6.1)&(a>=6.95)&(a<8.3),ink)
    else:rgb=ink
    # baked light and chromatic bounce
    rgb=rgb*shade[:,None]*(.49+.51*occ[:,None])
    rgb=rgb+(rimP[:,None]*[68,6,43]+rimB[:,None]*[0,44,58])*(.36+.64*occ[:,None])
    rgb+=np.random.default_rng(73).normal(0,1.9,(len(u),1))
    paint(em,light)
    arr=np.zeros((h,w,3),np.float32);arr[valid]=clip(rgb/255)
    # dilate subpixel seams first, then extrude a 5 texel guard around each chart
    for _ in range(6):
        if valid.all():break
        for axis,offset in ((0,1),(1,1),(0,-1),(1,-1)):
            ok=np.roll(valid,offset,axis)&~valid
            arr[ok]=np.roll(arr,offset,axis)[ok];valid|=ok
    arr=arr.reshape(Ht,ss,Wd,ss,3).mean(axis=(1,3))
    if rotated:arr=arr.transpose(1,0,2)
    arr=np.pad(arr,((5,5),(5,5),(0,0)),mode='edge')
    canvas[oy-5:oy-5+len(arr),ox-5:ox-5+arr.shape[1],:3]=arr
im=bpy.data.images.new('atlas',1024,1024,alpha=False)
im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(canvas.ravel());im.update()
im.filepath_raw=os.path.abspath('atlas.jpg');im.file_format='JPEG';im.save(quality=100)
texture=bpy.data.images.load(os.path.abspath('atlas.jpg'))
for name in ['body','light_shine']:
    mt=bpy.data.materials.new(name);me.materials.append(mt);mt.use_nodes=True
    nt=mt.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    emit=nt.nodes.new('ShaderNodeEmission');texnode=nt.nodes.new('ShaderNodeTexImage')
    texnode.image=texture;nt.nodes.active=texnode
    nt.links.new(texnode.outputs[0],emit.inputs[0]);nt.links.new(emit.outputs[0],out.inputs[0])
for j,p in enumerate(me.polygons):p.material_index=lights[j]
