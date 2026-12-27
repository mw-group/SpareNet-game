"""Bake the reference pole-target rig into its original glTF bind frames.
Preserve every byte through the end of the last static buffer view."""
from asset import *
from steps import action, bones, rest, END, FLIGHTS, PHASE
from mathutils import Matrix
from bake import writeglb

def quaternion(r):
    q=Matrix(r).to_quaternion()
    return np.array((q.x,q.y,q.z,q.w))
def ortho(m):
    u,_,v=np.linalg.svd(m)
    return u@v
def bake():
    a=Asset(SRC)
    g=a.g
    assert set(a.names)==set(bones)
    first=min(s[p] for c in g['animations'] for s in c['samplers'] for p in ('input','output'))
    cut=g['accessors'][first]['bufferView']
    buf=bytearray(a.buf[:g['bufferViews'][cut]['byteOffset']])
    g['animations']=[];del g['accessors'][first:];del g['bufferViews'][cut:]
    def access(data,kind):
        values=np.array(data,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=values.nbytes))
        buf.extend(values.tobytes())
        desc=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(values),componentType=5126)
        if kind=='SCALAR':desc.update(min=[float(values.min())],max=[float(values.max())])
        g['accessors'].append(desc)
        return len(g['accessors'])-1
    axes={k:C.T@ortho(r[:3,:3]) for k,r in zip(a.names,a.rest)}
    for name in CLIPS:
        # Finer timing through IK reversals and the splice.
        times=np.unique(np.r_[np.arange(0,END+.01,.25),.0625,END-.0625,
            [(x-PHASE[name])%END for spans in FLIGHTS[name].values() for start,end,_ in spans for p in (start,end) for x in [p-.125,p+.125]]])
        poses=[action(name,t) for t in times]
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        src=access(times/30,'SCALAR')
        def channel(i,path,data):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
            anim['samplers'].append(dict(input=src,output=access(data,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,i in zip(a.names,a.j):
            parent,head,_=bones[n];node=g['nodes'][i]
            base=np.array(node.get('translation',[0.,0,0]))
            r=rotation(node.get('rotation',[0,0,0,1]))
            loc=[];rot=[]
            for f in poses:
                if parent:
                    origin,A=f.d[parent]
                    point,B=f.d[n]
                    loc.append(base+axes[parent].T@(A.T@(point-origin)-(head-rest[parent][0])))
                    q=quaternion(r@axes[n].T@A.T@B@axes[n])
                else:
                    loc.append(base)
                    q=np.array(node['rotation'])
                if rot and q@rot[-1]<0:q=-q
                rot.append(q)
            # Center the seam tangent on the same pose. All tracks use LINEAR.
            delta=(loc[1]-loc[-2])*.5
            loc[1]=loc[0]+delta;loc[-2]=loc[0]-delta
            delta=(rot[1]-rot[-2])*.5
            delta-=rot[0]*(delta@rot[0])
            for j,s in [(1,1),(-2,-1)]:
                q=rot[0]+s*delta
                rot[j]=q/np.linalg.norm(q)
            assert np.linalg.norm(rot[-1]-rot[0])<1e-6
            loc[-1]=loc[0];rot[-1]=rot[0]
            channel(i,'rotation',rot)
            if n in ['root','hips','legL','legR']:channel(i,'translation',loc)
            else:assert np.max(np.abs(loc-base))<1e-6
        print('Baked',name,len(times),'samples',len(anim['channels']),'channels')
    writeglb(g,buf,OUT)
