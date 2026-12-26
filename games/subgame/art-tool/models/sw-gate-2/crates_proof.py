"""Compare the two exported meshes at eye level with a fixed focal length.
Run node blender.mjs make.py -- crates-near crates-proof with the accepted
sw-crates.glb saved as tmp/original-crates.glb.
"""
from pathlib import Path
import json
import numpy as np

def load_mesh(filename,material):
    import bpy
    data=Path(filename).read_bytes()
    n=int.from_bytes(data[12:16],'little')
    gltf=json.loads(data[20:20+n])
    binary=memoryview(data)[n+28:]
    def stream(i):
        v=gltf['bufferViews'][i]
        return binary[v['byteOffset']:][:v['byteLength']]
    assert stream(gltf['images'][0]['bufferView'])==Path('tmp/set.jpg').read_bytes()
    prim=gltf['meshes'][0]['primitives'][0]
    def array(i,dtype,k):
        return np.frombuffer(stream(gltf['accessors'][i]['bufferView']),dtype).reshape(-1,k)
    p=array(prim['attributes']['POSITION'],'<f4',3)[:,[0,2,1]]
    p[:,1]*=-1
    uv=array(prim['attributes']['TEXCOORD_0'],'<f4',2).copy()
    uv[:,1]=1-uv[:,1]
    f=array(prim['indices'],'<u2',3)
    m=bpy.data.meshes.new('comparison')
    m.from_pydata(p.tolist(),[],f.tolist())
    m.update()
    m.uv_layers.new().data.foreach_set('uv',uv[f].ravel())
    m.materials.append(material)
    return m

def compare(scene,cam,material,place,render,clear):
    from mathutils import Matrix, Vector
    meshes=[load_mesh(p,material) for p in ('tmp/original-crates.glb','out/sw-crates.glb')]
    cam.data.type='PERSP'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    cam.data.lens=30
    scene.cycles.samples=4
    center=Vector((0,.02,.74))
    for i,(x,y) in enumerate(((0,-1),(-1,0),(0,1),(1,0))):
        for d in [3,8]:
            radius=(d*d-.98**2)**.5
            eye=center+Vector((x*radius,y*radius,.98))
            cam.matrix_world=Matrix.Translation(eye)@(center-eye).to_track_quat('-Z','Y').to_matrix().to_4x4()
            for j,m in enumerate(meshes):
                place(m,Matrix.Identity(4))
                render('freight-%d-%d-%d'%(i,d,j),768,768)
                clear()

def layout():
    from PIL import Image, ImageDraw, ImageFont
    paper='#e5e0d6'
    ink='#37312d'
    muted='#70665a'
    w,h=1170,1096
    img=Image.new('RGB',(w,h),paper)
    dr=ImageDraw.Draw(img)
    def label(x,y,txt,size,color=ink,anchor='mm'):
        dr.text((x,y),txt,fill=color,font=ImageFont.load_default(size=size),anchor=anchor)
    label(17,21,'sw-crates',21,anchor='lm')
    for x,d in [(430,3),(988,8)]:
        label(x,21,str(d)+' m',20)
    for x,j in [(250,0),(610,1),(897,0),(1079,1)]:
        label(x,49,['OLD   /   240 tris','NEW   /   160 tris'][j],15,muted)
    dr.line((806,8,806,h-12),fill='#bcb4a8')
    top=67
    paths=[]
    for i,side in enumerate(('Front','Left','Back','Right')):
        height=(231,275,231,275)[i]
        cy=top+height//2
        dr.line((14,top,w-14,top),fill='#bcb4a8' if i==0 else '#cec7ba')
        label(17,cy,side,16,muted,anchor='lm')
        for d,x0,step in [(3,250,360),(8,897,182)]:
            pair=[]
            for j in range(2):
                p=Path('tmp/freight-%d-%d-%d.png'%(i,d,j))
                paths.append(p)
                pair.append(Image.open(p).convert('RGBA').resize((360,360),Image.Resampling.LANCZOS))
            # One translation per pair keeps silhouette differences measurable.
            a,b,c,e=pair[0].getchannel('A').getbbox()
            for j,im in enumerate(pair):
                img.paste(im,(x0+step*j-(a+c)//2,cy-(b+e)//2),im.getchannel('A'))
        top+=height
    img.save('tmp/crates.png')
    for path in paths:path.unlink()

if __name__=='__main__':layout()
