"""Low-poly surface construction. Coordinates in the drawings are millimetres.
All product meshes are oriented and welded as one skin before the material split.
The charts in 'regions' have a 6 px paint bleed on all four sides.
"""
import os, math
from math import sin,cos,pi,atan2,hypot
from collections import defaultdict
import bpy, bmesh, numpy as np
from mathutils import Vector,geometry
TAU=2*pi
regions={
 'jar':(0,0,768,252),'drips':(0,252,768,392),'seal':(768,0,1024,256),
 'sole':(768,256,896,392),'stub':(896,256,1024,392),
 'key':(0,392,300,976),'rim':(0,976,300,1024),
 'paper':(300,392,600,744),'planks':(300,744,600,1024),
 'window':(600,392,727,682),'glow':(727,392,806,682),'roof':(806,392,1024,592),
 'link':(806,592,926,682),'stone':(926,592,1024,682),
 'stem':(600,682,838,1024),'skirt':(838,682,1024,836),
 'rod':(838,836,930,1024),'brim':(930,836,1024,1024)
}
tiles={}
def tile(name):
    def reg(f): tiles[name]=f;return f
    return reg
def chart(name,u,v):
    x,y,X,Y=regions[name]
    assert -0.001<=u<=1.001 and -0.001<=v<=1.001,(name,u,v)
    return ((x+6+u*(X-x-12))/1024,1-(Y-6-v*(Y-y-12))/1024)

def loadpaint(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h,w,4)[::-1,:,:3]*255.
def savepixels(path,a,jpg=False):
    h,w=a.shape[:2];sc=bpy.context.scene
    im=bpy.data.images.new('pigment',width=w,height=h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),np.float32)
    rgba[:,:,:3]=np.clip(a[::-1],0,255)/255.
    im.pixels.foreach_set(rgba.ravel())
    sc.render.image_settings.file_format='JPEG' if jpg else 'PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    sc.view_settings.view_transform='Raw'
    sc.render.dither_intensity=0.
    im.save_render(filepath=os.path.abspath(path),scene=sc)
    bpy.data.images.remove(im)
def atlas(ss=2):
    global sw,fin
    sw=loadpaint('swatches.png')
    fin=loadpaint('finishes.png')
    a=np.zeros((1024,1024,3),np.float32)+[61,34,39]
    for name,func in tiles.items():
        x,y,X,Y=regions[name];w=X-x;h=Y-y
        v,u=np.mgrid[0:h*ss,0:w*ss].astype(float)
        u=cl(((u+.5)/ss-6)/(w-12))
        v=cl(1-((v+.5)/ss-6)/(h-12))
        arr=func(u,v)
        assert arr.shape==(ss*h,ss*w,3),name
        a[y:Y,x:X]=arr.reshape(h,ss,w,ss,3).mean((1,3))
    savepixels('tmp/chandlery.jpg',a,True)
    print('Baked charts:',list(tiles))
    return os.path.abspath('tmp/chandlery.jpg')
def sample(name,u,v,trim=.008):
    # v ascends in the drawing. Bilinear sample of a source swatch.
    i='label candle letter oak glass wax gold blue'.split().index(name)
    img=sw if i<4 else fin
    x=cl(u)*(1-2*trim)+trim;y=(1-cl(v))*(1-2*trim)+trim
    X=(i%2+x)*img.shape[1]/2-.5;Y=((i//2)%2+y)*img.shape[0]/2-.5
    ix=X.astype(int);iy=Y.astype(int)
    return mix(mix(img[iy,ix],img[iy,ix+1],X-ix),mix(img[iy+1,ix],img[iy+1,ix+1],X-ix),Y-iy)
def cl(t):return np.clip(t,0.,1.)
def cc(t):return np.asarray(t)[...,None]
def mul(val,col):return cc(val)*np.array(col)
def mix(a,b,t):return np.asarray(a)*(1-cc(t))+np.asarray(b)*cc(t)
def smooth(t):
    q=cl(t);return q*q*(3-2*q)
def ga(d,width):return np.exp(-np.square(d/width))
def ramp(t,stops):
    at,co=zip(*stops)
    return np.stack([np.interp(t,at,x) for x in zip(*co)],axis=-1)
def wave(a):return .5+.5*np.sin(a)
def speck(x,y):
    return np.sin(19*x+7*y)*np.cos(33*y-9*x)+.48*np.sin(104*x+32*y)*np.sin(91*y)+.32*np.cos(162*x+90*y)+.2*np.cos(275*y-133*x)
def dist(x,y,path,loop=False):
    d=x*0+1e9
    for (a,b),(c,e) in zip(path,path[1:]+path[:int(loop)]):
        t=cl(((x-a)*(c-a)+(y-b)*(e-b))/max(.000001,(c-a)**2+(e-b)**2))
        d=np.minimum(d,(x-a-(c-a)*t)**2+(y-b-(e-b)*t)**2)
    return np.sqrt(d)
def curve(*p,n=12):
    p=np.array(p)
    return [tuple((1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]) for t in np.linspace(0,1,n)]
def flame(c,x,y,s=1):
    # Inlaid flame drawn from the centre of the die, with recessed edges.
    fx=x/s*.36+.504;fy=y/s*.525+.537
    pix=sample('wax',fx,fy)
    valid=cl((.53-abs(x/s))*25)*cl((.53-abs(y/s))*25)
    k=smooth((pix[:,:,1]-45)/40)*valid
    return mix(c,pix*1.12,k)
def button(c,x,y,r):
    a=x/r;b=y/r;d=np.hypot(a,b)
    c=c*cc(1-.65*ga(d+.14*b,1.2))
    metal=ramp(d-.08*b,[(0,(255,208,107)),(.72,(164,74,25)),(.83,(89,38,24)),(.91,(241,155,63)),(1.03,(55,19,15))])
    metal+=mul(ga(np.hypot(a+.26,b-.41),.27),[83,125,140])
    return mix(c,metal,smooth((1.08-d)*16))
def fillet(c,d,w,gain=1):
    # Gilded moulding, signed distance to its centre line
    q=d/w
    metal=ramp(q,[(-1,(52,22,19)),(-.73,(99,41,18)),(-.57,(207,124,48)),(-.38,(123,56,22)),(.15,(188,100,35)),(.53,(237,159,64)),(.7,(255,221,137)),(.92,(139,68,28)),(1,(61,26,19))])
    return mix(c*cc(1-.42*ga(q+1,.54)),metal*cc(gain),smooth((1.1-abs(q))*10))
def arcwrap(x):return (x+.5)%1-.5
def polar(a,r,z):return (sin(a)*r,-cos(a)*r,z)

class Shape:
    def __init__(self,name):
        self.name=name;self.v=[];self.faces=[]
    def add(self,p):
        self.v.append(tuple(float(q) for q in p));return len(self.v)-1
    def ring(self,n,z,r,cy=0,phase=0):
        return [self.add((sin(a)*r,-cos(a)*r+cy,z)) for a in (phase+TAU*j/n for j in range(n))]
    def face(self,ids,t,uv,mat='hard'):
        self.faces.append((list(ids),[chart(t,*p) for p in uv],mat))
    def patch(self,loops,coords,t,uv,mat='hard'):
        # A constrained triangulation with holes. Keep exactly the hand-laid boundary.
        points=[];ix=[];edges=[]
        for loop in loops:
            for i,j in zip(loop,loop[1:]+loop[:1]):edges.append((i,j))
            ix+=loop
        points=[Vector(coords(i)) for i in ix]
        e=[(ix.index(i),ix.index(j)) for i,j in edges]
        pts,_,fs,orig,_,_=geometry.delaunay_2d_cdt(points,e,[],5,.0001,True)
        def inside(p,loop):
            x,y=p;q=False
            for i,j in zip(loop,loop[1:]+loop[:1]):
                a,b=coords(i);c,d=coords(j)
                if (y>b)!=(y>d) and x<a+(c-a)*(y-b)/(d-b):q=not q
            return q
        for f in fs:
            g=[ix[orig[i][0]] for i in f]
            p=np.mean([coords(i) for i in g],0)
            if inside(p,loops[0]) and not any(inside(p,l) for l in loops[1:]):
                self.face(g,t,[uv(i) for i in g],mat)
    def band(self,a,b,t,s0,s1,mat='hard',repeat=1):
        n=len(a);m=len(b)
        # Connect loops with equal or 2:1 sampling
        assert m==n or m==2*n or n==2*m
        for i in range(min(n,m)):
            u=i*repeat/min(n,m)%1;v=u+repeat/min(n,m)
            if n==m:
                self.face([a[i],a[(i+1)%n],b[(i+1)%m],b[i]],t,[(u,s0),(v,s0),(v,s1),(u,s1)],mat)
            else:
                aa,bb,k,l=(a,b,s0,s1) if n<m else (b,a,s1,s0)
                x,y=aa[i],aa[(i+1)%len(aa)]
                j,h,r=bb[i*2],bb[i*2+1],bb[(i*2+2)%len(bb)]
                self.face([x,j,h],t,[(u,k),(u,l),((u+v)/2,l)],mat)
                self.face([x,h,y],t,[(u,k),((u+v)/2,l),(v,k)],mat)
                self.face([y,h,r],t,[(v,k),((u+v)/2,l),(v,l)],mat)
    def planar(self,a,b,t,uv,mat='hard'):
        for i in range(len(a)):
            ix=[a[i-1],a[i],b[i],b[i-1]]
            self.face(ix,t,[uv(j) for j in ix],mat)
    def cap(self,a,t,uv,mat='hard'):
        self.face(a,t,[uv(i) for i in a],mat)
    def out(self,texture,box):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        v=np.array(self.v)
        v=(v-v.min(0))/np.ptp(v,axis=0)*(np.array(box[1])-box[0])+box[0]
        print(self.name,'vertices',len(v),'triangles',sum(len(f)-2 for f,*_ in self.faces))
        me=bpy.data.meshes.new('pattern')
        me.from_pydata(v/1000,[],[f for f,*_ in self.faces])
        me.update()
        uv=me.uv_layers.new()
        for p,(_,c,m) in zip(me.polygons,self.faces):
            for k,s in zip(p.loop_indices,c):uv.data[k].uv=s
        tags={'soft':'wax','hard':'solid','hard-light':'lit_shine'}
        for p,(_,c,m) in zip(me.polygons,self.faces):p.material_index=list(tags).index(m)
        bm=bmesh.new();bm.from_mesh(me)
        bad=[e for e in bm.edges if not e.is_manifold]
        if bad:
            print('Open edges',len(bad),[[v.index for v in e.verts] for e in bad][:20])
            raise ValueError(self.name+' topology')
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
        assert all(e.is_contiguous for e in bm.edges)
        print('Volume',bm.calc_volume(signed=True),'min edge mm',min(e.calc_length() for e in bm.edges)*1000)
        bm.normal_update()
        src=bpy.data.images.load(texture)
        for i,(name,material) in enumerate(tags.items()):
            fs=[f for f in bm.faces if f.material_index==i]
            if not fs:continue
            mat=bpy.data.materials.new(material)
            mat.use_nodes=True
            node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=src
            bs=mat.node_tree.nodes.get("Principled BSDF")
            mat.node_tree.links.new(node.outputs[0],bs.inputs['Base Color'])
            m=bpy.data.meshes.new('hard.001' if name=='hard-light' else name)
            verts=sorted(set(v.index for f in fs for v in f.verts))
            ix={v:j for j,v in enumerate(verts)}
            bm.verts.ensure_lookup_table()
            m.from_pydata([bm.verts[j].co[:] for j in verts],[],[[ix[v.index] for v in f.verts] for f in fs])
            m.materials.append(mat);m.update()
            ul=m.uv_layers.new()
            layer=bm.loops.layers.uv.active
            for p,f in zip(m.polygons,fs):
                for k,l in zip(p.loop_indices,f.loops):ul.data[k].uv=l[layer].uv
            ob=bpy.data.objects.new(name,m)
            bpy.context.scene.collection.objects.link(ob)
        bm.free()
        bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+self.name+'.glb'),export_format='GLB',export_yup=True,export_normals=True,export_texcoords=True,export_image_format='AUTO',export_cameras=False,export_lights=False,export_animations=False,export_extras=False)
        # Blender 5 sometimes emits one equivalent texture record per material.
        # Consolidate those references and declare that the lighting is painted.
        import struct,json
        path='out/'+self.name+'.glb'
        glb=open(path,'rb').read()
        end=20+struct.unpack_from('<I',glb,12)[0]
        obj=json.loads(glb[20:end])
        assert all(t==obj['textures'][0] for t in obj['textures'])
        obj['textures']=obj['textures'][:1]
        obj['extensionsUsed']=['KHR_materials_unlit']
        for m in obj['materials']:
            m['pbrMetallicRoughness']={'baseColorTexture':{'index':0}}
            m['extensions']={'KHR_materials_unlit':{}}
        js=json.dumps(obj,separators=(',',':')).encode()
        js+=b' '*(-len(js)%4)
        with open(path,'wb') as f:
            f.write(glb[:8]+struct.pack('<II',20+len(js)+len(glb)-end,len(js))+b'JSON'+js+glb[end:])
