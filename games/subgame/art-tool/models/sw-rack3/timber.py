"""Coordinates in metres in the shop (X,Y,Z). Trim coordinates in JPEG pixels, top down."""
from collections import defaultdict
import numpy as np
LEVELS = [1.05,2.35,3.65]
SEATS  = [-3,-1.8,-.6,.6,1.8,3]

class Skin:
    def __init__(self):
        self.points=[]
        self.index={}
        self.faces=[]
        self.uv=[]
        self.names=[]
    def vertex(self,p):
        k=tuple(round(v,6) for v in p)
        if k not in self.index:
            self.index[k]=len(self.points)
            self.points.append(k)
        return self.index[k]
    def face(self,pts,uv,label):
        a=[self.vertex(p) for p in pts]
        tex=[uv(*p) for p in pts]
        for i in range(1,len(a)-1):
            self.faces.append((a[0],a[i],a[i+1]))
            self.uv.append((tex[0],tex[i],tex[i+1]))
            self.names.append(label)
    def finish(self,limit):
        # Walk the complete skin, checking boundaries and orienting it as a unit.
        edges=defaultdict(list)
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):
                edges[tuple(sorted((a,b)))].append((i,a<b))
        bad=[([self.points[x] for x in e],f) for e,f in edges.items() if len(f)!=2]
        if bad: raise ValueError(bad[:12])
        neigh=defaultdict(list)
        for (i,a),(j,b) in edges.values():
            neigh[i].append((j,a==b))
            neigh[j].append((i,a==b))
        flip={0:False}
        stack=[0]
        while stack:
            i=stack.pop()
            for j,op in neigh[i]:
                want=flip[i]^op
                if j in flip: assert flip[j]==want
                else:
                    flip[j]=want
                    stack.append(j)
        assert len(flip)==len(self.faces)
        self.points=np.asarray(self.points)
        self.faces=np.asarray(self.faces)
        self.uv=np.asarray(self.uv)
        # The timber, lip, underside and wear trims have shared UVs by design.
        # Preserve the outside gutter for texture addressing and the mip chain.
        self.uv=np.clip(self.uv,8,1016)
        def reverse(mask):
            self.faces[mask]=self.faces[mask,::-1]
            self.uv[mask]=self.uv[mask,::-1]
        reverse(np.array([flip[i] for i in range(len(self.faces))]))
        vol=np.linalg.det(self.points[self.faces]).sum()/6
        if vol<0: reverse(slice(None))
        print('Skin',len(self.points),'positions',len(self.faces),'triangles, volume',round(abs(vol),4),
              'genus',1-(len(self.points)-len(edges)+len(self.faces))//2)
        assert len(self.faces)<=limit
        return self
    def density(self):
        d=np.diff(self.points[self.faces],axis=1)
        t=np.diff(self.uv,axis=1)
        det=np.abs(np.linalg.det(t))
        area=np.linalg.norm(np.cross(d[:,0],d[:,1]),axis=1)
        for key in sorted(set(self.names)):
            ok=np.array(self.names)==key
            print('%-16s%3d  %6.2f m²  density %5.1f-%5.1f   min edge %4.2f'%(key,ok.sum(),
                  area[ok].sum()/2,np.sqrt((det/area)[ok]).min(),np.sqrt((det/area)[ok]).max(),
                  np.linalg.norm(d,axis=2)[ok].min()))
        assert np.all(area>1e-7) and np.all(det>1e-5)

def grain(p,v=8,step=105,rev=False):
    return (1016-p*step if rev else 520+p*step,v)

def upright(side,kind):
    def uv(x,y,z):
        x*=side
        if kind=='cheek':
            v=8+(.4-y)*108
        if kind=='end': v=8+(4-x)*133
        if kind=='back': v=109+(x-3.7)*129
        if kind=='inside': v=130-(.4-y)*112
        return grain(z,v,101.2,(side<0)^(kind=='inside'))
    return uv

def spine(kind):
    def uv(x,y,z):
        if kind=='b': v=113+(.074-x)*125
        else: v=82+(y-.25)*130
        return grain(z,v,101.2,kind=='r')
    return uv

def brace(s,i,depth):
    def uv(x,y,z):
        # Cut across the grain at the heel and tenon.
        a=3.70-x*s
        b=z-LEVELS[i]+.48
        length=(a+b)*.707
        return grain(length+(.3+i*.87),8+((.4-y)*132 if depth else (b-a+.024)*153),144,s<0)
    return uv

def shelf(s,i,kind):
    h=LEVELS[i]
    def uv(x,y,z):
        q=x*s
        if kind=='top':
            # Fold one worn mark at the dark spots between the seats.
            # The 50% endpoints of the old rub are around x=85 and x=171.
            u=129.4+171*((.6-q) if q<=1.2 else (q-1.8) if q<=2.4 else (3-q))
            return u,[357.9,357.5,358.3][i]+y*([96,-97,95][i])
        if kind=='soffit':
            return 256+(q-1.765)*(139 if s>0 else -139),448.9+(.4-y)*73
        if kind=='lip':
            # Keep the lower dry edge, move the broad streaks off their mirror axes.
            x0,scale,z0,rate=[(1009,-127,34,186),(522,111,39,219),(980,-116,31,164),
                             (566,110,29,149),(1009,-125,31,161),(521,131,35,194)][i+(3 if s>0 else 0)]
            return x0+q*scale,z0-(h-z)*rate
        if kind=='rear':
            return (504-q*130 if (s>0)^(i==1) else 8+q*130),409.7+(h-z)*193
    return uv

def crown(s,kind):
    def uv(x,y,z):
        p=x*s
        if kind=='edge':return grain(p,32-(4.9-z)*166,121,s>0)
        if kind=='back':return grain(p,114-(4.9-z)*168,121,s<0)
        if kind=='top':return grain(p,131-(.4-y)*115,122,s>0)
        if kind=='bottom':return grain(p,8+(.4-y)*109,122,s<0)
    return uv

def close_middle(m,pairs):
    # pairs = previous left and right column section, with front and back
    a,b=pairs[-1],pairs[1]
    m.face([a[0],a[1],b[1]],lambda x,y,z:(660+x*135,70+y*120),'sole')

def near():
    m=Skin()
    F=m.face
    middle={}
    insides={}
    upper={}
    def spine_pts(s,z):
        return ((0,.25,z),(.044*s,.4,z))
    for s in [-1,1]:
        middle[s]=spine_pts(s,0)
        insides[s]=((3.685*s,-.33 if s<0 else -.318,0),(3.703*s,.4,0))
        upper[s]=[]
    close_middle(m,middle)
    def spine_interval(high):
        F([middle[-1][1],high[-1][1],high[1][1],middle[1][1]],spine('b'),'spine')
        for s in [-1,1]:
            F([*middle[s],high[s][1],high[s][0]],spine('l' if s<0 else 'r'),'spine')

    for i,h in enumerate(LEVELS):
        low={s:spine_pts(s,h-.14) for s in [-1,1]}
        high={s:spine_pts(s,h) for s in [-1,1]}
        spine_interval(low)
        for s in [-1,1]:
            j=i+(3 if s>0 else 0)
            # Individual hew at the heel of each knee, then a broad diagonal plane.
            reach=[.336,.321,.366,.354,.357,.332][j]
            drop=[.491,.448,.51,.467,.496,.48][j]
            w=[3.696,3.707,3.704,3.692,3.7,3.711][j]
            h0=(s*w,[-.32,-.302,-.31,-.312,-.295,-.316][j],h-drop)
            h1=(s*3.705,.4,h-drop)
            t0=(s*(3.70-reach),h0[1]+.018,h-.14)
            t1=(s*(3.70-reach+.018),.4,h-.14)
            e0=(s*(w+.009),[-.333,-.341,-.329,-.35,-.345,-.339][j],h)
            e1=(s*3.702,.4,h)
            p0,p1=insides[s]
            F([p0,p1,h1,h0],upright(s,'inside'),'jamb')
            F([h0,h1,t1,t0],brace(s,i,True),'knee-cut')
            # Stagger the upper and lower hewing cuts.
            xmid=2.4
            xe=[3.54,3.557,3.554,3.565,3.548,3.562][j]
            y0=[-.394,-.358,-.388][i]
            y1=[-.355,-.4,-.349,-.375,-.391,-.352][j]
            y2=[-.385,-.367,-.397,-.389,-.362,-.394][j]
            a=[(0,y0,h),(s*1.2,y1,h),(s*xmid,y2,h),e0]
            b=[(0,y0+[.016,-.023,.021][i],h-.14),
               (s*xe,y2+.01,h-.14)]
            # Cut ends, with the knee growing into the post.
            F([h0,t0,b[1]],brace(s,i,False),'knee-face')
            F([h0,b[1],e0],brace(s,i,False),'knee-face')
            F([h1,t1,e1],brace(s,i,False),'knee-back')
            r1,r2=(1.2*s,.4,h),(2.4*s,.4,h)
            F([t1,e1,r2,r1,high[s][1],low[s][1]],shelf(s,i,'rear'),'back arris')
            u=shelf(s,i,'top')
            F([high[s][0],a[0],a[1],r1,high[s][1]],u,'top')
            F([a[1],a[2],r2,r1],u,'top')
            F([a[2],e0,e1,r2],u,'top')
            u=shelf(s,i,'soffit')
            F([low[s][0],b[0],b[1],t0],u,'soffit')
            F([low[s][0],t0,t1,low[s][1]],u,'soffit')
            F([b[0],a[0],a[1]],shelf(s,i,'lip'),'shelf lip')
            F([a[1],b[0],b[1],a[2]],shelf(s,i,'lip'),'shelf lip')
            F([a[2],e0,b[1]],shelf(s,i,'lip'),'shelf lip')
            upper[s].append((h0,h1,e0,e1))
            insides[s]=(e0,e1)
        # Keep the rear edge uninterrupted through the spine.
        F([low[-1][1],low[1][1],high[1][1],high[-1][1]],spine("b"),"spine")
        middle=high

    high={s:spine_pts(s,4.75) for s in [-1,1]}
    spine_interval(high)
    mt,mb=(0,-.358,4.90),(0,-.338,4.75)
    mr=(0,.4,4.90)
    F([high[-1][1],mr,high[1][1]],lambda x,y,z:(654+125*x,7+(z-4.75)*161),'back cap')
    for s in [-1,1]:
        # Outside stiles. The long grain follows the full height uninterrupted.
        of=(s*4,-.325,0)
        ob=(s*3.788,.4,0)
        fi=(s*3.685,-.33 if s<0 else -.318,0)
        bi=(s*3.703,.4,0)
        kf=(s*3.726,-.301,4.75)
        kb=(s*3.708,.4,4.75)
        qf=(s*3.975,-.309,4.75)
        qt=(s*4,-.346,4.9)
        qb=(s*3.784,.4,4.9)
        shoulder=(s*(3.966 if s<0 else 3.982),-.297 if s<0 else -.31,2.58 if s<0 else 2.16)
        F([of,fi,bi,ob],lambda x,y,z:(544+116*(y+.4),11+(4-s*x)*126),'sole')
        F([ob,of,shoulder],upright(s,'cheek'),'cheek')
        F([ob,shoulder,qb],upright(s,'cheek'),'cheek')
        F([qb,shoulder,qf,qt],upright(s,'cheek'),'cheek')
        p0,p1=insides[s]
        F([p0,p1,kb,kf],upright(s,'inside'),'jamb')
        for r in [0,1]:
            line=[(fi,bi)[r]]+[t[k] for t in upper[s] for k in (r,2+r)]+[(kf,kb)[r]]
            rail=[of,shoulder,qf] if not r else [ob,qb]
            uv=upright(s,'end' if not r else 'back')
            n=0
            for j in range(len(line)-1):
                F([rail[n],line[j],line[j+1]],uv,'stile')
                if j in ([1,5] if not r else [3]):
                    F([rail[n],rail[n+1],line[j+1]],uv,'stile')
                    n+=1
        F([qt,qb,mr,mt],crown(s,'top'),'crown')
        F([qt,qf,kf],crown(s,'edge'),'crown front')
        F([qt,kf,mb,mt],crown(s,'edge'),'crown front')
        F([high[s][0],mb,kf,kb,high[s][1]],crown(s,'bottom'),'under cap')
        F([qb,kb,high[s][1],mr],crown(s,'back'),'back cap')
    return m.finish(260)

def far():
    m=Skin()
    F=m.face
    # The far cut folds back into itself. Every shelf is tenoned alternately
    # into one stile with a fine relief cut at the other. No inside caps.
    levels=[[],[]]
    top=[]
    def section(s,h,free=False):
        x=s*(3.704 if not free else 3.682)
        y=-.4 if free else -.327
        xr=s*(3.742 if not free else 3.719)
        return [(xr,.4,h-.14) if h>3 else (x,y,h-.14),(x,y,h),(xr,.4,h)]
    for s in [-1,1]:
        toe=(4*s,-.309,0)
        p=(s*3.704,-.32,0)
        q=(s*3.742,.4,0)
        cr=(s*4,-.352,4.90)
        lo=(s*3.704,-.32,4.75)
        bk=(s*3.742,.4,4.75)
        top.append([lo,cr,bk])
        F([toe,p,q],lambda x,y,z:(560+(y+.4)*145,15+(4-x*s)*140),'sole')
        outer=[p]
        back=[q]
        cuts=[]
        for i,h in enumerate(LEVELS):
            attach=s==(-1 if i!=1 else 1)
            a,b,c=section(s,h,not attach)
            levels[int(s==1)].append([a,b,c])
            if attach:
                outer.extend((a,b) if i!=2 else [b])
                back.extend([c] if i!=2 else [a,c])
                cuts.append((b,a,b,c) if i==2 else (a,c,b,c))
        outer.append(lo)
        F([toe,cr,bk]+back[::-1],upright(s,'cheek'),'cheek')
        for a,b in zip(outer,outer[1:]):
            F([toe,a,b],upright(s,'end'),'stile')
        F([toe,lo,cr],upright(s,'end'),'stile')
        a,b=p,q
        for low,r,high,t in cuts:
            F([a,b,r,low],upright(s,'inside'),'jamb')
            a,b=high,t
        F([a,b,bk,lo],upright(s,'inside'),'jamb')
    for i,h in enumerate(LEVELS+[4.90]):
        (a,b,c),(d,e,f)=top if i==3 else (levels[0][i],levels[1][i])
        def trim(x,y,z):
            return 256+x*65,410+(h-z)*188
        def wood(x,y,z):
            return 768+(62 if i!=1 else -62)*x,8+(.4-y)*165
        def underside(x,y,z):
            return 256+x*66,449+(.4-y)*71.5
        def cap(x,y,z):
            return 768+x*(61 if i!=1 else -61),34-(h-z)*173
        if i==2:
            mid=(0,-.388,h)
            back=(0,.4,h)
            F([mid,b,a],underside,'soffit')
            F([mid,a,d,e],underside,'soffit')
            F([back,c,a,d,f],trim,'back arris')
            for k,fr,br in [(-1,b,c),(1,e,f)]:
                F([fr,br,back,mid],lambda x,y,z:(54+121.5*x*k,358+y*96),'top')
        else:
            F([a,b,e,d],cap,'shelf lip')
            F([b,c,f,e],wood,'top')
            F([a,c,f,d],wood if i==3 else underside,'soffit')
        if i<3:
            F([d,e,f] if i!=1 else [a,b,c],lambda x,y,z:(744+y*148,28+(h-z)*146),'end')
    return m.finish(60)