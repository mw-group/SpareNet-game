"""Run with node blender.mjs make.py, or pass -- check for Blender proofs.
For the full build including the labelled sheet and verification, run sh rebuild.sh.
Build path profiles in metres, then loft welded rings with face-corner atlas coordinates.
"""
import bpy, math, sys, struct, json, hashlib, os
from pathlib import Path
import numpy as np
from math import sin,cos,pi,sqrt
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
TMP=ROOT/'tmp'
TEX=ROOT/'refs/high.jpg'
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
atlas=bpy.data.images.load(str(TEX))
mat=bpy.data.materials.new('set')
mat.use_nodes=True
mat.use_backface_culling=True
bs=mat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=1.
tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=atlas
tex.extension='EXTEND'
mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])

# A bay maps to one or two painted stones. A station needn't land on a mortar line.
def plan(kind,far):
    if kind=='round':
        if far:
            # Tangency to the opening. Start at the sill.
            for i in range(10):
                a,b=(2*i-1)*pi/10,(2*i+1)*pi/10
                yield ('arc',a,b,1,1,1 if i not in [2,5,8] else 2)
        else:
            # 26 sections on both silhouettes, 22 on the bevel shoulder.
            # Pairs share the brushwork at x=784.
            for a,b in [(-1,1),(1,5),(5,7),(7,11),(11,13),(13,15),(15,19),(19,21),(21,25)]:
                yield ('arc',a*pi/13,b*pi/13,b-a,2 if b-a==2 else 3,(b-a)//2)
        return
    blind=kind=='blind'
    spring=3.0 if blind else 4.9
    if far:
        n=5
        off=.5*pi/(n+1)
        yield ('R',0,spring,1,1,2)
        for i in range(n):
            yield ('arc',(2*i+1)*off,(2*i+3)*off,1,1,2)
        yield ('L',spring,0,1,1,2)
        return
    heights=([0,.96,2.03,3],[0,1.09,1.97,3]) if blind else ([0,2.57,spring],[0,2.34,spring])
    for h,j in zip(heights[0],heights[0][1:]):
        yield ('R',h,j,1,1,1 if blind else 2)
    if blind:
        splits=[(2,3,3),(2,3,3),(1,2,2),(2,3,3),(2,3,3)]
        edges=[0,.678,1.359,pi/2*2-1.359,pi-.678,pi]
    else:
        splits=[(2,3,2),(2,3,3),(1,1,1),(1,2,2),(1,1,1),(2,3,3),(2,3,2)]
        edges=[0,.542,1.188,1.409,pi-1.409,pi-1.188,pi-.542,pi]
    for (count,ni,no),a,b in zip(splits,edges,edges[1:]):
        yield ('arc',a,b,ni,no,count)
    for h,j in zip(heights[1][:0:-1],heights[1][-2::-1]):
        yield ('L',h,j,1,1,1 if blind else 2)

def point(kind,far,layer,part,t):
    small=kind=='blind'
    window=kind=='round'
    outer=layer in ('D','E')
    lip=layer in ('C','F')
    y=(-1 if layer in ('B','C','D') else 1)*(.52 if far or layer not in ('A','B') else .46)
    if small: y= -.2 if layer in ('B','D') else 0
    if window:
        a,b=(2.65,3.1) if outer else (2.15,2.60)
        if far:
            t+=pi/20 if y<0 else -pi/20
            if outer:
                a+=.053
                b+=.059
            else:
                a,b=(a-.007)/cos(pi/11),(b-.007)/cos(pi/11)
        else:
            if outer:
                s=abs(sin(t))
                bias=(.0194 if s>.99 else .010) if s>.05 else 0.
                a+=bias
                b+=bias
            else:
                add=.0105+(.068 if lip else 0.)
                a+=add
                b+=add
                if cos(t)>.999: b-=.001
        x=a*sin(t)
        z=2.95-b*cos(t)
        return x,y,z
    spring=3. if small else 4.9
    rad=(2.0 if outer else 1.6) if small else (3.95 if outer else 3.35)
    if far:
        off=pi/12
        if part!='arc' and t==0: return (rad if part=='R' else -rad),y,0
        if part!='arc': t=off if part=='R' else pi-off
        if small:
            if y==0:
                i=round(t/off/2-.5)
                t=([1,3,5,5,7,9][i])*pi/10
                off=pi/10
            r=(rad-(.045 if outer else .006))/cos(off)
            x,z=r*cos(t),r*sin(t)
            if abs(abs(x)-rad)<.055: x=math.copysign(rad,x)
            if abs(t-pi/2)<.001 and outer: z=rad+.033
        else:
            # Alternating contact angles on opposite sides of the passage
            # refine the projected opening even with only 32 positions.
            i=round(t/off/2-.5)
            if y>0: i=5-i
            contact=pi/11
            a=(0 if i==0 else 2*i-1)*contact
            b=min(2*i+1,11)*contact
            mid=(a+b)/2
            r=rad+.085 if outer else (rad-.008)/cos((b-a)/2)
            x,z=r*cos(mid),r*sin(mid)
            if i==0 or i==5:
                x=math.copysign(rad,x)
                if outer: z=min(z,.95)
            if y>0: x=-x
        return x,y,spring+z
    if part!='arc' or min(t,pi-t)<1.e-6:
        hand=1 if part=='R' or (part=='arc' and t<pi/2) else -1
        h=spring if part=='arc' else t
        if not small:
            wear=max(0,1.-h/2.25)
            if lip: rad+=.060+.034*wear
            if layer in ('A','B'): y*=1-.030*wear/.46
            if h==spring: h+=.060 if lip else .035
            elif outer and h>0: rad+=.006*hand
        return hand*rad,y,h
    if small: rad+=.004 if outer else .002
    elif outer: rad+=.009+.0023*cos(6*t)
    else: rad+=.0125+(.065 if lip else 0)
    return rad*cos(t),y,spring+rad*sin(t)

# Pixel coordinates refer to the untouched, top-down JPEG. Every strip is
# confined to stone. Reversing a course also reverses its brush and chips.
def atlas_quad(kind,far,index,part,band,stones,L,W):
    blind=kind=='blind'
    arc=part=='arc'
    back=band in ['EF','EA','FA']
    seed=(index*7+int(back)*4+{'arch':0,'round':2,'blind':3}[kind])%11
    low=kind=='arch' and (index==0 or index==(6 if far else 10))
    if band in ['CD','EF','BD','EA']:
        # The two ashlar faces at the top right. The central hand-drawn
        # line is shared by both stones. Vary the amount of weathered edge.
        x0,x1=(546.9,1020.5) if stones==2 else ((546.5,785.4) if seed%3!=1 else (783.3,1021.0))
        if seed in (0,1,4,7,8,10): x0,x1=x1,x0
        h=min(174,max(42,W*abs(x1-x0)/L))
        d=[0,6,11,1,4,13,0,7,9,3,6][seed]
        if seed in [1,4,6,9]:
            yo=68+d*.8
            yi=yo+h
        else:
            yo=252-d
            yi=yo-h

        if back: yi,yo=yo,yi
        return (x0,x1,yi,yo)
    if band in ['BC','FA']:
        # The ragged, chalky arris along the parapet's top.
        u=min(458,330*L)
        x0=554+(456-u)*((seed*3)%11)/11
        x1=x0+u
        h=W*u/L
        y0=266.1 if low else 273.5+seed*.65
        y1=y0+h*(.90 if low else 1.)
        if seed%2: x0,x1=x1,x0
        if back: y0,y1=y1,y0
        return x0,x1,y0,y1
    if blind:
        # A sliver of brushed stone at the two exposed returns.
        h0=12 if band=='AB' else 276
        w=min(447,L/W*39)
        u=554+(458-w)*(seed/10)
        return u,u+w,h0,h0+w*W/L
    if band in ('AB','DE'):
        if kind=='round' and index==0 and not far and band=='AB':
            # The pale central stone, rubbed almost clean.
            return 224.2,268.6,792,832
        u,U=(546.7,1020.6) if stones==2 else ((546.6,785.) if seed%2 else (783.,1020.9))
        if seed in (0,4,7,10): u,U=U,u
        h=min(192,abs(U-u)*W/L)
        if W*abs(U-u)/L>h*1.48:
            # The far returns are unfolded per triangle below.
            u=U+(u-U)*.95
        if band=='AB':
            if low: return u,U,74,246
            return u,U,55.8+h,55.8
        return u,U,61.5,61.5+h
    raise ValueError(band)

def norm(a):return float(np.linalg.norm(a))
class Stone:
    def __init__(self,kind,far):
        self.kind,self.far=kind,far
        self.v=[]; self.ids={}; self.faces=[]; self.uv=[]; self.labels=[]
        self.name='sw-high'+kind+('-far' if far else '')
        self.build()
    def vertex(self,p):
        key=tuple(round(q,6) for q in p)
        if key not in self.ids:
            self.ids[key]=len(self.v)
            self.v.append(np.array(key))
        return self.ids[key]
    def add(self,inds,uv,label):
        if self.far and label[0] in ['DE','AB']:
            # Develop each sloping return into the plane, with no stretch.
            a,b,c=(self.v[i] for i in inds)
            u=b-a
            u/=norm(u)
            v=np.cross(np.cross(u,c-a),u)
            v/=norm(v)
            coords=(np.array([a,b,c])-a)@np.array([u,v]).T
            coords[:,0]*=1 if label[1]%2 else -1
            # Align the jamb direction and fit entirely on a single slab.
            ys=np.array([a[1],b[1],c[1]])
            slope=np.linalg.solve(coords[1:],ys[1:]-ys[0])
            slope/=norm(slope)
            coords=coords@np.array([[slope[1],slope[0]],[-slope[0],slope[1]]])
            scale=min(230/np.ptp(coords[:,0]),191/np.ptp(coords[:,1]))
            coords=(coords-coords.min(0))*scale
            uv=coords+np.array([551 if label[1]%2 else 787,60 if label[0]=='AB' else 63])
            if self.kind=='blind' and np.ptp(coords[:,1])<35:
                uv=coords+np.array([552+label[1]*25,14 if label[0]=='AB' else 283])
            elif label[0]=='AB' and self.kind=='round':
                # Use the weathered edge on the underside, away from the seat.
                if label[1] in (2,3,4,5,6,7,8):
                    uv=coords*.465+np.array([551+label[1]*7,56.2])
        self.faces.append(inds)
        self.uv.append(np.array(uv,dtype=float))
        self.labels.append(label)
    def build(self):
        small=self.kind=='blind'
        loop=self.kind=='round'
        layers='ABDE' if small or self.far else 'ABCDEF'
        for ix,(part,a,b,ni,no,s) in enumerate(plan(self.kind,self.far)):
            rings={}
            for k in layers:
                n=no if k in 'CF' else ni
                ts=np.linspace(a,b,n+1)
                if not self.far and self.kind=='arch' and part=='arc' and n==2 and abs(b-a-.542)<1.e-5:
                    ts[1]=.270 if a==0 else pi-.270
                if loop and k in 'CF' and not self.far:
                    # Pull the ends of long spans toward the top and base.
                    ts=[t+.012*sin(6*t)*cos(2*t) if abs(sin(t))>.01 else t for t in ts]
                if loop and self.far and k in 'AB':
                    # Eleven chords in the opening versus ten on the wall.
                    j=ix+int(ix>5)
                    phase=-.25 if k=='B' else -.75
                    ts=[(n+phase)*2*pi/11-(pi/20 if k=='B' else -pi/20) for n in range(j,j+2+int(ix==5))]
                rings[k]=[self.vertex(point(self.kind,self.far,k,part,t)) for t in ts]
            if ix==0: start=[rings[k][0] for k in layers]
            end=[rings[k][-1] for k in layers]
            for ka,kb in zip(layers,layers[1:]+('' if small else 'A')):
                la,lb=rings[ka],rings[kb]
                if la[0]==la[-1] or lb[0]==lb[-1]:
                    assert small and self.far
                    face=(la[0],lb[0],lb[-1] if la[0]==la[-1] else la[-1])
                    self.add(face,[(0,0)]*3,(ka+kb,ix))
                    continue
                def curve(row):
                    return np.cumsum([0]+[norm(self.v[j]-self.v[i]) for i,j in zip(row,row[1:])])
                ta,tb=curve(la),curve(lb)
                L=(ta[-1]+tb[-1])/2
                W=sum(norm(self.v[la[i]]-self.v[lb[i]]) for i in (0,-1))/2
                band=ka+kb
                u,U,v,V=atlas_quad(self.kind,self.far,ix,part,band,s,L,W)
                if self.kind=='arch' and not self.far and part!='arc' and band not in ('BC','FA'):
                    # Vary the two successive courses without introducing
                    # extra points or breaking the seam across the arris.
                    u,U={0:(566,1021),1:(546.7,1014),9:(553,1021),10:(547,998)}[ix]
                tex={i:(u+(U-u)*t/ta[-1],v) for i,t in zip(la,ta)}
                tex.update({i:(u+(U-u)*t/tb[-1],V) for i,t in zip(lb,tb)})
                if self.far and band in ('EA','BD') and self.kind=='round':
                    # Centre the ink cut over each angular span. Project the
                    # entire bay, including the extra triangles at the crown.
                    ids=la+lb
                    plane=np.array([self.v[j][::2] for j in ids])
                    theta=ix*pi/5+(pi/20 if band=='BD' else -pi/20)
                    axis=np.array([2.4*sin(theta),-2.85*cos(theta)])
                    axis/=norm(axis)
                    along=np.array([-axis[1],axis[0]])
                    chart=(plane-np.array([0,2.95]))@np.stack([along,axis],axis=1)
                    chart[:,1]-=chart[:,1].max()
                    chart*=min(229/abs(chart[:,0]).max(),176/np.ptp(chart[:,1]),169)
                    if ix%3==0: chart[:,0]*=-1
                    if ix%2: chart[:,1]*=-1
                    chart+=np.array([784.45,66 if ix%2 else 251])
                    tex=dict(zip(ids,chart))
                elif self.far and band in ('EA','BD'):
                    # Keep the rectangular painting as close as possible to
                    # the ends of each far wedge. Relax toward the exact plane
                    # only if needed for the maximum 1.5:1 UV aspect.
                    ids=la+lb
                    chart=np.array([tex[j] for j in ids])
                    world=np.array([self.v[j][::2] for j in ids])
                    direction=world[1]-world[0]+world[3]-world[2]
                    direction/=norm(direction)
                    normal=np.array([-direction[1],direction[0]])
                    if (world[2]-world[0])@normal<0: normal=-normal
                    plane=world@np.stack([direction*math.copysign(1,U-u),normal*math.copysign(1,V-v)],axis=1)
                    plane-=plane.min(0)
                    plane*=abs(U-u)/np.ptp(plane[:,0])
                    plane+=np.array([min(u,U),min(v,V)])
                    for mix in np.linspace(0,1,81):
                        trial=plane*mix+chart*(1-mix)
                        if all(np.linalg.cond(np.linalg.solve(np.diff(trial[j],axis=0),np.diff(world[j],axis=0)))<1.491 for j in [[0,2,3],[0,1,3],[0,2,1],[2,3,1]]):
                            break
                    extent=np.ptp(trial,axis=0)
                    if extent[1]>194:
                        trial=(trial-trial.mean(0))*194/extent[1]+trial.mean(0)
                    trial[:,1]+=max(57-trial[:,1].min(),0)-max(trial[:,1].max()-254,0)
                    tex=dict(zip(ids,trial))
                def tri(*f):
                    self.add(f,[tex[i] for i in f],(band,ix))
                if loop and not self.far and ix==0 and band=='AB':
                    # One shallow dish, continuous front to back.
                    c=self.vertex((0,.195,.3205)); d=self.vertex((0,-.195,.3205))
                    tex[c]=((u+U)*.5,v+(V-v)*.29)
                    tex[d]=((u+U)*.5,v+(V-v)*.71)
                    for j in [0,2]:
                        if j==0:
                            tri(la[j],lb[j],d);tri(la[j],d,c)
                            tri(la[j],c,la[1]);tri(lb[j],lb[1],d)
                        else:
                            tri(la[j],d,lb[j]);tri(la[j],c,d)
                            tri(la[j],la[1],c);tri(lb[j],d,lb[1])
                    continue
                i=j=0
                while i+1<len(la) or j+1<len(lb):
                    if j+1==len(lb) or (i+1<len(la) and norm(self.v[la[i+1]]-self.v[lb[j]])<norm(self.v[la[i]]-self.v[lb[j+1]])):
                        tri(la[i],lb[j],la[i+1]);i+=1
                    else:
                        tri(la[i],lb[j],lb[j+1]);j+=1
        if not loop:
            for num,cap in enumerate([start[::-1],end]):
                # Ear clipping a convex section from the outside corner.
                q=cap.index((end if num else start)[layers.index('D')])
                cap=cap[q:]+cap[:q]
                for i in range(1,len(cap)-1):
                    f=[cap[0],cap[i],cap[i+1]]
                    scale=60 if not small else 120
                    self.add(f,[(850+self.v[j][1]*scale,952+(abs(self.v[j][0])-(1.6 if small else 3.35))*scale) for j in f],('cap',num))
    def to_blender(self):
        mesh=bpy.data.meshes.new('hard')
        mesh.from_pydata(self.v,[],self.faces)
        mesh.update()
        assert not mesh.validate()
        obj=bpy.data.objects.new('hard',mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)
        uv=mesh.uv_layers.new(name="Stone")
        # Split normal domains at arrises, smooth around the arc and across UV seams.
        smooth={}
        for f,label in zip(mesh.polygons,self.labels):
            f.use_smooth=True
            for j,xy in zip(f.loop_indices,self.uv[f.index]):
                uv.data[j].uv=(xy[0]/1024.,1.-xy[1]/1024.)
                vert=mesh.loops[j].vertex_index
                key=(vert,label[0])
                i=list(f.vertices).index(vert)
                p=self.v[vert]
                d=self.v[f.vertices[i-1]]-p
                e=self.v[f.vertices[(i+1)%3]]-p
                ang=math.atan2(norm(np.cross(d,e)),np.dot(d,e))
                smooth[key]=smooth.get(key,Vector())+ang*f.normal
        ns=[smooth[l.vertex_index,self.labels[f.index][0]].normalized() for f in mesh.polygons for l in (mesh.loops[j] for j in f.loop_indices)]
        mesh.normals_split_custom_set(ns)
        return obj
    def save(self):
        obj=self.to_blender()
        bpy.context.view_layer.objects.active=obj
        obj.select_set(True)
        path=OUT/(self.name+'.glb')
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
          export_yup=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',
          export_image_format='AUTO',export_keep_originals=False,export_animations=False,export_cameras=False,
          export_lights=False,export_morph=False,export_skins=False,export_draco_mesh_compression_enable=False)
        data=path.read_bytes()
        n=struct.unpack_from('<I',data,12)[0]
        info=json.loads(data[20:20+n])
        im=info['images'][0]
        view=info['bufferViews'][im['bufferView']]
        off=28+n+view.get('byteOffset',0)
        # Disallow re-encoding or a URI alongside the embedded image.
        if 'uri' in im or data[off:off+view['byteLength']]!=TEX.read_bytes():
            assert view is info['bufferViews'][-1]
            im.pop('uri',None)
            im['mimeType']='image/jpeg'
            jpeg=TEX.read_bytes()
            buf=data[28+n:off]+jpeg
            buf+=b'\0'*(-len(buf)%4)
            view['byteLength']=len(jpeg)
            info['buffers'][0]['byteLength']=len(buf)
            j=json.dumps(info,separators=(',',':')).encode()
            j+=b' '*(-len(j)%4)
            data=struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
            path.write_bytes(data)
            off=28+len(j)+view['byteOffset']
        assert path.read_bytes()[off:off+view['byteLength']]==TEX.read_bytes()
        assert len(info['meshes'])==1 and info['meshes'][0]['name']=='hard'
        obj.select_set(False)
        bpy.data.objects.remove(obj,do_unlink=True)
        for m in list(bpy.data.meshes):
            if m.users==0: bpy.data.meshes.remove(m)
        print(self.name, len(self.v), 'positions',len(self.faces),'triangles',hashlib.sha256(TEX.read_bytes()).hexdigest())
if 'onlycheck' not in args:
    for k in ('arch','round','blind'):
        for f in [False,True]: Stone(k,f).save()
if 'check' in args:
    # Independent viewport proof from the exported files.
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sh.show_cavity=sh.show_shadows=sh.show_specular_highlight=False
    sh.show_backface_culling=True
    sh.background_type='WORLD'
    sc.world=bpy.data.worlds.new("paper")
    sc.world.color=(.88,.836,.78)
    sc.view_settings.view_transform='Standard'
    sc.display.render_aa='8'
    sc.render.resolution_percentage=100
    sc.render.resolution_x,sc.render.resolution_y=1872,800
    sc.render.image_settings.file_format='PNG'
    cam=bpy.data.cameras.new("Proof")
    cam.type='ORTHO'
    cam.ortho_scale=22.5
    eye=bpy.data.objects.new('proof',cam)
    sc.collection.objects.link(eye)
    sc.camera=eye
    eye.location=(0,-20,4.35)
    eye.rotation_euler=(pi/2,0,0)
    objects=[]
    for k,x,h in [('round',-7.5,1.15),('arch',0,.0),('blind',7.2,1.6)]:
        bpy.ops.import_scene.gltf(filepath=str(OUT/('sw-high'+k+'.glb')))
        o=bpy.context.selected_objects[0]
        o.location=(x,0,h)
        o.rotation_mode='XYZ'
        objects.append(o)
        for m in o.data.materials:
            m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    for angle in [0,49,90,202]:
        for obj in objects: obj.rotation_euler.z=math.radians(angle)
        sc.render.filepath=str(TMP/f'proof{angle}.png')
        bpy.ops.render.render(write_still=True)
if any(x in args for x in ('hall','sheet','models','rear')):
    sys.path.insert(0,str(ROOT))
    import presentation
    if 'hall' in args or 'sheet' in args: presentation.hall()
    if 'models' in args or 'sheet' in args or 'rear' in args: presentation.models(rear='rear' in args)
