"""Two foes of the early street put right after they were made; only the picture and the points of the ends change, bones, motions and lengths stay.
python3 streetfoes.py empty <in.glb> <out.glb>            the hung-out: sleeves and trouser legs go on to their ends as cloth, open at the bottom; no hands, no feet
python3 streetfoes.py boards <in.glb> <out.glb> <mean>    the underfloor: its boards nearer to the floor they lie in (from 66 to 112 of 255)"""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def load(n):
    b=open(n,'rb').read();l=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+l]),bytearray(b[28+l:])
T={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}
def acc(j,d,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t=T[a['componentType']]
    assert v.get('byteStride') in (None,w*np.dtype(t).itemsize)
    o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(bytes(d[o:o+a['count']*w*np.dtype(t).itemsize]),t).reshape(-1,w).copy(),o

def put(j,d,v,im):
    """The new picture into the place of the old one, as fine as the room there allows."""
    for q in range(95,40,-1):
        o=io.BytesIO(); im.convert('RGB').save(o,'JPEG',quality=q,optimize=True); b=o.getvalue()
        if len(b)<=v['byteLength']: break
    s=v.get('byteOffset',0); d[s:s+v['byteLength']]=b+b'\0'*(v['byteLength']-len(b)); print('jpeg quality',q)
def save(n,j,d):
    t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4)
    open(n,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(d))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(d),0x4E4942)+bytes(d))

if sys.argv[1] == 'empty':
    sys.argv.pop(1)
    j,d=load(sys.argv[1]); p=j['meshes'][0]['primitives'][0]['attributes']
    P,o=acc(j,d,p['POSITION']); J,_=acc(j,d,p['JOINTS_0']); W,_=acc(j,d,p['WEIGHTS_0']); N=[j['nodes'][k]['name'] for k in j['skins'][0]['joints']]
    bone=np.array([N[J[i][W[i].argmax()]] for i in range(len(P))])
    I,_=acc(j,d,j['meshes'][0]['primitives'][0]['indices']); T=I.reshape(-1,3).astype(int); E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); y0=P[:,1].copy()
    def span(m,y,q):
        """From where to where the piece reaches at the height q."""
        e=E[m[E].all(1)]; a,b=y[e[:,0]],y[e[:,1]]; c=((a-q)*(b-q)<=0)&(abs(a-b)>1e-6); e,k=e[c],((q-a)/(b-a+1e-12))[c]; h=x0[e[:,0]]+(x0[e[:,1]]-x0[e[:,0]])*k
        return (h.min(),h.max()) if len(h) else (0,0)
    def straight(m,s,top,end,half):
        """All of it below `top` hangs on as wide as it is there, or a little wider, and is cut off square: no mitten, no toes."""
        x=P[:,0]*s; y=P[:,1]; at=m&(np.abs(y-top)<.07); a,b=x[at].min(),x[at].max(); mid=(a+b)/2; low=m&(y<top); ys=np.unique(y[low]); lo=y[low].min()
        for q in ys:
            u,v=span(m,y0,q)
            t=np.clip((top-q)/(top-lo),0,1); w=(b-a)/2*(1-t)+half*t
            e=low&(y==q)
            if v-u>.03: P[e,0]=s*(mid+((x0[e]-(u+v)/2)/(v-u)*2)*w)
        cut=low&(y<lo+.045); P[cut,1]=end+(y[cut]-lo)*.25
    for s in (1,-1):
        x0=P[:,0]*s; side=x0>0; n='L' if s>0 else 'R'
        straight(side&np.isin(bone,['leg'+n,'foot'+n]),s,.47,.108,.078)
        straight(side&np.isin(bone,['fore'+n,'hand'+n]),s,1.36,1.06,.058)
    d[o:o+P.nbytes]=P.tobytes(); a=j['accessors'][p['POSITION']]; a['min']=P.min(0).tolist(); a['max']=P.max(0).tolist()
    v=j['bufferViews'][j['images'][0]['bufferView']]; s=v.get('byteOffset',0); im=Image.open(io.BytesIO(bytes(d[s:s+v['byteLength']]))).convert('L').resize((1024,1024),Image.LANCZOS); A=np.asarray(im).astype(float)
    def cloth(x0,x1,top,bottom,a,b,slant,creases):
        n=b-a; w=x1-x0
        for x in range(x0,x1):
            t=int(top+slant*(x-x0)/w)
            for y in range(t,bottom):
                q=(y-t)%(2*n); q=q if q<n else 2*n-1-q; c=A[int(b-1-q),x]
                # Folds from the line, one soft shadow under each, and the open end: a seam, a pale rim, darkness behind it.
                f=1.
                for cy in creases:
                    e=y-(cy+slant*.4*(x-x0)/w); f*=1-(.30*np.exp(-e/14) if e>=0 else .10*np.exp(e/3))
                z=bottom-y; f*=1-.38*np.exp(-((z-24)/2.2)**2); f*=1.05 if 9<z<22 else 1
                u=(x-x0)/w; f*=1-.10*np.exp(-((u-.32-.1*np.sin(y/60))/.07)**2)-.08*np.exp(-((u-.7+.08*np.sin(y/45))/.06)**2)
                if z<=9: c,f=34,1
                k=min(1,(y-t)/8); B[y,x]=B[y,x]*(1-k)+min(235,c*f)*k
    B=A.copy()
    for x0,x1,sl,tp in ((0,100,-50,462),(360,460,28,440),(460,560,-50,462),(820,920,28,440)): cloth(x0,x1,tp,652,372,432,sl,(470,560))
    for x0,x1 in ((92,228),(228,366),(552,688),(688,826)): cloth(x0,x1,752,918,680,714,-26,(806,862))
    new=Image.fromarray(B.astype(np.uint8)); put(j,d,v,new.resize((512,512),Image.LANCZOS)); save(sys.argv[2],j,d)
else:
    sys.argv.pop(1)
    j,d=load(sys.argv[1]); M=[m for m in j['meshes'] if m['name']=='boards'] or [j['meshes'][n['mesh']] for n in j['nodes'] if n.get('name')=='boards']; p=M[0]['primitives'][0]; UV,_=acc(j,d,p['attributes']['TEXCOORD_0']); I,_=acc(j,d,p['indices'])
    O=[j['meshes'][n['mesh']]['primitives'][0] for n in j['nodes'] if n.get('name')=='body'][0]; OU,_=acc(j,d,O['attributes']['TEXCOORD_0']); OI,_=acc(j,d,O['indices'])
    v=j['bufferViews'][j['images'][0]['bufferView']]; s=v.get('byteOffset',0); im=Image.open(io.BytesIO(bytes(d[s:s+v['byteLength']]))).convert('L'); w,h=im.size
    def mask(U,I):
        q=Image.new('L',(w,h)); D=ImageDraw.Draw(q)
        for t in I.reshape(-1,3): D.polygon([(U[k,0]*w,U[k,1]*h) for k in t],fill=255)
        return q
    a=np.asarray(mask(UV,I).filter(ImageFilter.MaxFilter(7))).astype(float)/255; b=np.asarray(mask(OU,OI).filter(ImageFilter.MaxFilter(3)))>0; print('shared',(a*b).mean()); a=np.where(b,0,a)
    A=np.asarray(im).astype(float); m=A[a>.5].mean(); g=np.log(float(sys.argv[3])/255)/np.log(m/255); B=255*(A/255)**g; k=A[a>.5]; print('mean',m,'->',float(sys.argv[3]),'gamma',g, 'spread',k.std())
    put(j,d,v,Image.fromarray((A*(1-a)+B*a).astype(np.uint8))); save(sys.argv[2],j,d)
