from forms import *
import bpy
from mathutils import Vector
def plain(name,v,lit=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;links=m.node_tree.links
    sh=nodes.new('ShaderNodeBsdfDiffuse' if lit else 'ShaderNodeEmission')
    sh.inputs[0].default_value=(*v,1)
    links.new(sh.outputs[0],nodes.get('Material Output').inputs[0])
    return m
def poly(name,p,fs,m):
    me=bpy.data.meshes.new(name)
    me.from_pydata(p,[],fs)
    me.materials.append(m)
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    return ob
def man():
    # 1.80 m scale maquette with one planted leg and the other stepping off.
    coat=plain('coat',(.015,.013,.012),True)
    boot=plain('boots',(.007,.006,.005),True)
    scarf=plain('cape',(.027,.024,.022),True)
    skin=plain('face',(.045,.04,.034),True)
    def loft(m,rows,n=10):
        verts=[];fs=[]
        for k,(x,y,z,w,d) in enumerate(rows):
            for i in range(n):
                a=2*pi*i/n
                v=V(x+.5*w*cos(a),y+d*.5*sin(a),z)
                verts.append(V(-3.24,-5.174,0)+rot(-32)@v)
                if k:
                    a=(k-1)*n+i;b=(k-1)*n+(i+1)%n;fs.append([a,b,b+n,a+n])
        fs.extend([list(range(n))[::-1],list(range(len(verts)-n,len(verts)))])
        poly('scale',verts,fs,m)
    for s in [-1,1]:
        x=.164*s;y=-.116*s
        loft(boot,[(x,y+.07,.002,.132,.28),(x,y+.07,.066,.143,.297),(x,y+.01,.127,.123,.149),(x,y,.186,.095,.1),(s*.145,y*.82,.37,.13,.159),(s*.147,y*.815,.418,.149,.161)])
        loft(coat,[(s*.146,y*.82,.395,.13,.145),(s*.138,y*.77+.046,.532,.143,.14),(s*.104,y*.426,.741,.214,.234),(s*.097,0,.937,.172,.207)])
        loft(coat,[(.331*s,y*.647,.964,.103,.131),(.323*s,y*.64,1.031,.117,.131),(.29*s,y*.61-.05,1.176,.145,.155),(.231*s,-.006,1.386,.171,.2),(.198*s,0,1.453,.123,.135)])
        loft(boot,[(.322*s,y*.55,.818,.068,.072),(.335*s,y*.53,.886,.081,.107),(.337*s,y*.64,.955,.105,.104),(.331*s,y*.647,.982,.106,.134)])
    loft(coat,[(.013,-.028,.777,.561,.353),(.005,-.019,.897,.446,.32),(0,-.025,1.11,.341,.215),(0,-.005,1.35,.475,.26),(0,.006,1.432,.415,.219),(0,.016,1.49,.19,.17)])
    loft(boot,[(.005,-.01,1.014,.397,.26),(0,-.013,1.096,.391,.253)])
    loft(scarf,[(.008,-.022,1.286,.553,.35),(0,-.002,1.413,.576,.338),(-.024,.007,1.503,.367,.304),(0,.014,1.539,.271,.243)])
    loft(skin,[(0,.068,1.529,.132,.132),(0,.048,1.61,.176,.24),(0,.038,1.741,.174,.18)])
    loft(boot,[(0,-.029,1.549,.141,.143),(0,.013,1.64,.214,.223),(0,.014,1.739,.213,.206),(0,.008,1.793,.136,.136),(0,.008,1.80,.061,.076)])
def gallery():
    s=Skin('gallery')
    def bar(a,b,w,d,mat):
        a,b=V(*a),V(*b);v=unit(b-a)
        u=unit(np.cross(v,X if abs(v[0])<.9 else Y));t=np.cross(v,u)
        rows=[[c+u*w*k/2+t*d*l/2 for k,l in [(-1,-1),(1,-1),(1,1),(-1,1)]] for c in [a,b]]
        for i in range(4):
            j=(i+1)%4
            s.face([rows[0][j],rows[1][j],rows[1][i],rows[0][i]],mat,seed=i)
        s.face(rows[0],'darkwood',reverse=True);s.face(rows[1],'wood')
    for i in range(6):
        bar((-3.27,-.21-.409*i,8.08),(3.27,-.21-.409*i,8.08),.145,.408,'wood' if i%2 else 'darkwood')
    for i,x in enumerate([-2.841,0,2.866]):
        bar((x,-.026,7.855),(x,-2.68,7.855),.275,.281,'beam')
        bar((x,.025,6.239),(x,-2.085,7.79),.232,.23,'wood')
        bar((x,-2.311,8.067),(x+.021,-2.339,9.382-.06*i),.145,.165,'wood')
    for i,z in enumerate([8.655,9.216]):bar((-3.15,-2.39,z),(3.27,-2.39,z-.039),.155,.133,'wood' if i else 'darkwood')
    return s
