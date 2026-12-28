"""An unlit, orthographic comparison plate, with soft presentation shadows."""
import bpy,numpy as np
from math import sin,radians
rows=[
    (367,[('c-pumpkin',-35,26),('c-melon',-24,29)]),
    (392,[('c-tomato',-25,26),('c-cucumber',32,24)]),
    (392,[('c-pea',31,25),('c-strawberry',-33,37)]),
    (353,[('c-leek',-37,24),('c-radish',35,27)]),
    (361,[('c-snowcabbage',-17,29),('c-mushroom',32,22)]),
    (333,[('c-spinach',-31,35),('c-sweetpotato',34,30)]),
    (323,[('sprout',-40,30),('young',-34,31)])]
def linear(rgb):
    return ((np.asarray(rgb,dtype=float)/255+.055)/1.055)**2.4
def iso(c):
    shader=bpy.data.materials.new('Ink')
    nodes=shader.node_tree.nodes;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    em=nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*linear(c),1.)
    shader.node_tree.links.new(em.outputs[0],out.inputs[0])
    return shader
def compose(m):
    W=1600;H=sum(line for line,_ in rows)
    sc=m.newscene(W,H);sc.cycles.samples=14
    sc.cycles.filter_width=1.22
    mt=m.emission(bpy.data.images.load(str(m.ROOT/'tmp/orchard.jpg')))
    ink=iso([49,80,65])
    def label(text,x,y):
        f=bpy.data.curves.new('caption','FONT');f.body=text
        f.size=29/256;f.space_character=1.16
        f.align_x='CENTER';f.align_y='CENTER'
        f.materials.append(ink)
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.location=((x-W/2)/256,(H/2-y)/256,4)
    bg=np.ones((H,W,4),dtype=np.float32)
    def shade(p,w,h,strength,col=(90,57,8)):
        xc,yc=p
        x,y=max(0,int(xc-w*2.5)),max(0,int(yc-h*2.5))
        u,v=min(W,int(xc+w*2.5)),min(H,int(yc+h*2.5))
        Y,X=np.mgrid[y:v,x:u]
        factor=strength*np.exp(-((X-xc)/w)**2-((Y-yc)/h)**2)
        patch=bg[y:v,x:u,:3]
        patch+=factor[:,:,None]*(np.array(col)-patch)
    def swash(x,y,L):
        for sign in (-1,1):
            a=sign*(L+23)
            x0,x1=sorted([x+a,x+a+sign*83])
            bg[y:y+1,x0:x1,:3]=[175,177,139]
            mid=x+a+sign*92
            for dy in range(-3,4):
                half=3-abs(dy)
                bg[y+dy,mid-half:mid+half+1,:3]=[176,150,84]
    y=0
    for row,(hh,pair) in enumerate(rows):
        hi,lo=[([255,252,244],[248,242,224]),([243,250,241],[225,238,220])][row%2]
        s=np.linspace(0,1,hh)[:,None,None]
        bg[y:y+hh,:,:3]=s*np.array(lo)+(1-s)*np.array(hi)
        for j,(n,az,el) in enumerate(pair):
            mesh=m.display(n,mt,False)
            pos=np.array([v.co[:] for v in mesh.vertices])
            # Group by connected shell, welding UV splits, for projection of the shadow centres.
            _,indices=np.unique(pos,axis=0,return_inverse=True)
            ix=indices.ravel()
            groups=[{i} for i in range(len(pos))]
            for e in mesh.edges:
                a,b=ix[list(e.vertices)]
                if groups[a] is not groups[b]:
                    merged=groups[a]|groups[b]
                    for k in merged:groups[k]=merged
            shells=[pos[np.isin(ix,list(groups[g]))] for g in {min(groups[h]) for h in ix}]
            A=[(az,el),(az+180,47 if n not in ['young','sprout','c-spinach','c-radish'] else 51)]
            for k,(phi,theta) in enumerate(A):
                x=j*800+218+366*k
                cy=y+(hh-54)/2+6
                M=np.array(m.rot(phi,theta))
                projected=pos@M.T
                center=(projected.max(0)+projected.min(0))*.5
                dw,dh=np.ptp(projected,axis=0)[:2]
                scale=min(326/dw,(hh-88)/dh)
                if n=='sprout':scale=min(scale,281)
                m.place(sc,mesh,x,cy,scale,phi,theta)
                for shell in shells:
                    z=shell[:,2].min()
                    foot=shell[shell[:,2]<z+.057]
                    pivot=(foot.min(0)+foot.max(0))*.5;pivot[2]=z
                    s=(M@pivot-center)*scale
                    at=(x+s[0],cy-s[1])
                    r={'c-pumpkin':.32,'c-melon':.32,'c-snowcabbage':.34,'c-leek':.069,'sprout':.035,'young':.085,'c-radish':.079}.get(n,.108)*scale
                    if n=='c-mushroom':r=np.ptp(shell[:,0])*.29*scale
                    if n in ['c-pea','c-cucumber','c-tomato']:r=.045*scale
                    shade(at,r*1.53,r*.33+.8,.098)
                    shade(at,r*.87,r*.58*sin(radians(theta))+.9,.18)
            label(n,400+j*800,y+hh-34)
            swash(400+j*800,y+hh-34,int(7.25*len(n)))
        y+=hh
    im=bpy.data.images.new('Paper',W,H,float_buffer=True,alpha=True)
    bg[:,:,:3]=linear(bg[:,:,:3])
    im.pixels.foreach_set(np.ascontiguousarray(bg[::-1]).ravel())
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-5))
    paper=bpy.context.active_object;paper.scale=(W/512,H/512,1)
    paper.data.materials.append(m.emission(im))
    sc.render.image_settings.color_mode='RGB'
    m.render(sc,'out/sheet.png')
