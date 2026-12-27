"""Read and inspect exports without Blender data. Orthographic near/far silhouette checks."""
import json,struct,io
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from collections import Counter
import math
def load(path):
    glb=path.read_bytes()
    header=struct.unpack_from('<4s4I',glb)
    js=json.loads(glb[20:20+header[3]])
    data=memoryview(glb)[28+header[3]:]
    def view(i):
        b=js['bufferViews'][i];return data[b['byteOffset']:b['byteOffset']+b['byteLength']]
    def read(i):
        a=js['accessors'][i];return np.frombuffer(view(a['bufferView']),dtype='<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    mesh=js['meshes'][0]
    p=mesh['primitives'][0];att=p['attributes']
    assert set(att)=={'POSITION','NORMAL','TEXCOORD_0'}
    assert js['materials'][0]['name']=='set' and mesh['name']=='hard' and len(js['materials'])==len(js['meshes'])==1
    xyz=read(att['POSITION'])[:,[0,2,1]]*[1,-1,1]
    faces=read(p['indices']).reshape(-1,3)
    uv=read(att['TEXCOORD_0'])[faces]*1024
    coords=xyz[faces]
    assert bytes(view(js['images'][0]['bufferView']))==Path('paint/set.jpg').read_bytes()
    return coords,uv

def analyse(points,uv):
    xy=uv[:,1:]-uv[:,:1]
    xyz=points[:,1:]-points[:,:1]
    areas=np.linalg.norm(np.cross(xyz[:,0],xyz[:,1]),axis=1)*.5
    assert areas.min()>1e-9
    A=np.linalg.pinv(xy)@xyz
    scale=np.linalg.svd(A,compute_uv=False)
    ratio=scale[:,0]/scale[:,1]
    density=1/scale[:,0]
    bary=np.random.default_rng(2579).dirichlet([1]*3,1024)
    pt=bary@uv
    rgb=tex[pt[:,:,1].astype(int),pt[:,:,0].astype(int)].mean(axis=1)
    mean=np.average(rgb,axis=0,weights=areas)
    return mean,(areas[ratio>1.501].sum()/areas.sum()*100,areas[density<99.99].sum()/areas.sum()*100),np.where((ratio>1.501)|(density<99.99))[0]
def overlap(c,d,az,el):
    az=math.radians(az);el=math.radians(el)
    q=np.array([[math.cos(az),-math.sin(az),0],[math.sin(el)*math.sin(az),math.sin(el)*math.cos(az),math.cos(el)]])
    a,b=c@q.T,d@q.T
    r=np.vstack((a,b))
    xy=r.min((0,1)); s=500/np.ptp(r,axis=(0,1)).max()
    def mask(arr):
        img=Image.new('1',(508,508));draw=ImageDraw.Draw(img)
        for f in (arr-xy)*s+3:draw.polygon(f.flatten().tolist(),1)
        return np.asarray(img)
    m,n=mask(a),mask(b)
    return round((m&n).sum()/(m|n).sum()*100)
budgets={'ironsteps':(400,90),'irongallery':(120,44),'felt':(60,12),'strawmat':(60,12),'bareboards':(90,18),'flower':(180,36),'pad-a':(80,16),'pad-b':(80,16),'pad-c':(80,16),'hatch':(160,32),'hatchleaf':(90,18)}
if __name__=='__main__':
    tex=np.asarray(Image.open('paint/set.jpg'))
    report={}
    assert len(list(Path('out').glob('*.glb')))==22
    for name,budget in budgets.items():
        entry=[]
        for far in range(2):
            key='sw-'+name+('-far' if far else '')
            c,uv=load(Path('out/'+key+'.glb'))
            if not far:near=c
            assert len(c)<=budget[far],key
            mean,stats,bad=analyse(c,uv)
            entry.append(dict(name=key,tris=len(c),mean=mean.tolist(),min=c.min((0,1)).tolist(),max=c.max((0,1)).tolist(),bad=bad.tolist()))
            print('%23s %3d'%(key,len(c)),np.round(np.ptp(c,axis=(0,1)),3),'mean',np.round(mean,1),'uv %',np.round(stats,1))
        angles=[(0,0),(90,0),(0,90),(45,0),(-45,0),(25,25),(120,40),(-45,15),(90,15)]
        sim=[overlap(near,c,*a) for a in angles]
        print('     IoU',sim)
        report[name]={'details':entry,'iou':sim}
    json.dump(report,open('tmp/report.json','w'),indent=1)

