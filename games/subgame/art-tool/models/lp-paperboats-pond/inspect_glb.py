import numpy as np,struct,json,os,io
names='pad padFlower pebbles rock lantern goal cap dream'.split()
def read(path):
    b=open(path,'rb').read()
    ln=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:20+ln])
    base=28+ln
    def data(idx):
        v=j['bufferViews'][idx]
        p=base+v.get('byteOffset',0)
        return b[p:p+v['byteLength']]
    def acc(idx):
        a=j['accessors'][idx]
        n={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']]
        t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        ar=np.frombuffer(data(a['bufferView']),dtype=t,count=n*a['count'],offset=a.get('byteOffset',0)).reshape(-1,n)
        if a.get('normalized'):ar=ar/np.iinfo(ar.dtype).max
        return ar
    obs={}
    for o in j['nodes']:
        m=j['meshes'][o['mesh']]
        p=m['primitives'][0]
        obs[o['name']]=({k:acc(i) for k,i in p['attributes'].items()},acc(p['indices']).reshape(-1,3),j['materials'][p['material']]['name'])
    return j,obs,data(j['images'][0]['bufferView']) if 'images' in j else None
def connected(v,f):
    _,idx=np.unique(np.round(v,6),axis=0,return_inverse=True)
    a=idx[f]
    par=np.arange(idx.max()+1)
    while True:
        q=par[a]
        if (q.max(1)==q.min(1)).all():break
        np.minimum.at(par,q,q.min(1)[:,None])
        par=par[par]
    return [f[par[a[:,0]]==i] for i in np.unique(par[a[:,0]])]
def sRGB(c):
    return 255*np.where(c<=0.0031308,12.92*c,1.055*np.power(c,1/2.4)-.055)
def view(obs,angle,tilt,w,h,tex=None,bg=(208,226,229),margin=.92):
    from PIL import Image
    a,b=np.radians([angle,tilt])
    z=np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)])
    x=np.array([np.cos(a),0,-np.sin(a)])
    R=np.array([x,-np.cross(z,x),z]).T
    vs=np.concatenate([d['POSITION'] for d,t,m in obs.values()])@R
    scale=min(w/np.ptp(vs[:,0]),h/np.ptp(vs[:,1]))*margin
    off=np.array([w,h,0])*.5-(vs.max(0)+vs.min(0))*.5*scale
    im=np.zeros((h,w,3),'uint8')+np.uint8(bg)
    depth=np.full((h,w),-1.e6)
    for d,t,m in obs.values():
        v=d['POSITION']@R*scale+off
        attrs=sRGB(d['COLOR_0'][:,:3]) if tex is None else d['TEXCOORD_0']*tex.shape[0]
        for ids in t:
            p=v[ids]
            x1,y1=np.maximum([0,0],np.floor(p.min(0)[:2]).astype(int))
            x2,y2=np.minimum([w,h],np.ceil(p.max(0)[:2]).astype(int)+1)
            if x1>=x2 or y1>=y2:continue
            (a,b,_),(c,e,_)=p[1:]-p[0]
            det=a*e-b*c
            if abs(det)<1.e-7:continue
            u=np.arange(x1,x2)-p[0,0]
            r=np.arange(y1,y2)[:,None]-p[0,1]
            s=(u*e-r*c)/det
            g=(r*a-u*b)/det
            dep=p[0,2]*(1-s-g)+p[1,2]*s+p[2,2]*g
            local=depth[y1:y2,x1:x2]
            mask=(s>=-1.e-6)&(g>=-1.e-6)&(s+g<=1.000001)&(dep>local)
            if mask.any():
                local[mask]=dep[mask]
                co=np.column_stack([(1-s-g)[mask],s[mask],g[mask]])@attrs[ids]
                if tex is not None:co=tex[co[:,1].astype(int),co[:,0].astype(int)]
                im[y1:y2,x1:x2][mask]=np.clip(co,0,255)
    return Image.fromarray(im)
if __name__=='__main__':
    from PIL import Image
    import sys
    which=sys.argv[1] if len(sys.argv)>1 else 'refs'
    result=Image.new('RGB',(1680,1830),(208,226,229))
    for i,n in enumerate(names):
        if not os.path.exists(which+"/"+n+".glb"):continue
        j,obs,tex=read(which+'/'+n+'.glb')
        if tex:tex=np.array(Image.open(io.BytesIO(tex)))
        print(n)
        for obj,(d,t,m) in obs.items():
            v=d['POSITION']
            parts=connected(v,t)
            print(obj,m,len(parts),len(t))
            for f in sorted(parts,key=len,reverse=True):
                ext=v[f.ravel()]
                c=sRGB(d['COLOR_0'][f.ravel()].mean(0)[:3]).astype(int) if tex is None else ''
                print(len(f),np.round(ext.min(0),3),np.round(ext.max(0),3),c)
        for k,(a,b) in enumerate([(0,18),(148,45)]):
            w,h=420,450
            y=i//2*450
            x=i%2*840+k*w
            if n in ['lantern','goal']:
                x=[0,460,830,830][(i-4)*2+k]
                w=[460,370,850,850][(i-4)*2+k]
                if n=='goal':h=240;y+=k*240
            if i>5:y+=30
            result.paste(view(obs,a,b,w*2,h*2,tex).resize((w,h),Image.Resampling.LANCZOS),(x,y))
    result.save('tmp/'+which+'.png')
