# The dew bottle made short and stout, darker, with a sling of cord for the belt. From the accepted file (art-tool/models/sw-flask/out).
import sys,io; sys.path.insert(0,'.'); from g import *; from PIL import Image
j,b=load('../../../models/sw-flask/out/sw-flask.glb')
ys=[-.040,-.035,.034,.045,.1055,.1155,.1260]; ny=[-.050,-.044,.040,.047,.066,.0745,.0855]; ks=[1.45,1.45,1.5,1.75,1.75,1.55,1.55]
def bend(v):
    r=v.copy(); k=np.interp(v[:,1],ys,ks); r[:,0]*=k; r[:,2]*=k; r[:,1]=np.interp(v[:,1],ys,ny); return r
for m in j['meshes']:
    p=m['primitives'][0]; i=p['attributes']['POSITION']; a=j['accessors'][i]; v=acc(j,b,i)
    off=np.array(next(n.get('translation',[0,0,0]) for n in j['nodes'] if n.get('mesh')==j['meshes'].index(m)),float)
    w=bend(v+off); 
    nd=next(n for n in j['nodes'] if n.get('mesh')==j['meshes'].index(m))
    if m['name']=='salt' or nd['name']=='salt':
        o=w[:,1].min(); w[:,1]-=o; nd['translation']=[0,float(o),0]
    elif 'translation' in nd: del nd['translation']
    w=w.astype('<f4'); o=j['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0); b[o:o+w.nbytes]=w.tobytes(); a['min']=[float(x) for x in w.min(0)]; a['max']=[float(x) for x in w.max(0)]
# sling: two strands from the neck up to the belt's rope and a loop round it. Its painted cord is the one of the knots.
kn=next(m for m in j['meshes'] if m['name']=='knot3')['primitives'][0]; uv=acc(j,b,kn['attributes']['TEXCOORD_0']); u0,u1=uv.min(0),uv.max(0); print('cord uv',u0,u1)
P=[];U=[];I=[]
def tube(pts,r=.0055,n=5):
    pts=[np.array(p,float) for p in pts]; base=len(P); L=0
    for k,p in enumerate(pts):
        d=unit(pts[min(k+1,len(pts)-1)]-pts[max(k-1,0)]); a=unit(np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0])); c=np.cross(d,a)
        for s in range(n+1): 
            t=2*np.pi*s/n; P.append(p+r*(np.cos(t)*a+np.sin(t)*c)); U.append(u0+(u1-u0)*np.array([.15+.7*(k%2),s/n]))
        if k:
            A=base+(k-1)*(n+1); B=base+k*(n+1)
            for s in range(n): I.extend([A+s,B+s,A+s+1,A+s+1,B+s,B+s+1])
ring=[(.021*np.cos(t),.058,.021*np.sin(t)) for t in np.linspace(0,2*np.pi,7)]; tube(ring,.006)
tube([(.02,.058,0),(.017,.09,.006),(.008,.118,.012),(.0,.132,.02),(0,.142,.036),(0,.136,.052),(-.002,.12,.05),(-.006,.112,.03),(-.012,.10,.012),(-.02,.058,0)])
P=np.array(P,'<f4');U=np.array(U,'<f4');I=np.array(I,'<u2')
def add(arr,t,ct,target):
    while len(b)%4: b.append(0)
    j['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':arr.nbytes,'target':target}); b.extend(arr.tobytes()); a={'bufferView':len(j['bufferViews'])-1,'componentType':ct,'count':len(arr),'type':t}
    if t=='VEC3': a['min']=[float(x) for x in arr.min(0)]; a['max']=[float(x) for x in arr.max(0)]
    j['accessors'].append(a); return len(j['accessors'])-1
at={'POSITION':add(P,'VEC3',5126,34962)}; at['TEXCOORD_0']=add(U,'VEC2',5126,34962); nn=np.tile(np.array([[0,1,0]],'<f4'),(len(P),1)); at['NORMAL']=add(nn,'VEC3',5126,34962)
j['meshes'].append({'name':'sling','primitives':[{'attributes':at,'indices':add(I,'SCALAR',5123,34963),'material':kn['material']}]}); j['nodes'].append({'name':'sling','mesh':len(j['meshes'])-1}); j['scenes'][0]['nodes'].append(len(j['nodes'])-1); print('sling triangles',len(I)//3)
# 'dry': the bottle when it is empty. Under the line of the water it shows the glass from above that line once more, upside down.
fm=next(m for m in j['meshes'] if m['name']=='flask')['primitives'][0]; V=acc(j,b,fm['attributes']['POSITION']); T=acc(j,b,fm['attributes']['TEXCOORD_0']); F=acc(j,b,fm['indices'])[:,0].astype(int).reshape(-1,3); LINE=.004
def flat(v,ref=None):
    a=np.arctan2(v[:,2],v[:,0])
    if ref is not None: a=ref+(a-ref+np.pi)%(2*np.pi)-np.pi
    return np.c_[a,v[:,1]*20]
mid=V[F].mean(1); up=[k for k in range(len(F)) if LINE+.004<mid[k,1]<.036 and np.hypot(mid[k,0],mid[k,2])>.03]; P=[];U=[];I=[]
for k,f in enumerate(F):
    uv=T[f].copy(); v=V[f]
    if mid[k,1]<LINE+.004:
        w=v.copy(); w[:,1]=np.minimum(2*(LINE+.004)-w[:,1],.034); c=w.mean(0); a0=np.arctan2(c[2],c[0]); q=min(up,key=lambda i:np.hypot((np.arctan2(mid[i,2],mid[i,0])-a0+np.pi)%(2*np.pi)-np.pi,(mid[i,1]-c[1])*20)); A=np.c_[flat(V[F[q]],a0),np.ones(3)]
        try: m=np.linalg.solve(A,T[F[q]]); uv=np.c_[flat(w,a0),np.ones(3)]@m; lo,hi=T[F[q]].min(0)-.02,T[F[q]].max(0)+.02; uv=np.clip(uv,lo,hi)
        except np.linalg.LinAlgError: uv=np.repeat(T[F[q]].mean(0)[None],3,0)
    I+= [len(P),len(P)+1,len(P)+2]; P+=list(v); U+=list(uv)
P=np.array(P,'<f4');U=np.array(U,'<f4');I=np.array(I,'<u2'); at={'POSITION':add(P,'VEC3',5126,34962),'TEXCOORD_0':add(U,'VEC2',5126,34962),'NORMAL':add(np.tile(np.array([[0,1,0]],'<f4'),(len(P),1)),'VEC3',5126,34962)}
j['meshes'].append({'name':'dry','primitives':[{'attributes':at,'indices':add(I,'SCALAR',5123,34963),'material':fm['material']}]}); j['nodes'].append({'name':'dry','mesh':len(j['meshes'])-1}); j['scenes'][0]['nodes'].append(len(j['nodes'])-1)
# picture: old glass between the lamp's iron and the ropes, the lights kept small
im=j['images'][0]; v=j['bufferViews'][im['bufferView']]; o=v.get('byteOffset',0); pic=Image.open(io.BytesIO(bytes(b[o:o+v['byteLength']]))).convert('RGB'); x=np.asarray(pic).astype(float)/255; l=x.mean(2,keepdims=True); print('mean before',l.mean())
g=np.where(l<.72,l*.78,.5616+(l-.72)*1.1); y=np.clip(g*np.array([1.02,1.0,.95]),0,1); out=io.BytesIO(); Image.fromarray((y*255).round().astype('uint8')).save(out,'JPEG',quality=90,subsampling=0); data=out.getvalue()
assert o+v['byteLength']<=len(b); 
if len(data)<=v['byteLength']: b[o:o+len(data)]=data; v['byteLength']=len(data)
else:
    while len(b)%4: b.append(0)
    v['byteOffset']=len(b); v['byteLength']=len(data); b.extend(data)
save('sw-flask.glb',j,b); print('bytes',len(b))
