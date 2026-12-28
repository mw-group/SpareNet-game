import bpy,os,sys,math,json,struct
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
from form import *
from collections import Counter
from time import time
def wind():
    edges=defaultdict(list)
    for i,(f,*_) in enumerate(faces):
        for a,b in zip(f,f[1:]+f[:1]):edges[min(a,b),max(a,b)].append((i,a<b))
    print('edge use',Counter(map(len,edges.values())))
    adj=defaultdict(list)
    for occ in edges.values():
        if len(occ)==2:
            (a,x),(b,y)=occ
            adj[a].append((b,x==y));adj[b].append((a,x==y))
    seen={};shells=[]
    for root in range(len(faces)):
        if root in seen:continue
        queue=[root];seen[root]=False
        for i in queue:
            for j,d in adj[i]:
                if j in seen:assert seen[j]==(d!=seen[i]);continue
                seen[j]=(d!=seen[i]);queue.append(j)
        center=np.mean([verts[x] for i in queue for x in faces[i][0]],axis=0)
        vol=0
        for i in queue:
            a,b,c=[verts[x]-center for x in faces[i][0]]
            vol+=np.dot(a,np.cross(b,c))*(-1 if seen[i] else 1)
        for i in queue:
            f,c,uv,l=faces[i]
            if seen[i]!=(vol<0):faces[i]=(f[::-1],c,uv[::-1].copy(),l)
        shells.append(queue)
    return shells
def pack():
    # maxrects with rotation
    for k in range(93,60,-1):
        free=[(0,0,1024,1024)]
        boxes={}
        for i in sorted(range(len(charts)),key=lambda i:-max(charts[i][1:3])*min(charts[i][1:3])**.39):
            w,h=[round(x*k/100)+11 for x in charts[i][1:3]]
            opts=[]
            for x,y,W,H in free:
                for r,(a,b) in enumerate(((w,h),(h,w))):
                    if a<=W and b<=H:opts.append((min(W-a,H-b),max(W-a,H-b),y,x,a,b,r))
            if not opts:break
            _,_,y,x,a,b,r=min(opts);boxes[i]=(x+5.5,y+5.5,w-11,h-11,r)
            new=[]
            for l,t,m,n in free:
                if l>=x+a or t>=y+b or l+m<=x or t+n<=y:new.append((l,t,m,n));continue
                if l<x:new.append((l,t,x-l,n))
                if l+m>x+a:new.append((x+a,t,l+m-x-a,n))
                if t<y:new.append((l,t,m,y-t))
                if t+n>y+b:new.append((l,y+b,m,t+n-y-b))
            free=[p for p in new if not any(p!=q and p[0]>=q[0] and p[1]>=q[1] and p[0]+p[2]<=q[0]+q[2] and p[1]+p[3]<=q[1]+q[3] for q in new)]
        if len(boxes)==len(charts):print('pack',k,sum(w*h for x,y,w,h,r in boxes.values())/1024**2);return boxes
    raise Exception('atlas')
def geom():
    rider()
    import skin
    skin.fit()
    bike()
    shells=wind()
    print('shells',len(shells),'tris',len(faces))
    f=np.array([a for a,c,u,l in faces])
    v=np.array(verts)
    tri=v[f]
    raw=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    area=np.linalg.norm(raw,axis=-1)
    fn=raw/area[:,None]
    ed=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=-1)
    print('min area,edge, bounds',area.min(),ed.min(),v.min(0),v.max(0))
    ns=np.zeros_like(v)
    for i in range(3):
        a,b=(tri[:,(i+j)%3]-tri[:,i] for j in (1,2))
        angle=np.arctan2(area,np.sum(a*b,axis=-1))
        np.add.at(ns,f[:,i],fn*angle[:,None])
    ns/=np.maximum(.00001,np.linalg.norm(ns,axis=-1)[:,None])
    tree=BVHTree.FromPolygons(v,f,all_triangles=True)
    pairs=Counter()
    for a,b in tree.overlap(tree):
        if a>=b or set(f[a])&set(f[b]):continue
        if (charts[faces[a][1]][0] in ('leg','torso','sleeve') and charts[faces[b][1]][0] in ('leg','torso','sleeve') and v[f[a,0],0]>=0): print('HIT',a,b,f[a],f[b])
        pairs[tuple(sorted((charts[faces[a][1]][0],charts[faces[b][1]][0])))]+=1
    print('overlap pairs',pairs)
    boxes=pack()
    uv=np.zeros((len(faces),3,2))
    local=[]
    for i,(ids,c,st,light) in enumerate(faces):
        x,y,w,h,r=boxes[c];name,_,_,ext=charts[c]
        a=st/ext
        # equal area projection for painted fairings
        if name=='fairing':
            if st[:,1].min()>=2:
                a=np.column_stack((.02+.96*(tri[i,:,1]+590)/610,.27+.72*(tri[i,:,2]-426)/505))
            else:a=a*[1,.47]
        if name=='face':
            a=(tri[i][:,[0,2]]-[ -105,1485])/[211,140]
        if name=='tag':
            a[:,0]=np.interp(st[:,0],[0,1,2,3,4],[0,.46,.52,.94,1])
            a[:,1]=np.interp(st[:,1],[0,1,2,3,4,5],[0,.21,.27,.87,.94,1])
        if name=='chassis':
            a[:,0]=np.interp(st[:,0],np.arange(13),[0,.079,.174,.256,.37,.458,.5,.542,.63,.744,.826,.921,1])
            a[:,1]=np.interp(st[:,1],np.arange(17),[0,.037,.087,.155,.238,.332,.42,.48,.522,.574,.642,.71,.753,.784,.872,.956,1])
        if name=='helmet':
            # spread the dome, compress chin seal
            a[:,1]=np.interp(st[:,1],np.arange(12),[0,.055,.14,.213,.303,.39,.49,.54,.675,.79,.895,1.])
        uv[i]=(np.array([x,y])+((a*[w,h])[:,::-1] if r else a*[w,h]))
        local.append(st)
    # diffuse visibility at vertices and interior samples
    samples=8 if 'fast' in sys.argv else 36
    ao=np.empty((len(faces),3))
    directions=[]
    for k in range(samples*2):
        a=2.399963*k;z=(k+.5)/samples-1;r=sqrt(1-z*z)
        directions.append(Vector((cos(a)*r,sin(a)*r,z)))
    for i,face in enumerate(f):
        center=tri[i].mean(0)
        for j,ix in enumerate(face):
            p=Vector(.86*v[ix]+.14*center+fn[i]*2.5)
            nor=Vector(ns[ix]*.72+fn[i]*.28).normalized()
            total=0
            for d in directions:
                w=d.dot(nor)
                if w<.02:continue
                hit,_,t,dist=tree.ray_cast(p,d,246.)
                if hit and t!=i: total+=w*(1-dist/246)**1.5
            ao[i,j]=min(.94,total*2/samples)
    np.savez('tmp/mesh.npz',f=f,v=v,n=ns,fn=fn,ao=ao,c=np.array([a[1] for a in faces]),names=np.array([c[0] for c in charts]),uv=uv,local=local)
    return shells
def glbread(path):
    b=open(path,'rb').read();l=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+l]),b[28+l:]
def write(path):
    j,b=glbread('refs/rider-marta.glb')
    # reuse original skin, nodes, accessors containing samples, and inverse bind matrices verbatim
    data=bytearray()
    def view(blob):
        while len(data)%4:data.append(0)
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)))
        data.extend(blob)
        return len(views)-1
    views=[]
    j['accessors']=j['accessors'][10:]
    for a in j['accessors']:
        v=j['bufferViews'][a['bufferView']]
        off=v.get('byteOffset',0)
        a['bufferView']=view(b[off:off+v['byteLength']])
    j['skins'][0]['inverseBindMatrices']-=10
    for a in j['animations']:
        for sm in a['samplers']:
            for key in ('input','output'):sm[key]-=10
            time=j['accessors'][sm['input']]
            viewTime=views[time['bufferView']]
            t=np.frombuffer(data,'<f4',count=time['count'],offset=viewTime['byteOffset']+time.get('byteOffset',0))
            time.update(min=[float(t.min())],max=[float(t.max())])
            del t
    j['bufferViews']=views
    joints={j['nodes'][k]['name']:i for i,k in enumerate(j['skins'][0]['joints'])}
    geo=np.load('tmp/mesh.npz')
    v,n,uv=[geo[k] for k in ('v','n','uv')]
    def mp(a):return a[0],a[2],-a[1]
    def acc(arr,typ='f',bounds=False):
        a=np.asarray(arr,dtype=typ).reshape(len(arr),-1)
        attrs=dict(bufferView=view(a.tobytes()),componentType={'f':5126,'H':5123,'B':5121}[typ],count=len(a),type=['','SCALAR','VEC2','VEC3','VEC4'][a.shape[1]])
        if bounds:attrs.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(attrs);return len(j['accessors'])-1
    for l,m in enumerate(j['meshes']):
        idx={};p=[];nm=[];uvs=[];ids=[];ws=[];tri=[]
        for i,(face,chart,st,light) in enumerate(faces):
            if l!=light:continue
            for a,tex in zip(face,uv[i]):
                key=a,tuple(tex)
                if key not in idx:
                    idx[key]=len(p)
                    p.append(mp(v[a]/1000));nm.append(mp(n[a]))
                    uvs.append(tex/1024)
                    joint=sorted([(joints[b],w) for b,w in weights[a].items()],key=lambda a:-a[1])
                    joint+=[(0,0)]*(4-len(joint))
                    ids.append([x[0] for x in joint]);ws.append([x[1] for x in joint])
                tri.append(idx[key])
        m['primitives']=[dict(attributes=dict(POSITION=acc(p,bounds=True),NORMAL=acc(nm),TEXCOORD_0=acc(uvs),JOINTS_0=acc(ids,'B'),WEIGHTS_0=acc(ws)),indices=acc(tri,'H'),material=l)]
    j['materials']=[dict(name=m['name'],pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1)) for m in j['materials'][:2]]
    j['images']=[dict(bufferView=view(open('tmp/color.jpg','rb').read()),mimeType='image/jpeg',name='Marta')]
    j['textures']=[dict(source=0)]
    j['asset']['generator']='Marta / Blender 5.1'
    while len(data)%4:data.append(0)
    j['buffers']=[{'byteLength':len(data)}]
    header=json.dumps(j,separators=(',',':')).encode();header+=b' '*(-len(header)%4)
    with open(path,'wb') as out:
        out.write(struct.pack('<4s4I',b'glTF',2,len(header)+len(data)+28,len(header),0x4e4f534a)+header+struct.pack('<II',len(data),0x004e4942)+data)
