"""Independent checks on the exported GLBs. Works with standard numpy and Pillow."""
from pathlib import Path
import hashlib,io,struct,json,math
import numpy as np
from PIL import Image,ImageDraw
from collections import Counter
imbytes=[]
def read(k):
    f=Path('out',k+'.glb').read_bytes()
    magic,ver,length,jslen,t=struct.unpack_from('<4sIII4s',f)
    assert ver==2 and magic==b'glTF' and len(f)==length
    g=json.loads(f[20:20+jslen]);buf=f[28+jslen:]
    def chunk(j):
        v=g['bufferViews'][j];offset=v['byteOffset']
        return buf[offset:offset+v['byteLength']]
    P,N,T,J=[np.frombuffer(chunk(i),dtype='<u2' if i==3 else '<f4').reshape(-1,2 if i==2 else 3) for i in range(4)]
    assert g['materials'][0]['name']=='set' and len(g['materials'])==1 and g['meshes'][0]['name']=='hard'
    assert len(g['meshes'])==1 and list(g['meshes'][0]['primitives'][0]['attributes'])==['POSITION','NORMAL','TEXCOORD_0']
    assert T.min()>=0 and T.max()<=1
    imbytes.append(hashlib.sha256(chunk(4)).hexdigest())
    texture=Image.open(io.BytesIO(chunk(4)))
    assert texture.format=='JPEG' and texture.size==(1024,1024)
    P=P.astype(float)[:,[0,2,1]]*[1,-1,1]
    N=N[:,[0,2,1]]*[1,-1,1]
    return P[J],N[J[:,0]],T[J]*1024,np.asarray(texture.convert('L'))
def crossing(P):
    E=np.vstack([P[:,[0,1]],P[:,[1,2]],P[:,[2,0]]])
    A,B,C=P.transpose((1,0,2))
    lo,hi=P.min(1),P.max(1)
    j,k=np.nonzero(((E.max(1)[:,None,:]>=lo)&(E.min(1)[:,None,:]<=hi)).all(axis=2))
    e1=B[k]-A[k];e2=C[k]-A[k]
    p,q=E[j].transpose((1,0,2))
    h=np.cross(q-p,e2)
    def dot(u,v):return np.einsum('ij,ij->i',u,v)
    d=dot(e1,h)
    g=np.cross(p-A[k],e1)
    with np.errstate(invalid='ignore',divide='ignore'):
        u=dot(p-A[k],h)/d;v=dot(q-p,g)/d;t=dot(e2,g)/d
        ok=(abs(d)>1e-9)&(t>1e-5)&(t<1-1e-5)&(u>1e-5)&(v>1e-5)&(u+v<1-1e-5)
    return np.unique(np.round(p[ok]+(q-p)[ok]*t[ok,None],4),axis=0)
def sample(obj):
    P,N,T,I=obj
    a=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
    b=np.linalg.norm(a,axis=1)
    assert ((a*N).sum(1)>0).all()
    dens=np.sqrt(np.abs(np.linalg.det(T[:,1:]-T[:,:1]))/b)
    assert dens.min()>=100-1e-3,dens.min()
    W=np.random.default_rng(1).dirichlet([1]*3,128)
    tex0=W@T
    L=I[tex0[:,:,1].astype(int),tex0[:,:,0].astype(int)].mean(1)
    return round(np.average(L,weights=b)),round(100*b[dens<99.7].sum()/b.sum()),round(b.sum()/2,2)
def view(a,b):
    t=math.radians(a);u=math.radians(b)
    return np.array([[math.cos(t),-math.sin(t),0],[math.sin(t)*math.sin(u),math.cos(t)*math.sin(u),math.cos(u)]]).T
def ratio(A,B,R):
    p,q=A@R,B@R
    total=np.concatenate([p,q],0).reshape(-1,2)
    a=total.min(0)
    d=total.max(0)-a
    if min(d)<.005:return 100
    s=500/d.max()
    def mask(m):
        im=Image.new('1',tuple((d*s+3).astype(int)))
        draw=ImageDraw.Draw(im)
        for f in np.round((m-a)*s).astype(int).reshape(-1,6):
            draw.polygon(f.tolist(),fill=1)
        return np.asarray(im)
    i,j=mask(p),mask(q)
    return round(100*(i&j).sum()/max(1,(i|j).sum()))
def check_links(P,far):
    # Weld by position across hard normals, then inspect each connected surface.
    def topology(T):
        verts,faces=np.unique(T.reshape(-1,3),axis=0,return_inverse=True)
        faces=faces.reshape(-1,3)
        adjacency=[set() for p in verts]
        directions=Counter()
        for f in faces:
            for i,j in zip(f,np.roll(f,-1)):
                adjacency[i].add(j)
                directions[(i,j)]+=1
        assert max(directions.values())==1
        missing=[(a,b) for a,b in directions if (b,a) not in directions]
        assert len(missing)==(8 if far else 12)
        height=verts[:,2].max()
        assert all(verts[i,2]==verts[j,2] and verts[i,2] in (0,height) for i,j in missing)
        seen=set();shells=[]
        for i in range(len(verts)):
            if i in seen:continue
            group=set()
            work=[i]
            while work:
                j=work.pop()
                if j not in group:
                    group.add(j)
                    work.extend(adjacency[j])
            seen.update(group)
            select=np.isin(faces[:,0],list(group))
            Q=T[select]
            # Each complete link is a closed genus-one surface. An end is a
            # half tube with two boundary loops. Both have Euler number zero.
            E={tuple(sorted((a,b))) for a,b in directions if a in group}
            assert len(group)-len(E)+len(Q)==0
            A,B,C=Q.transpose((1,0,2))
            # End cuts are horizontal so the XY flux still tests orientation.
            assert (np.cross(B-A,C-A)[:,:2]*(A+B+C)[:,:2]).sum()>0
            shells.append(Q)
        return sorted(shells,key=lambda t:t[:,:,2].min())
    assert np.allclose(P.min((0,1)),[-.158,-.151,0] if far else [-.16,-.16,0])
    assert np.allclose(P.max((0,1)),[.158,.151,2] if far else [.16,.16,2])
    shells=topology(P)
    assert len(shells)==(1 if far else 5)
    two=np.concatenate([P,P+[0.,0.,2.]])
    assert len(topology(two))==(1 if far else 9)
    assert not len(crossing(two))
    if not far:
        assert [len(t) for t in shells]==[22,32,40,32,22]
        for j,Q in enumerate(shells):
            span=np.ptp(Q.reshape(-1,3),axis=0)
            assert np.allclose(span[:2],[.092,.32] if j%2 else [.32,.092])
        # Match the final complete link used by the presentation.
        ring=read('sw-ladle')[0]
        imbytes.pop()
        assert not len(crossing(np.concatenate([ring,shells[1]+[.006,0,1.889]])))

def check_casts(name,P):
    # Check the six independent plinths after the glTF vertex splits.
    n=int(name[7])
    for slot,x in enumerate([-3,-1.8,-.6,.6,1.8,3]):
        T=P[abs(P.mean(1)[:,0]-x)<.6]
        assert abs(T[:,:,0]-x).max()<=.45001 and abs(T[:,:,1]).max()<=.30001
        assert T[:,:,2].min()==0 and T[:,:,2].max()<=.85001
        V,F=np.unique(T.reshape(-1,3),axis=0,return_inverse=True)
        F=F.reshape(-1,3)
        edges=Counter((i,j) for f in F for i,j in zip(f,np.roll(f,-1)))
        assert all(count==1 and edges[j,i]==1 for (i,j),count in edges.items())
        A,B,C=T.transpose((1,0,2))
        assert (np.cross(B-A,C-A)*A).sum()>0
        if slot==4 and n<=2 and '-far' not in name:
            # Three tunnels between the four feet, two openings in the back.
            assert len(V)-len(edges)//2+len(T)==2-2*5
        if slot==5:
            assert len(V)-len(edges)//2+len(T)==2

def verify():
    imbytes.clear()
    report=json.load(open('tmp/counts.json'))
    result={}
    for k,v in report.items():
        if k.endswith('-far'):continue
        a=read(k);b=read(k+'-far')
        for name,obj in [(k,a),(k+'-far',b)]:
            assert len(obj[0])==report[name][0]<=report[name][1]
            if k in ['sw-six-1','sw-six-2','sw-six-3']:check_casts(name,obj[0])
            cross=crossing(obj[0])
            assert not len(cross),(name,cross[:7])
        A,B=a[0],b[0]
        if k in ['sw-chain','sw-trim','sw-groove']:
            axis={'sw-chain':2,'sw-trim':0,'sw-groove':1}[k]
            def seam(P):
                p=P.reshape(-1,3)
                return [np.unique(np.delete(p[p[:,axis]==z],axis,1),axis=0) for z in [p[:,axis].min(),p[:,axis].max()]]
            start,end=seam(A)
            fstart,fend=seam(B)
            if k=='sw-chain':
                # The requested unchanged eight-triangle distant strip has a
                # different profile. Verify both repeated seams independently.
                assert np.array_equal(start,end) and np.array_equal(fstart,fend)
                check_links(A,False)
                check_links(B,True)
            else:
                assert all(np.array_equal(start,j) for j in [end,fstart,fend]),k
        dirs=[(0,0),(90,0),(0,90),(45,17),(-45,30),(10,35),(90,-25),(0,-27),(135,35)]
        val=[ratio(A,B,view(x,y)) for x,y in dirs]
        if k=='sw-chain':val.pop(2)
        s,t=sample(a),sample(b)
        result[k]=[s,t,val]
        print(k,'Y / % <100 / area',s,t,'IoU',val)
    assert len(imbytes)==28 and len(set(imbytes))==1
    Path('tmp/checks.json').write_text(json.dumps(result))
    print('Identical embedded JPEG',len(imbytes),imbytes[0])
if __name__=='__main__':verify()
