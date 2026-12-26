import bpy,os
from motion import *
def skin(m,f):
    pts=np.array(m.v)
    if not m.w[0]:return pts
    P=np.zeros_like(pts)
    for i,w in enumerate(m.w):
        for name,a in w.items():
            h,r=f[name];P[i]+=a*(h+r@(pts[i]-bones[name][1]))
    return P
def batch(ms,pose=rest,head=0,sk=False,stump=False):
    all=[]
    for m in ms:
        if m.name.startswith('head') and m.name[-1]!='ABC'[head]:continue
        if m.name=='skirt' and not sk:continue
        if m.name.startswith('knot') and stump or m.name.startswith('stump') and not stump:continue
        all.append((skin(m,pose)[m.f],np.array(m.uv)))
    return all
def loadimg(tex):
    a=np.empty(512*512*4,'f');tex.pixels.foreach_get(a)
    return a.reshape(512,512,4)[::-1,:,:3]*255
def save(rgb,path):
    h,w,_=rgb.shape
    im=bpy.data.images.new('proof',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.dstack((rgb[::-1]/255,np.ones((h,w)))).astype('f').ravel())
    im.update();im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save();bpy.data.images.remove(im)
# Unlit, two-sided triangle pass. Sample actual UVs at pixel centres, bilinear filtering.
def draw(items,tex,w,h,bg=130,ctr=(0,0,.88),scale=1.95,az=0,el=0,ss=2,dist=0):
    r=rot(Z,rad(az))@rot(X,-rad(el))
    w*=ss;h*=ss
    buf=np.zeros((h,w,3),'f')+np.array(bg,dtype='f');zbuf=np.full((h,w),np.inf)
    for vs,uv in items:
        xyz=(vs-ctr)@r
        depth=xyz[:,:,1]
        xy=xyz[:,:,[0,2]]*np.array([h/scale,-h/scale])
        if dist:xy*=dist/(depth[:,:,None]+dist)
        xy+=[w/2-.5,h/2-.5]
        lo=np.maximum(0,np.ceil(xy.min(axis=1)).astype(int));hi=np.minimum([w,h],np.floor(xy.max(axis=1)).astype(int)+1)
        for i in np.flatnonzero((hi>lo).all(1)):
            (ax,ay),(bx,by),(cx,cy)=xy[i];xa,ya=lo[i];xb,yb=hi[i]
            bx-=ax;cx-=ax;by-=ay;cy-=ay
            det=bx*cy-by*cx
            if abs(det)<1e-8:continue
            dy=np.arange(ya,yb)[:,None]-ay;dx=np.arange(xa,xb)-ax
            l=(dx*cy-dy*cx)/det;k=(dy*bx-dx*by)/det
            t=1-k-l
            z=depth[i]
            if dist:
                l/=z[1]+dist;k/=z[2]+dist;t/=z[0]+dist
                d=1/(k+l+t);l*=d;k*=d;t*=d
            zz=t*z[0]+l*z[1]+k*z[2]
            sub=zbuf[ya:yb,xa:xb]
            ok=(k>=-1e-8)&(l>=-1e-8)&(t>=-1e-8)&(zz<sub)
            if not ok.any():continue
            sub[ok]=zz[ok]
            a,b,c=uv[i]
            q=a-.5+l[ok,None]*(b-a)+k[ok,None]*(c-a)
            x,y=q.astype(int).T;dx,dy=(q-np.floor(q)).T;dx=dx[:,None];dy=dy[:,None]
            buf[ya:yb,xa:xb][ok]=((1-dx)*tex[y,x]+dx*tex[y,x+1])*(1-dy)+((1-dx)*tex[y+1,x]+dx*tex[y+1,x+1])*dy
    return buf.reshape(h//ss,ss,w//ss,ss,3).mean(axis=(1,3))
def turn(ms,img):
    tex=loadimg(img)
    panel=[]
    for i in range(3):
        panel.append(draw(batch(ms,rest,i,i==1),tex,610,740,[206,130,19][i],az=[0,51,177][i]))
    faces=[draw(batch(ms,rest,i),tex,305,307,133,ctr=(0,0,1.63),scale=.344,az=a) for i in range(3) for a in (0,84)]
    save(np.vstack((np.hstack(panel),np.hstack(faces))),'tmp/look.png')
def group(ms,n,mode,t,prop=None):
    things=[];a=pi/n
    for k in range(n):
        p=pose(n,mode,t+(72*k/n if mode=='idle' else 0))
        for v,u in batch(ms,p,k%3,k%3==1):
            things.append(((v-.75/sin(a)*Y)@rot(Z,-2*k*a).T,u))
    if prop:things+=batch(prop)
    return things
def tests(ms,img):
    tex=loadimg(img)
    rows=[]
    for n in [6,3]:
        ring=group(ms,n,'idle',12)
        a=pi/n
        g=rot(Z,a)@V(0,-.75/np.tan(a),1)
        rows.append(np.hstack([draw(ring,tex,800,470,132,scale=2.46,el=12,az=180/n),draw(ring,tex,650,470,52,ctr=g,scale=.58,el=6,az=180/n)]))
    for i in range(2):
        items=[batch(ms,stress(j),j%3) for j in range(i*3,min(i*3+3,5))]
        if i==1:items.append(batch(ms,pose(3,'walk',0),1,True))
        rows.append(np.hstack([draw(it,tex,483,490,188,ctr=(0,0,1),scale=2.4,az=[0,23,-46,58,67,6][i*3+k]) for k,it in enumerate(items)]))
    save(np.vstack([x[:,:1449] for x in rows]),'tmp/tests.png')
def strip_walk(ms,img):
    tex=loadimg(img)
    rows=[]
    for n in [6,3]:
        for s in [0,1]:
            rows.append(np.hstack([draw(batch(ms,pose(n,'walk',t),s,bool(s)),tex,293,345,174,ctr=(0,0,.85),scale=1.92,az=0) for t in range(0,12,2)]))
    save(np.vstack(rows),'tmp/walk.png')
