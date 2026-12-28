"""UV layout and colour bake for Teo. Texel layout is in bottom-up image coordinates."""
import geo as g,numpy as np,math
from numpy import sin,cos,sqrt,abs,exp,pi
N=1024
rect={
 'face':(6,6,540,275), 'nape':(558,6,460,275),
 'fringe':(6,293,440,168),'mane':(458,293,560,168),
 'coat':(6,473,504,244),
 'legL':(6,729,246,289),'legR':(264,729,246,289),
 'armL':(522,473,242,153),'armR':(776,473,242,153),
 'ear-1':(522,638,183,60),'ear1':(717,638,183,60),'nose':(912,638,106,60),
 'sprout0':(522,710,104,82),'sprout1':(638,710,104,82),'sprout2':(754,710,104,82),
 'sole1':(870,710,68,100),'sole-1':(950,710,68,100),
 'handarmL':(522,804,123,51),'handarmR':(657,804,123,51),'thumbarmL':(792,804,66,51),'thumbarmR':(870,822,66,51),
 'whorl':(522,867,328,14),'neck':(522,893,222,12),
 'knot':(756,893,94,53),'tie0':(862,885,72,77),'tie1':(946,885,72,77)}
for j in range(8):
 rect['arm'+('L' if j<4 else 'R')+'digit'+str(j%4)]=(522+(j%4)*58,917+j//4*56,46,44)
def atlas():
    alluv=[]
    for face,c,uv in zip(g.F,g.C,g.UV):
        x,y,w,h=rect['face' if c.startswith('temple') else c]
        if c.startswith('sole'):
            p=np.array([g.V[t] for t in face])
            alluv.append(np.stack([x+w*(.5+(p[:,0]-math.copysign(131,p[0,0]))/230),y+h*(.5+(p[:,1]+50)/320)],1))
            continue
        u,v=np.array(uv).T
        if c=='face' or c.startswith('temple'):
            a=np.interp(u,[-14,-10,-6,0,6,10,14],[0,42,122,270,418,498,540])
            b=np.interp(v,np.arange(12),[0,14,43,76,109,132,152,173,199,226,247,275])
        elif c=='nape':a=w*(u-14)/20;b=np.interp(v,np.arange(12),[0,17,46,80,113,147,178,202,222,241,258,275])
        elif c=='fringe' or c=='mane':
            a=(u+10)*w/20 if c=='fringe' else (u-10)*w/28
            b=np.interp(v,np.arange(11,21),[0,12,30,47,68,90,112,134,153,168])
        elif c=='coat':
            a=(u+10)*w/20
            b=np.interp(v,np.arange(18),[0,10,17,29,34,44,52,79,121,157,179,195,204,215,224,231,238,244])
        elif c.startswith('leg'):
            a=u*w/14
            b=np.interp(v,np.arange(18),[0,27,50,69,78,85,106,114,124,136,146,155,181,212,240,248,278,289])
        elif c in ('armL','armR'):
            a=u*w/12;b=np.interp(v,np.arange(11),[0,29,48,77,97,111,118,125,139,145,153])
        else:
            a=u*w/{'nose':8,'ear':16,'sprout':10,'handarm':12,'thumbarm':8,'arm':6,'knot':10,'tie':8,'neck':20,'whorl':48}[next(key for key in ('nose','ear','sprout','handarm','thumbarm','arm','knot','tie','neck','whorl') if c.startswith(key))]
            b=v*h/(6 if c.startswith('sprout') else 1 if c in ['neck','whorl'] else 3 if c.startswith('hand') or c=='nose' else 5 if c.startswith('tie') else 4)
        alluv.append(np.stack((x+a,y+b),axis=1))
    # Each patch reserves its whole bounding rectangle. The two temple
    # sections are part of the same continuous UV island as the face.
    for name,(x,y,w,h) in rect.items():
        for other,(a,b,l,d) in rect.items():
            if name==other:continue
            assert max(a-x-w,b-y-h,x-a-l,y-b-d)>=8,(name,other)
    return alluv
def ambient(mesh):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons],all_triangles=True)
    n=224
    sphere=[]
    for i in range(n):
        z=(i+.5)*2/n-1;a=i*2.39996323
        sphere.append(Vector((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z)))
    oc=[]
    for v in mesh.vertices:
        pos=v.co+v.normal*.001
        occ=0
        for d in sphere:
            f=d.dot(v.normal)
            if f<=0:continue
            t=tree.ray_cast(pos,d,.36)[3]
            if t:occ+=f*(1-t/.36)**1.4
        oc.append(min(1,occ*4/n))
    return np.array(oc)
def assign(mesh,ix,layout):
    uv=mesh.uv_layers.new(name='Paint')
    arr=[]
    for p,i in zip(mesh.polygons,ix):
        arr.extend(layout[i][g.F[i].index(t)] for t in p.vertices)
    uv.data.foreach_set('uv',np.array(arr,dtype=np.float32).ravel()/N)
    return np.array(arr).reshape(-1,3,2)
def bake(mesh,ix,tex,factor=1):
    size=N*factor
    buf=np.zeros((size,size,9),np.float32)
    surf=np.zeros((size,size),np.int16)
    ids={'':0}
    attributes=np.stack([np.array(g.V).T[0],np.array(g.V).T[1],np.array(g.V).T[2],*np.array([v.normal[:] for v in mesh.vertices]).T,ambient(mesh)],axis=1)
    over=0
    for i,f,xy in zip(ix,mesh.polygons,tex*factor):
        verts=f.vertices[:]
        c=g.C[i]
        if c.startswith('temple'):c='face'
        if c not in ids:ids[c]=len(ids)
        q=np.column_stack([np.array([g.UV[i][g.F[i].index(t)] for t in verts]),attributes[list(verts)]])
        left,bottom=np.floor(xy.min(0)).astype(int);right,top=np.ceil(xy.max(0)).astype(int)
        j,k=np.mgrid[bottom:top,left:right].reshape(2,-1)
        diff=np.stack([k+.500031-left,j+.500013-bottom],1)+[left,bottom]-xy[0]
        ab=diff@np.linalg.inv(xy[1:]-xy[0])
        bc=np.column_stack([1-ab.sum(1),ab])
        take=bc.min(1)>=-1.e-10
        k=k[take];j=j[take]
        over+=np.count_nonzero(surf[j,k])
        buf[j,k]=bc[take]@q;surf[j,k]=ids[c]
    assert over==0
    print('UV coverage',np.mean(surf>0),'overlap',over)
    img=np.zeros((size,size,3),np.float32)
    for name,k in ids.items():
        if k==0:continue
        use=surf==k
        img[use]=paint(name,*buf[use].T)
    texmask=surf>0
    # Extend the nearest paint into the gutters before mipmaps are built.
    for _ in range(7*factor):
        done=texmask.copy()
        for ax in (0,1):
            for a in (-1,1):
                fill=np.roll(texmask,a,ax)&~done
                img[fill]=img[np.roll(fill,-a,ax)]
                done|=fill
        texmask=done
    img[~texmask]=[185,105,53]
    if factor>1:img=img.reshape(N,factor,N,factor,3).mean(axis=(1,3))
    return np.clip(img,0,255)/255
def sat(x):
    return np.clip(x,0.,1.)
def smooth(x):
    t=sat(x);return t*t*(3-2*t)
def step(x,a=1):
    return smooth(x/(a*2)+.5)
def line(x,width,blur=1.2):
    return step(width-abs(x),blur)
def ga(x):
    return exp(-x*x)
def rgb(c):
    if isinstance(c,str):return np.array([int(c[i:i+2],16) for i in (0,2,4)],np.float32)
    return np.asarray(c,dtype=np.float32)
def mix(a,b,f):
    a=rgb(a);b=rgb(b)
    return a+(b-a)*np.expand_dims(sat(f),-1)
def val(f,t=(1,1,1)):
    return np.expand_dims(f,-1)*rgb(t)
def dist(x,y,a,b,c,d):
    t=sat(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2))
    return np.hypot(x-a-t*(c-a),y-b-t*(d-b))
def grain(a,b):
    return (.41*sin(a*.47+sin(b*.13))+.25*cos(a*.19+b*.27+sin(a*.21))+.2*sin(a*1.1+cos(b*.6))+.14*sin(a*1.92-b*.63))
def paint(c,u,v,x,y,z,nx,ny,nz,ao):
    norm=sqrt(nx**2+ny**2+nz**2)
    nx/=norm;ny/=norm;nz/=norm
    ax=abs(x)
    # diffuse light, warm sky, bounce, occlusion
    lit=.78*nz-.25*nx-.31*ny
    light=val(lit,(15,22,17))+val(-ao,(50,55,39))
    noise=grain(x+.39*y,z)+.5*grain(y+z,x)
    def circle(x,y,r,blur=1.2):return step(r-np.hypot(x,y),blur)
    def oval(x,y,w,h,blur=1.3):return step((1-np.hypot(x/w,y/h))*min(w,h),blur)
    if c in ('face','nose','neck') or c.startswith('ear'):
        base=mix('ed9671','ffcf9e',.86+.17*lit-ao*.6)+val(lit,(6,15,10))-val(ao,(29,37,30))
        if c=='face':
            # cheeks, a little peach at the temples and cast shadow from fringe
            m=abs(u)
            base+=val(ga((x+56)/170)*ga((z-1180)/180),(8,9,7))
            base+=val(-ga((v-11)/.82),(27,52,38))
            base+=val(-ga((m-10)/1.6)*ga((z-1120)/94),(6,24,14))
            xx=ax-191;yy=z-1075
            base=mix(base,'ff8768',.52*ga(xx/71)*ga(yy/60))
            base=mix(base,'ff7755',oval(xx,yy,49,44,9)*.66)
            for i in (-1,0,1):
                base+=val(ga((xx-i*11+yy*.48)/2.8)*ga((yy+5)/12),(7,17,16))
            base=mix(base,'ffdeaf',circle(xx+18,yy-12,3)*.88+circle(xx+9,yy-16,2)*.58)
            base+=val(-ga(x/31)*ga((z-1114)/9),(21,53,31))
            base=mix(base,'ffb57b',.58*ga(x/44)*ga((z-1140)/43))
            for a,b,d in [(42,1145,3.6),(55,1129,3.3),(75,1147,3.8),(98,1121,3.1),(112,1134,2.8),(136,1112,3.2),(83,1107,2.2),(66,1160,2.5)]:
                base=mix(base,'b44b23',.62*circle(ax-a,z-b+np.sign(x)*cos(a)*3,d))
            # raised, tapered brows
            ex=ax-117
            by=z-(1307-12*(ex/57)**2+4*cos(ex/27)+np.sign(x)*3)
            bwidth=11.7-ex*.09
            brow=step((1-(abs(ex+5)/55)**4-(by/np.maximum(bwidth,3.5))**2)*7,1.8)
            base+=val(-ga((by+7)/13)*ga(ex/51),(24,39,32))
            base=mix(base,mix('743119','b25020',sat((by+10)/19)) +val(2*sin(by*1.1+cos(ex/14))),brow)
            # sclera and the top lid, tipped up at the outer corner
            ey=z-1190-.055*ex
            w=58
            r=np.hypot(ex/w,ey/74)
            base+=val(-ga((r-1)/.16)*sat(.68+ey/100),(22,44,35))
            scl=oval(ex,ey,w,74)
            base=mix(base,mix('fff7dc','e0b697',smooth((ey-15)/55)),scl)
            ix=ex+8
            iy=ey+9
            ir=np.hypot(ix/41,iy/64)
            iris=mix('302039','7962a2',smooth((-iy+18)/78))
            iris+=val(ga((ir-.70)/.18)*sat(-iy/37),(31,21,19))
            iris+=val(ga((ir-.74)/.14)*sat(-iy/50)*sin(np.arctan2(iy,ix)*27)*6)
            iris=mix(iris,'23192f',smooth((ir-.83)/.12))
            iris=mix(iris,mix('1f1629','382340',sat(-iy/54)),oval(ix,iy-6,28,45))
            iris=mix(iris,'574668',.68*ga((iy-25)/13)*ga(ix/27))
            base=mix(base,iris,step((1-ir)*42)*scl)
            glx=ix*np.sign(x)
            base=mix(base,'fffdeb',oval(glx+14,iy-31,9.4,11.8)+circle(glx-17,iy+24,4.5)*.91)
            base=mix(base,'ffcd95',circle(glx+8,iy+44,2.7)*.84)
            lash=step((1.06-r)*55,1.45)*step((r-.917)*54,1.25)*smooth((ey+16)/54)
            lash+=line(dist(ex,ey,52,18,64,30),2.7)*.83
            base=mix(base,'391d21',lash)
            # smile
            mx=x-2;my=z-1055-1.8*sin(x/40)
            top=5+7*(mx/58)**2
            low=-43+50*(mx/60)**2
            d=np.maximum.reduce([my-top,low-my,abs(mx)-59])
            base+=val(-ga((d+1)/9),(7,31,20))
            base+=val(ga((my+52)/4)*ga(mx/26),(18,21,14))
            mouth=mix('65232a','ad402e',sat(-my/44))
            mouth=mix(mouth,mix('f07056','ff9c7a',ga((my+30)/14)),oval(mx+2,my+42,45,24))
            mouth=mix('6b2925',mouth,step(-d-3,1.4))
            base=mix(base,mouth,step(-d,1.7)+circle(ax-58,my-9,4.6))
        if c=='nose':
            base+=val(ga((x+56)/170)*ga((z-1180)/180),(8,9,7))
            base+=val(-ga(x/31)*ga((z-1114)/9),(21,53,31))
            base=mix(base,'ffb57b',.58*ga(x/44)*ga((z-1140)/43))
            base=mix(base,mix('ec7140','ffa866',sat((z-1121)/36)),step((1-np.hypot(x/31,(z-1137)/23))*25,4)*.91)
            base+=val(-ga(x/25)*ga((z-1113)/6),(17,37,28))
            base+=val(ga((x+8)/7)*ga((z-1146)/3.5),(21,45,53))
            base=mix(base,'cd603d',.63*oval(ax-14,z-1130,3,2.5))
        if c.startswith('ear'):
            r=np.hypot((ax-344+.15*(z-1135))/25,(z-1138)/39)
            base+=val(-ga((ax-324)/32),(7,24,15))
            base=mix(base,mix('c65736','ff9b65',sat(.4+(z-1120)/-58+(ax-355)/57)),step((1-r)*26,3.8)*step(-y-51,6))
            base+=val(ga((ax-345)/14)*ga((z-1117)/20)*step(-y-46),(31,48,26))
            base+=val(ga((r-1.25)/.11)*step(-y-49),(14,20,15))
            # Hair wraps around the back of the ear and into the sideburn.
            ea=(1-np.hypot((y+32)/73,(z-1130)/76))*68+sat((v-.6)/1.4)*39
            ea=np.maximum(ea,(v-.81)*40)
            ea-=ga(v/.58)*15
            ea+=8*ga((v-1)/.41)
            ea=np.minimum(ea,(v-.54)*58)
            bark=grain(y,z)*9+13*sin(.145*y+.3*sin(z*.08))+8*sin(.53*y+cos(z*.09))
            side=rgb('ac4215')+val(bark-ao*22,(1,.64,.25))+val(-ga((ea+5)/15),(46,30,8))
            base+=val(-ga((ea-3)/8),(15,33,20))
            base=mix(side,base,step(ea,4))
        if c=='neck':base-=val(1,(33,53,41))
        # sculpted sideburns
        if c!='face':return base+val(noise*2)
        skin=base
    if c in ('fringe','mane','nape','face','whorl') or c.startswith('sprout'):
        # Strands flow with the surface. Broad locks carry a travelling
        # highlight with finer broken strokes of honey and burnt sienna.
        if c=='fringe':
            a=abs(u)
            path=v-14.8+.27*sin((a-.72)*.85)+.13*cos(a*1.45)
            f=path+.12*sin(a*.83+v*1.48)+.087*a-.46*ga((a-9)/1.6)
            stroke=f*44
            along=a*28
            peak=ga((a-3.85-.29*path)/1.14)+.78*ga((a-8.2+.19*path)/.85)
            glow=.41+.27*ga((path-1)/2.55)+.16*peak+.08*ga((v-18)/3)
            glow-=.36*ga((v-11)/1.6)+.25*ga(a/.74)
            glow+=.09*ga((v-13.5)/.36)-.13*ga((v-13)/.19)
            glow-=.107*ga((path-2.75)/.33)*ga((a-6)/3.1)
            glow-=.17*ga((a-10)/.47)
        elif c=='mane' or c=='nape':
            l=(u-10)/4
            if c=='nape':
                flow=l+.072*sin(v*.64+l*3.14)+.048*sin(v*.8+l*5)
                flow+=.245*ga((v-3)/3)*sin(3.1415*l)+.07*sin(l*6.28)*ga((v-3)/2.5)
                peak=.7*ga((v-5-.65*sin(u))/1.35)
                glow=.40+.25*peak-.17*ga((v-10)/2)-.16*ga((v-1)/2)
            else:
                t=(v-11)/9
                flow=l+.123*sin(5.2*t+l*3.07)+.043*sin(9*t+l*3.2)+.04*sin(l*6.28+v)
                peak=.62*ga((v-16.3-.42*sin(2*u))/1.1)+.31*ga((v-14.2)/.46)
                glow=.49+.31*t+.19*peak-.29*ga((v-11)/2.3)-.24*ga((v-20)/1.21)
            phase=np.mod(flow+.5,1.)-.5
            glow+=.073*cos(phase*2*pi+pi)-.177*ga(phase/.083)-.064*ga((phase+.115)/.12)
            stroke=flow*137
            along=v*23
        elif c=='face':
            flow=abs(u)+.29*sin((v-4)*1.4)
            stroke=flow*29
            along=v*26
            peak=ga((v-7)/.8)
            glow=.4+.22*peak-.22*ga((v-10)/1)-.14*ga((v-5)/1.1)
        elif c.startswith('sprout'):
            stroke=16*u+3*sin(u+v)
            along=v*22
            peak=ga((v-3.3)/.6)
            glow=.47+.34*sat(v/3)+.18*peak-.27*ga(v/1.8)
        else:
            glow=.45+0*u;stroke=u*11;along=v*12;peak=0
        t=stroke+1.8*sin(stroke*.13+along*.05)+1.05*cos(along*.08)
        fleck=(sin(t*.44+sin(along*.018))+.65*cos(t*.81)+.38*sin(t*1.75)+.18*cos(t*2.69))
        tips=sin(t*.28+cos(along*.044))
        bright=.085*sat((fleck-.65)*1.3)*(.56+.44*cos(.09*along+stroke*.1))
        fleck*=.47+.39*cos(stroke*.031+sin(along*.02))+.32*sin(along*.087+stroke*.21)
        fleck+=.82*sin(stroke*1.17+sin(stroke*.9)+cos(along*.11))+.7*cos(stroke*.19+cos(along*.07))
        if c=='fringe':
            glow+=.07*ga((a-4.15+path*.24)/.63)-.09*ga((a-6.9+.5*path)/.84)
            glow-=.18*ga((v-20)/1.23)
            glow-=.115*ga((path-.9+sin(a*.42))/.25)*ga((a-5)/3.4)
            glow-=.14*ga((v-15.6)/1.3)*ga(a/1.6)
        glo=glow+.025*fleck+.022*tips+bright+.064*lit-.21*ao
        hair=mix('752817','df5416',glo*1.9)
        hair=mix(hair,'ffb231',sat((glo-.39)*1.62))
        hair+=val((glo-.5)*19+.9*noise)
        hair+=val(peak*sat(fleck-.38),(10,25,33))
        if c=='fringe':
            # Narrow, broken highlights on the arched ridges
            flash=ga((a-3.62+.27*path)/.52)*ga((path-1.8)/1.35)+.78*ga((a-8.18)/.43)*ga(path/1.42)
            hair+=val(flash*(.57+.34*sin(stroke*.28)+.26*sin(stroke*.6)),(21,46,56))
        hair+=val(-ao,(23,10,5))
        if c=='face':
            edge=8.32-.09*(v-6)+.52*ga((v-4.6)/.8)+.28*sin((v-4.1)*1.6)
            mask=(abs(u)-edge)*33
            mask=np.minimum(mask,(v-4.37-.84*(abs(u)-9.18)**2)*28)
            mask=np.maximum(mask,(abs(u)-9.94)*30)
            mask=np.maximum(mask,np.minimum((v-8)*30,(abs(u)-9.6)*30))
            mask=np.maximum(mask,(abs(u)-13)*29)
            shade=ga((mask+2)/9)
            return mix(skin-val(shade,(42,56,40)),hair,step(mask,1.7))+val(noise*1.5)
        return hair

    if 'hand' in c or 'digit' in c or 'thumb' in c:
        h=mix('ffd09c','f6a073',.20-.31*lit+ao)
        if 'digit' in c or 'thumb' in c:
            h=mix(h,'ff9b71',.42*smooth(v/3))
            nail=oval((u-(2.8 if 'digit' in c else 2.4))*12,(v-2.38)*11,8,8,2.2)
            h=mix(h,'fff1cb',nail*.52)
            h+=val(-ga((v-1.28)/.24)*ga((u-5)/1.1),(12,21,19))
        else:
            h+=val(-ga(v/.6),(2,4,4))
            h+=val(-ga((u-1)/1.3)*ga((v-2)/.65),(15,34,16))
        return h+light*.68+val(noise)
    thread=grain(x*.6+y*.85,z*.21)*4.1+noise*2.45
    def cotton():
        a=mix('864220','f6b559',.67+.24*lit-.52*ao)
        a+=val(thread+1.8*sin(x*.85+y*.65+.07*z))
        a+=val(-ga((z-404)/56),(47,47,16))
        a+=val(-ga(ax/6.4),(43,35,16))
        a+=val(-ga((ax-10)/4),(12,13,5))
        a+=val(line(ax-11,1.28)*step(sin(z*.49)+.23),(32,32,15))
        # welt pockets across the seat
        xx=(ax-112);yy=z-359+.095*xx
        d=np.maximum(abs(xx)-54,np.maximum(yy-26,-yy-30-.32*(52-abs(xx))))
        inside=step(y-33)
        a+=val(inside*(-ga(d/5)-.82*ga((yy-23)/4)*step(-d)),(36,29,15))
        a+=val(inside*line(d+7,1.6)*step(cos((yy+.87*xx)*.4)+.48),(46,46,32))
        return a
    if c=='coat' or c in ('armL','armR'):
        body=c=='coat'
        s=abs(u)
        turn=u*pi/(10 if body else 6)
        # Sunlit, brushed wool, with a darker rib at the finished edges
        warm=.50+.16*lit-.55*ao
        if body:
            fold=s*3.36-.15*v+.4*sin(v*.89+s)
            pleat=sin(fold)+.34*sin(2*fold+1.8)+.27*cos(s*7+v*.5)
            warm+=.16*pleat*ga((v-6.6)/2.05)+.10*ga((z-570)/130)
            warm-=.22*ga((v-10.8)/.68)+.11*ga((s-4.9)/1.21)
            warm-=.36*ga((x-153)/42)*ga((z-743)/49)*step(-y)
            warm-=.15*ga((v-3)/.91)
            pleat2=z-552-21*cos((x+68)*.015)+.32*y
            warm+=.051*(ga((pleat2+21)/23)-ga(pleat2/13))*ga((s-7)/2.5)
        else:
            warm+=.067*sin(u*3+v*.63)+.076*ga((v-4.4)/.71)
            warm-=.10*ga((v-5.95)/.57)
        coat=mix('14604a','5fdc71',warm)
        coat+=val(sat(warm-.4),(57,29,-1))
        coat+=val(-ao,(12,29,27))+val(thread,(.79,1,.65))
        if body:
            band=step(5.24-v,.06)
            rib=u*2*pi*5
            seam=(v-5.24)*21
            foldz=5.70
        else:
            band=step(v-5.92,.12)
            rib=u*2*pi*2.4
            seam=(5.92-v)*15
            foldz=4.88
        cuff=mix('14533b','4cac55',.49+.34*lit-.46*ao+.10*sin(rib))
        cuff+=val(ga((seam+6)/6),(11,18,7))+val(thread*.56)
        cuff-=val((1+cos(rib-.8))**7/128,(7,15,10))
        cuff+=val(-ga((seam+15)/3),(11,23,16))
        cuff+=val(-ga(seam/4),(18,32,24))
        coat=mix(coat,cuff,band)
        coat+=val(ga((seam-2.8)/1.9),(41,46,25))
        coat-=val(ga(seam/1.6),(37,53,28))
        if body:
            # gold chainstitch following the lower edge
            st=(v-foldz)*20
            suture=step(cos(u*pi*5)+.65,.34)
            coat=mix(coat,'215334',suture*line(st+1.6,2,1.2)*.89)
            coat=mix(coat,'ffd375',suture*line(st,2.3,1)*.99)
            # two deep patch pockets with turned edges
            px=(s-2.32)*64-3
            py=z-547-5*px/60
            D=np.maximum(abs(px)-57,abs(py)-55)
            D=np.where(py<-25,np.hypot(np.maximum(abs(px)-28,0),py+25)-30,D)
            coat=mix(coat,'17452d',.38*ga((D+4)/10)+.24*ga((D-3)/3))
            pocket=mix(coat,'318946',.28)+val(ga((py-7)/38),(8,11,3))
            pocket+=val(ga((D+4)/2.75),(33,41,13))
            pocket+=val(-ga((py-33)/3.5),(11,27,12))
            coat=mix(coat,pocket,step(-D,1.5))
            st=np.where(py>29,np.minimum(abs(py-41),np.where(py<41,abs(abs(px)-47),99)),abs(D+10))
            dash=np.where(py>29,cos(px*.29),np.where(py>-25,cos((py-29)*.35),cos((np.arctan2(np.maximum(abs(px)-28,0),-py-25)*20+np.minimum(0,abs(px)-28))*.34)))
            mark=step(dash+.63,.39)*step(50-abs(px),2)
            coat=mix(coat,'194e32',mark*line(st,3.25,1.4))
            coat=mix(coat,'ffc957',mark*line(st,2.14,1.2))
            coat=mix(coat,'ffde83',circle(abs(px)-46,py-40,4.3))
            # embroidered seedling crest, echoed as a smaller mark at the nape
            back=y>0
            tx=(x-np.where(back,0,25))*np.where(back,1.55,1)
            ty=(z-np.where(back,744,672))*np.where(back,1.55,1)
            sx=abs(tx)-23
            sy=ty-9-2*np.sign(tx)
            long=sx*.71+sy*.704
            short=sy*.71-sx*.704
            glyph=abs(short)-(1-(long/31)**2)*14
            glyph=np.minimum(glyph,dist(tx,ty,0,-11,2,-30)-3.6)
            coat=mix(coat,'134832',ga((glyph-2)/4.8)*.9)
            coat=mix(coat,mix('fbc75d','fff6b4',.74+sin(long*1.13)*.23),step(-glyph,1.5))
            coat=mix(coat,'ca8536',line(short-.02*long,1.2,.86)*step(25-abs(long)))
            coat=mix(coat,'ffb640',circle(tx,ty-24,6.8))
            coat=mix(coat,'fff1a7',circle(tx+2,ty-26,2.9))
        else:
            row=step(cos(u*4*pi)+.65,.40)
            coat=mix(coat,'cced81',row*line(v-foldz,.097,.062))
            coat=mix(coat,'143e2b',.66*ga((v-7.95)/.18))
            wrist=mix('ffd09c','f6a073',.20-.31*lit+ao)+light*.68+val(noise)-val(ga((v-8.58)/.42),(9,15,12))
            coat=mix(coat,wrist,step(v-8.48,.14))
            return coat
        under=cotton()
        coat=mix(under,coat,step(v-2.42,.14))
        if np.max(v)<=11:return coat
    if c in ('tie0','tie1','coat','knot'):
        if c=='coat':
            f=v+.38*cos(u*1.885)+.44*sin(u*.9425)*sin(v)
            strength=.47+.21*sin((f-11.7)*3.4)-.15*ga((f-13.64)/.5)+.19*ga((v-12.3)/.54)
            strength-=.29*ga((v-15.98)/1.25)+.21*ga((u-2)/1.2)
            strength+=.076*ga((f-12.62)/.26)
            cloth=grain(f*44,u*3)*4
        elif c=='knot':
            strength=.56+.27*sin(u*2*pi/3+.5*v)-.14*ga(v/.85)
            cloth=grain(u*14,v*3)*4
        else:
            strength=.43+.27*sin((u+v*.21)*pi)-.25*ga(v/.98)+.12*ga((v-2)/1.15)
            strength+=.1*ga((u-5)/.26)
            cloth=grain(u*16,v*6)*4
        scarf=mix('ad2f21','ff6932',strength+.22*lit-.4*ao+.23)
        scarf+=val((strength-.47),(38,46,42))+val(cloth+noise)
        scarf-=val(ao,(29,23,19))
        if c!='coat':return scarf
        scarf+=val(ga((v-11.67)/.19),(26,51,25))-val(ga((v-11)/.33),(29,24,15))
        scarf+=val(ga((v-14.6)/.22),(16,25,11))
        scarf=mix(scarf,rgb('d5805b')+light*.5,step(v-16.61,.17))
        return mix(coat,scarf,step(v-11.01,.09))
    if c.startswith('leg'):
        a=(u-3.5)*pi/7
        # corduroy with an inset fly and crease shadow
        pant=mix('854321','f6ab4e',.67-.49*ao+.22*lit)
        pant+=val(-ga(v/1.55),(53,44,17))
        pant+=val(ga((z-254)/38),(13,13,5))
        f=(v-3.28)*41+8*cos(a*2-.42)
        pant+=val((.66+.42*sin(a+.68))*(ga((f+8)/7)-ga(f/6)),(23,18,11))
        pant+=val(thread*.92+2*sin(u*52+v*.81))
        pant+=val(-ga((u-7)/.12),(32,26,18))+val(ga((u-6.8)/.05),(29,22,14))
        pant+=val(-ga(ax/9),(42,38,23))
        pant=mix(cotton(),pant,smooth((335-z)/57))
        edge=step(v-4.31,.11)
        band=rgb('e9a252')+light+val(thread)
        band+=val(ga((v-5.23)/.13),(21,23,17))-val(ga((v-6.72)/.22),(35,39,17))
        band+=val(-ga((v-4.41)/.23),(64,59,31))
        band+=val(-ga((u-7)/.16),(35,28,19))
        band=mix(band,'ffe4a5',line(v-5.72,.054,.06)*step(cos(u*6*pi)+.57,.53)*.84)
        pant=mix(pant,band,edge)
        pant=mix(pant,rgb('feb682')+light*1.2,step(v-7.79,.15))
        # Low canvas lace-ups, raised toe piping, inset heel counter
        sx=ax-131+y*.052
        shoe=rgb('fbebd4')+light+val(thread*.66)
        shoe+=val(-ga((v-9.5)/.38),(64,61,45))
        shoe+=val(ga((v-10.17)/.2),(18,26,28))
        shoe-=val(ga((v-10.64)/.12),(26,29,26))
        toe=y+127+.0016*sx**2
        heel=y-48+.0019*sx**2
        shoe=mix(shoe,rgb('fffaf0')+light*.78,step(-toe,1.5))
        seam=np.minimum(abs(toe),abs(heel))
        shoe-=val(ga(seam/3.1),(51,63,61))
        shoe-=val(ga((seam-6)/1.45),(19,27,26))
        shoe-=val(ga((abs(sx)-49)/3.7)*step(y+119)*step(-y-39),(45,49,38))
        shoe-=val(ga((abs(sx)-20)/2.4)*step(y-50),(41,49,39))
        for k in range(3):
            yy=(v-(10.94+.62*k))*64+sx*.041*(-1 if k==1 else 1)+step(y+25)*800
            xx=abs(sx)
            shoe=mix(shoe,'b46b3b',circle(xx-37,yy,10.6)*.97)
            shoe=mix(shoe,'783e29',circle(xx-37,yy,6.6))
            q=np.hypot(np.maximum(xx-36,0),yy)
            shoe=mix(shoe,'975e39',step(11.2-q,2.4)*.78)
            shoe=mix(shoe,'fffef3',step(5.9-q,1.6))
        edge=(v-14.02)*24
        shoe-=val(ga((edge+1)/2.8),(52,56,39))
        sole=rgb('d88c48')+light*.63-val(ga((v-16.5)/.51),(41,39,24))
        sole+=val(ga((v-15.15)/.18),(22,27,24))
        sole-=val(ga((v-15.70)/.078),(39,41,19))
        sole-=val(ga((v-16.25)/.3)*step(sin(u*18),.64),(25,21,22))
        shoe=mix(shoe,sole,step(v-14.56,.085))
        return mix(pant,shoe,step(v-9.59,.13))
    # gum tread
    xx=(ax-131+y*.052)
    r=(xx/103)**2+((y+50)/155)**2
    sole=rgb('aa5a34')+val(ga((r-.87)/.09),(50,48,27))
    sole+=val((.5+.5*cos((y-abs(xx)*.53)*.226))*step(.7-r,.13),(43,46,31))
    return sole+val(noise*3)
