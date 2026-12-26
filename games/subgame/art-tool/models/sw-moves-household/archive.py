"""Bake the Blender control rig to complete, linear, local-space TRS tracks.
Leave the source scene and all buffers before the first time accessor untouched.
"""
from choreography import *
from ledger import load,tracks,src,dst,duration
from mathutils import Matrix,Vector
import struct,json
def bake():
    g,old=load(src)
    original={a['name']:tracks(g,old,a)[1] for a in g['animations']}
    start=min(s['input'] for a in g['animations'] for s in a['samplers'])
    first=g['accessors'][start]['bufferView']
    buf=bytearray(old[:g['bufferViews'][first]['byteOffset']])
    g['animations']=[];g['accessors']=g['accessors'][:start];g['bufferViews']=g['bufferViews'][:first]
    def add(a,time=False):
        a=np.asarray(a,dtype='<f4')
        assert np.all(np.isfinite(a))
        idx=len(g['accessors'])
        x={'bufferView':len(g['bufferViews']),'componentType':5126,'count':len(a),'type':'SCALAR' if time else 'VEC'+str(a.shape[1])}
        if time:x.update(min=[float(a[0])],max=[float(a[-1])])
        g['accessors'].append(x)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        return idx
    arm=bind([])
    local={b.name:b.parent.matrix_local.inverted()@b.matrix_local for b in arm.data.bones if b.parent}
    node={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    assert set(node)==set(bones)
    baked={};contact={}
    for name,end in duration.items():
        times=np.array(sorted(set(list(range(end+1))+extras.get(name,[]))),float)
        channel={(n,k):[] for n in bones for k in ['translation','rotation','scale']}
        contact[name]=[]
        for frame in times:
            f=choreograph(name,frame)
            contact[name].append(f.planted)
            controls(arm,f)
            for n in bones:
                if n=='root':
                    for k in ('translation','rotation','scale'):channel[n,k].append(original['idle'][n,k][0])
                    continue
                b=arm.pose.bones[n]
                # A glTF joint inherits the local axes of its parent.
                loc=local[n]@b.location
                q=local[n].to_quaternion()@b.rotation_quaternion
                q.normalize()
                channel[n,'translation'].append(tuple(loc))
                channel[n,'rotation'].append((q.x,q.y,q.z,q.w))
                channel[n,'scale'].append(tuple(b.scale))
        a=dict(name=name,channels=[],samplers=[])
        g['animations'].append(a)

        for (n,k),samples in channel.items():
            v=np.array(samples)
            def at(which):
                if isinstance(which,str):return original[which][n,k][0]
                ref,fr=which
                return baked[ref][1][n,k][np.where(baked[ref][0]==fr)[0][0]]
            if name.startswith('limp'):v[-1]=v[0]
            else:
                left,right=bookends.get(name,('idle','idle'))
                if left:v[0]=at(left)
                if right:v[-1]=at(right)
            if k=='rotation':
                for i in range(1,len(v)):
                    if v[i]@v[i-1]<0:v[i]*=-1
            if name.startswith('limp'):
                dv=(v[1]-v[-2])*.5
                if k=='rotation':
                    dv-=np.dot(v[0],dv)*v[0]
                    c=v[0]*np.sqrt(max(0,1-dv@dv))
                else:c=v[0]
                v[1]=c+dv;v[-2]=c-dv
            channel[n,k]=v
        from refine import lock
        times,channel,contact[name]=lock(name,times,channel,contact[name],bones)
        time=add(times/30,True)
        for (n,k),v in channel.items():
            a['channels'].append({'sampler':len(a['samplers']),'target':{'node':node[n],'path':k}})
            a['samplers'].append({'input':time,'output':add(v),'interpolation':'LINEAR'})
        baked[name]=(times,channel)
        print('Baked',name,len(times),'samples')
    g['buffers'][0]['byteLength']=len(buf)
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    with open(dst,'wb') as fp:fp.write(struct.pack('<4sIII4s',b'glTF',2,len(doc)+28+len(buf),len(doc),b'JSON')+doc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    json.dump(contact,open('tmp/plants.json','w'))
