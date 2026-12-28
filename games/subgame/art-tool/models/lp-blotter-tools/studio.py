"""A little loft workshop. Lengths and profile drawings here use GLTF axes.
Each paint function returns sRGB on the continuous surface of one UV chart."""
import bpy, bmesh, numpy as np, math, struct, json
from readmesh import *
from math import pi,tau
sin,cos,exp,abs,sqrt=np.sin,np.cos,np.exp,np.abs,np.sqrt
def sat(x):return np.clip(x,0,1)
def sm(x,a=0,b=1):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def band(x,a,b,f=.003):return sm(x,a-f,a+f)*sm(x,b+f,b-f)
def gl(x,c=0,r=1):return exp(-((x-c)/r)**2)
def wrap(u):return (u+.5)%1-.5
def spot(x,y,cx,cy,rx,ry,roll=0):return gl(y,cy,ry)*gl(x+roll*(y-cy),cx,rx)
def col(c):
    if type(c)==str:return np.array(list(bytes.fromhex(c)),np.float32)
    return np.asarray(c,np.float32)
def ch(x):return np.asarray(x,np.float32)[...,None]
def mul(c,s):return col(c)*ch(s)
def mix(a,b,t):return col(a)+(col(b)-col(a))*ch(sat(t))
def lit(c,x,h='fff6da'):return col(c)+mul(h,x)
def grad(x,*stops):
    # first half keys, then hex colours
    k=len(stops)//2; cc=np.stack([col(a) for a in stops[k:]])
    return np.stack([np.interp(x,stops[:k],v) for v in cc.T],axis=-1).astype('f')
def rect(x,y,w,h,r=0):
    dx=abs(x)-w+r;dy=abs(y)-h+r
    return np.minimum(np.maximum(dx,dy),0)+np.hypot(np.maximum(dx,0),np.maximum(dy,0))-r
def fill(d,f=.008):return sm(d,f,-f)
def pulse(t):return .5+.5*cos(t*tau)
def worn(u,v):
    return (sin(u*213+v*100.1)+sin(u*407+v*85.32)+sin(u*57.11-v*269)+sin(u*484-v*330))*.25
def scuff(c,u,v,zone=1,strength=1):
    # little broken pairs of dark and light brush strokes
    n=sin(147*u+74*v)+sin(310*u+99*v)+.7*sin(63*u+9*v)+sin(295*u+46*v)
    w=sm(n,2.57,3.15)*zone*strength
    c=mix(c,'692f29',w*.45)
    return mix(c,'ffefbe',sm(n,2.93,3.25)*zone*strength*.84)
def gold(x,y=0):
    return grad(sat(.53+.29*sin(x*19+y*2)+.21*sin(57*x+5*y)+.18*cos(11*y)),0,.3,.63,.9,1,'ac5312','f29014','ffc336','ffdf5c','ffffc4')
def gleam(u,v,pos=.31):
    return .68*gl(u,pos+.008*sin(v*8),.026)+.23*gl(u,.65,.056)+.39*gl(u,.866,.038)+.09*gl(u,.16,.05)
def star(x,y):
    return (abs(x)**.68+abs(y)**.68)**(1/.68)-1
def wings(c,x,y,styles=0):
    # x,y are in decal radii. Motif width 2 by .71
    a=abs(x)
    d=abs(x)*1.12+abs(y)*.79-.286
    for i in range(3):
        yy=y-.157+i*.142
        dd=np.maximum(abs(yy)-.053,np.maximum(.336-i*.049-a+.37*yy,a-1+i*.127-.54*yy))
        d=np.minimum(d,dd)
    if styles==2:
        return mix(c,'fff0c3',fill(d,.012))
    c=mix(c,'39172f',.57*fill(d-.025,.019))
    c=mix(c,grad(y,-.38,-.05,.18,.36,'db7a16','ffb926','ffeb78','fff8d9'),fill(d,.014))
    c=mix(c,'fff9d0',fill(d,.009)*gl(d,-.018,.008)*.77)
    if styles==1:
        c=mix(c,'bd2530',fill(a*1.12+abs(y)*.79-.177))
        c=mix(c,'ff6144',fill(a*1.12+abs(y)*.79-.177)*sm(y,-.1,.08))
    return c
def line(c,y,size,u,cream=False):
    d=abs(y)-size
    c=mix(c,'431937',.66*fill(d-size*.47,size*.33))
    c=mix(c,'fff3c9' if cream else gold(u,y*1.5),fill(d,.22*size))
    return lit(c,gl(y,size*.72,size*.24)*.36)
def chrome(u,v=0):
    a=(u+.008*sin(v*5)+.009*sin(u*26+v*3))%1
    s=.32+.21*cos((a-.39)*tau)+.12*cos(a*6*tau)+.48*gl(a,.313,.025)+.56*gl(a,.625,.072)+.46*gl(a,.86,.043)+.32*gl(a,.09,.026)
    return grad(s,0,.18,.39,.62,.85,1,'383b55','606780','aab7cf','d8e3f2','fff8dc','ffffff')
def lacquer(u,v,color):
    c=mix(mul(color,.54),'371a47',.23)
    c=mix(c,color,.54+.36*cos((u-.408)*tau)+.1*cos(u*12.57))
    return lit(c,gleam(u,v)*.37,'ffe4c0')
def bolt(c,x,y,r=1,slot=True):
    d=np.hypot(x,y)/r
    c=mix(c,'ffefac',gl(d,1.15,.103)*.89)
    c=mix(c,'281931',fill(d-1.09,.075))
    s=.53+.29*y-.2*x+.25*sin(np.arctan2(y,x)*2)+.42*gl(d,.8,.15)
    c=mix(c,grad(s,0,.3,.6,.88,1.1,'702c0d','c56a14','ffbf23','ffe35a','fffff4'),fill(d-.91,.038))
    if slot:
        c=mix(c,'582726',fill(rect(x*.82+y*.57,y*.82-x*.57,.61,.114,.08),.034))
    return lit(c,spot(x,y,-.45,.5,.23,.14)*.62)
tiles={}
def tile(name,w,h,paint):
    if name not in tiles:tiles[name]=(w,h,paint)
    return name
def pack(scale,method):
    free=[(0,0,1024,1024)];places={}
    rank=[lambda a:max(a),lambda a:a[0]*a[1],lambda a:sum(a)][method%3]
    for key in sorted(tiles,key=lambda k:-rank(tiles[k][:2])):
        w,h,_=tiles[key];w,h=[int(round(i*scale))+10 for i in (w,h)]
        best=None
        for x,y,W,H in free:
            for a,b,r in ((w,h,False),(h,w,True)):
                if a>W or b>H:continue
                dx,dy=W-a,H-b
                score=(min(dx,dy),max(dx,dy)) if method<3 else (W*H-a*b,min(dx,dy))
                if best is None or score<best[0]:best=(score,x,y,a,b,r)
        if not best:return
        _,x,y,a,b,r=best;places[key]=(x+5,y+5,w-10,h-10,r)
        nxt=[]
        for X,Y,W,H in free:
            if X>=x+a or Y>=y+b or X+W<=x or Y+H<=y:nxt.append((X,Y,W,H));continue
            if x>X:nxt.append((X,Y,x-X,H))
            if y>Y:nxt.append((X,Y,W,y-Y))
            if x+a<X+W:nxt.append((x+a,Y,X+W-x-a,H))
            if y+b<Y+H:nxt.append((X,y+b,W,Y+H-y-b))
        free=[p for i,p in enumerate(nxt) if not any(x<=p[0] and y<=p[1] and x+w>=p[0]+p[2] and y+h>=p[1]+p[3] and (nxt[j]!=p or j<i) for j,(x,y,w,h) in enumerate(nxt))]
    return places
def atlas(ss=3):
    global place
    scale=(1024**2/sum((w+10)*(h+10) for w,h,_ in tiles.values()))**.5*1.03
    while True:
        place=next((v for i in range(6) if (v:=pack(scale,i))),None)
        if place:break
        scale*=.99
    print('Atlas',len(tiles),'charts, scale',round(scale,3),'used',round(sum(w*h for _,_,w,h,_ in place.values())/1024**2,3))
    Path('tmp/pack.json').write_text(json.dumps(place,indent=1))
    im=np.full((1024,1024,3),[49,39,55],np.float32)
    rng=np.random.default_rng(7903)
    for k,(x,y,w,h,r) in place.items():
        u,v=np.meshgrid(*[(np.arange(s*ss,dtype='f')+.5)/(s*ss) for s in (w,h)])
        c=np.broadcast_to(tiles[k][2](u,v),u.shape+(3,))
        c=np.clip(c,0,255).reshape(h,ss,w,ss,3).mean(axis=(1,3))
        c+=rng.normal(0,1.45,(h,w,1))
        if r:c=c.transpose(1,0,2); w,h=h,w
        im[y-5:y+h+5,x-5:x+w+5]=np.pad(c,((5,5),(5,5),(0,0)),mode='edge')
    pic=bpy.data.images.new('Enamel',width=1024,height=1024,alpha=False)
    pic.pixels.foreach_set(np.dstack([np.clip(im/255,0,1),np.ones((1024,1024))])[::-1].astype('f').ravel())
    scene=bpy.context.scene
    s=scene.render.image_settings;s.file_format='JPEG';s.quality=99;s.color_mode='RGB'
    scene.view_settings.view_transform='Standard'
    pic.save_render(str(Path('tmp/Enamel.jpg').resolve()),scene=scene)
    return Path('tmp/Enamel.jpg').read_bytes()
def uv(key,u,v):
    x,y,w,h,r=place[key]
    a,b=u*w,v*h
    if r:a,b=b,a
    return (x+a)/1024,1-(y+b)/1024
class Form:
    def __init__(self,n):
        self.n=n;self.p=[];self.f=[];self.art=[]
    def loop(self,pts):
        ids=list(range(len(self.p),len(self.p)+len(pts)));self.p.extend(pts);return ids
    def face(self,idx,t,coords):
        self.f.append(tuple(idx));self.art.append((t,list(coords)))
    def cap(self,L,t,coords):
        self.face(L,t,coords)
    def join(self,A,B,t,v1,v2,us=None):
        n=max(len(A),len(B));us=np.linspace(0,1,n+1) if us is None else us
        for i in range(n):
            j=(i+1)%n;u,w=us[i:i+2]
            if len(B)==1:self.face([A[i],A[j],B[0]],t,[(u,v1),(w,v1),((u+w)*.5,v2)])
            elif len(A)==1:self.face([A[0],B[j],B[i]],t,[((u+w)*.5,v1),(w,v2),(u,v2)])
            else:self.face([A[i],A[j],B[j],B[i]],t,[(u,v1),(w,v1),(w,v2),(u,v2)])
    def strip(self,L,t,vs,us=None):
        for i in range(len(L)-1):self.join(L[i],L[i+1],t,vs[i],vs[i+1],us)
    def fit(self):
        v=np.array(self.p);refv=ref(self.n)[0].astype(float)
        print(self.n,len(v),sum(len(f)-2 for f in self.f),'tris, scale',np.round(np.ptp(refv,axis=0)/np.ptp(v,axis=0),3))
        self.p=(v-v.min(0))*np.ptp(refv,axis=0)/np.ptp(v,axis=0)+refv.min(0)
    def blender(self,mat):
        self.fit()
        data=bpy.data.meshes.new('hard')
        xyz=self.p[:,[0,2,1]]*[1,-1,1]
        data.from_pydata(xyz.tolist(),[],self.f)
        data.update()
        assert not data.validate(),self.n
        layer=data.uv_layers.new(name='Paint')
        for f,(k,st) in zip(data.polygons,self.art):
            for i,(u,v) in zip(f.loop_indices,st):
                assert -.00001<=u<=1.00001 and -.00001<=v<=1.00001,(self.n,k,u,v)
                layer.data[i].uv=uv(k,u,v)
        bm=bmesh.new();bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update()
        print('  boundary edges',sum(not e.is_manifold for e in bm.edges),'min area',round(min(f.calc_area() for f in bm.faces),6))
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<1.16
        bm.to_mesh(data);bm.free();data.update()
        ob=bpy.data.objects.new('hard',data);bpy.context.scene.collection.objects.link(ob)
        data.materials.append(mat)
        return ob

def ring(n,offset=0):
    a=tau*(np.arange(n)/n+offset-.5)
    return np.stack([sin(a),cos(a)],axis=-1)
def bevelbox(rx,ry,c):
    return np.array([[-rx+c,-ry],[-rx,-ry+c],[-rx,ry-c],[-rx+c,ry],[rx-c,ry],[rx,ry-c],[rx,-ry+c],[rx-c,-ry]])
def yloop(m,xy,y,x=0,z=0):
    return m.loop([(x+a,y,z+b) for a,b in xy])
def zloop(m,xy,z,x=0,y=0):
    return m.loop([(x+a,y+b,z) for a,b in xy])
def flat(xy):
    return xy/(np.max(abs(xy),axis=0)*2)+.5
def disc(m,L,k,xy):m.cap(L,k,flat(xy))
def end(k,color,sz=24):
    return tile(k,sz,sz,lambda u,v:lit(mul(color,1.04-.24*v),.21*gl(np.hypot(u-.5,v-.5),.455,.045)))
def export(ob,jpg,n):
    # Serialize the evaluated Blender loop attributes. Lossless embedding keeps JPEG bytes identical.
    mesh=ob.data
    vertices=[];normals=[];uvs=[];faces=[];index={}
    def conv(x):return x[0],x[2],-x[1]
    for f in mesh.polygons:
        assert len(f.loop_indices)==3
        for i in f.loop_indices:
            v=mesh.loops[i].vertex_index
            no=conv(mesh.corner_normals[i].vector)
            u,w=mesh.uv_layers[0].data[i].uv
            key=v,no,u,w
            if key not in index:
                index[key]=len(vertices);vertices.append(conv(mesh.vertices[v].co));normals.append(no);uvs.append((u,1-w))
            faces.append(index[key])
    data=bytearray();views=[];accessors=[]
    def append(b):
        views.append(dict(buffer=0,byteLength=len(b),byteOffset=len(data)))
        data.extend(b);data.extend(bytes(-len(b)%4))
        return len(views)-1
    def put(a,kind='VEC3',ispos=False):
        ix=kind=='SCALAR';a=np.array(a,'<u2' if ix else '<f4')
        acc=dict(bufferView=append(a.tobytes()),componentType=5123 if ix else 5126,count=len(a),type=kind)
        if ispos:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(acc)
        return len(accessors)-1
    at=dict(POSITION=put(vertices,ispos=True),NORMAL=put(normals),TEXCOORD_0=put(uvs,'VEC2'))
    p=dict(attributes=at,indices=put(faces,'SCALAR'),material=0)
    img=dict(bufferView=append(jpg),mimeType='image/jpeg',name='Enamel')
    d=dict(asset=dict(version='2.0',generator='Blender / Blotter'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=ob.name)],meshes=[dict(name=mesh.name,primitives=[p])],
        materials=[dict(name=mesh.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75),extensions=dict(KHR_materials_unlit={}))],
        extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0)],images=[img],accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(data))])
    js=json.dumps(d,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    Path(f'out/{n}.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data)

def examine(n):
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    d,at,t,_=glb('out/'+n+'.glb')
    v,ix=np.unique(at['POSITION'],axis=0,return_inverse=True)
    I=ix.ravel()[t]; tree=BVHTree.FromPolygons(v.tolist(),I.tolist(),all_triangles=True)
    cross=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(I[i]).intersection(I[j])]
    if cross:
        print(n,'intersections',len(cross))
        for i,j in cross[:3]:print(v[I[[i,j]]].mean(1).round(3))
    vol= np.einsum('ij,ij->i',np.cross(v[I[:,0]],v[I[:,1]]),v[I[:,2]])
    incid=Counter((i,j) for a in I for i,j in zip(a,np.roll(a,1)))
    err=sum(count!=1 or incid[j,i]!=1 for (i,j),count in incid.items())
    if err:print('edge issues',n,err)
    for part in shells(v,I):
        k=vol[np.isin(I[:,0],part)].sum()
        if k<=0: print('inverted',n,k)
    return len(cross),err
