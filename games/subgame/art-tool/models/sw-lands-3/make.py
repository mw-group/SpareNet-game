"""Rebuild the delivery locally with python3 make.py.
The Blender stage can also run alone with node blender.mjs make.py.
The proof stage uses Pillow and NumPy outside the Blender job.
"""
from pathlib import Path
import sys,shutil,collections
if __name__=='__main__' and 'bpy' not in sys.modules:
    import importlib.util
    if importlib.util.find_spec("bpy") is None:
        import subprocess
        root=Path(__file__).resolve().parent
        subprocess.run(["node","blender.mjs","make.py"],cwd=root,check=True)
        subprocess.run([sys.executable,"sheet.py"],cwd=root,check=True)
        subprocess.run([sys.executable,"audit.py"],cwd=root,check=True)
        raise SystemExit(0)

import bpy, bmesh
import numpy as np
from mathutils import Vector, geometry
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from glbio import unpack_glb,write_glb
refs=root/'refs'
out=root/'out'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

def rect(u,v,U,V):
    return [(u,v),(U,v),(U,V),(u,V)]
def unit(v):
    return v/np.linalg.norm(v)

class Surface:
    def __init__(self):
        self.pts={}
        self.faces=[]
        self.texture=[]
    def face(self,pts,st,normal=None):
        a=np.array(pts,dtype=float)
        if normal is not None and np.dot(np.cross(a[1]-a[0],a[2]-a[0]),normal)<0:
            pts=pts[::-1]
            st=st[::-1]
        idx=[self.pts.setdefault(tuple(round(float(i),6) for i in p),len(self.pts)) for p in pts]
        assert len(set(idx))==len(idx)==len(st)
        self.faces.append(idx)
        self.texture.append(st)
    def save(self,name,limit,twosided=False):
        mesh=bpy.data.meshes.new('hard')
        mesh.from_pydata(list(self.pts),[],self.faces)
        obj=bpy.data.objects.new('hard',mesh)
        bpy.context.collection.objects.link(obj)
        layer=mesh.uv_layers.new(name='UVMap')
        for poly,st in zip(mesh.polygons,self.texture):
            for i,(u,v) in zip(poly.loop_indices,st):
                assert 0<u<1024 and 0<v<1024
                layer.data[i].uv=(u/1024,1-v/1024)
        assert not mesh.validate()
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update()
        bad=[e.index for e in bm.edges if not (e.is_boundary or e.is_contiguous)]
        if bad: raise ValueError((name,bad))
        print(name,'points',len(bm.verts),'triangles',len(bm.faces),'boundary',sum(e.is_boundary for e in bm.edges),'min edge',round(min(e.calc_length() for e in bm.edges),4))
        assert len(bm.faces)<=limit
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mesh.calc_loop_triangles()
        source=refs/('shaft.jpg' if 'parapet' in name else 'drop.jpg')
        write_glb(out/(name+'.glb'),mesh,source,twosided)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)

def basis(origin,axis,across,box):
    # Two physical vectors describe an oriented piece of the painting.
    inv=np.linalg.inv(np.array([axis,across],float).T)
    a,b,c,d=box
    return lambda p:np.array([a,b])+(inv@(np.array(p[:2])-origin))*[c-a,d-b]

def shadow(pts,wood=False):
    # Isometric UV projection of a narrow return, including the deep cut edges.
    p=np.array(pts)
    e=max((a-b for a in p for b in p),key=np.linalg.norm)
    u=unit(e)
    v=unit(np.cross(np.cross(p[1]-p[0],p[2]-p[0]),u))
    a=p@np.array([v,u]).T
    a-=a.min(0)
    box=(933,688,1015,1015) if wood else (614,688,673,1015)
    return a*min(170.,min(np.subtract(box[2:],box[:2])/np.maximum(1e-6,a.max(0))))+box[:2]

def restrain(xyz,uv,box=None):
    # Project UV excursions onto a map whose largest and smallest physical
    # texel pitches differ by at most 1.48. Usually a no-op.
    p=np.asarray(xyz); st=np.asarray(uv,float)
    edges=p[1:]-p[:1]
    Q,d,_=np.linalg.svd(edges,full_matrices=False)
    d=Q*d
    U,s,V=np.linalg.svd(np.linalg.solve(d,st[1:]-st[:1]))
    if s[0]<=1.485*s[1]: return st
    if s[0]>s[1]*2.1:return shadow(xyz)
    avg=(s[0]*1.48+s[1])/(1.48**2+1)
    new=np.vstack(([0,0],d@((U*[1.48*avg,avg])@V)))
    new-=new.mean(0)
    if not box:
        u,v=st.mean(0)
        if u>920 and v<200:box=(927,7,970,194)
        elif u>920:box=(929,210,1014,288)
        elif 635<u<810 and v<360:box=(647,8,807,349)
        elif 810<u<920 and v<360:box=(817,7,918,351)
        elif u>490 and u<635:box=(497,23,622,338)
        elif u<225 and v>802:box=(155,804,220,875)
        elif u<225:box=(7,687,218,794)
        elif v<550:box=(234,462,393,544)
        else:box=(234,688,378,821)
    box=np.array(box)
    new*=min(1,min((box[2:]-box[:2])/np.ptp(new,axis=0)))
    new+=np.clip(st.mean(0),box[:2]-new.min(0),box[2:]-new.max(0))
    return new

def heap(far=False):
    # The only unpaired edges on the original are the four sides of the tile.
    p,_,_,f,*_=unpack_glb(refs/'sw-heap.glb')
    edges=collections.Counter(tuple(sorted([tuple(p[a]),tuple(p[b])])) for face in f for a,b in zip(face,np.roll(face,1)))
    corners={a for pair,count in edges.items() if count==1 for a in pair}
    assert len(corners)==4
    m=Surface()
    verts=[]; cells=[]
    def pt(x,y,h):
        verts.append((x,y,h))
        return len(verts)-1
    tl,tr,bl,br=[pt(x+2,3-z,-y) for x,y,z in sorted(corners,key=lambda a:(-a[2],a[0]))]
    def cell(ids,uv=None):
        if not callable(uv) and uv is not None:
            coords=dict(zip(ids,uv))
            uv=lambda v:coords[verts.index(v)]
        cells.append((ids,uv))
    # coordinates read like a drawing, in metres from top left
    cabinet=basis((2.475,.048),(-.174,1.206),(-2.65,-.382),(647,8,807,349))
    leaf=basis((2.49,.061),(1.293,-.325),(.59,2.35),(497,23,622,338))
    clock=basis((1.98,.48),(.63,.555),(-1.89,2.145),(817,7,918,351))
    cushion=basis((1.777,1.589),(1.456,-.405),(.175,.63),(234,462,393,544))
    linen=basis((.939,2.414),(2.945,-.625),(.268,1.26),(8,688,218,793))
    table=basis((-.08,.907),(1.64,.252),(-.27,1.75),(927,209,1016,289))
    def crop(fun,box):
        return lambda p:np.clip(fun(p),box[:2],box[2:])
    cab=crop(cabinet,(647,8,807,349))
    door=crop(leaf,(497,23,622,338))
    dial=crop(clock,(817,7,918,351))
    bed=crop(linen,(8,688,218,793))
    pad=crop(cushion,(234,462,393,544))
    desk=crop(table,(927,209,1016,289))
    if far:
        b=pt(2.475,.048,.31); d=pt(.04,.91,.295)
        e=pt(1.397,1.142,.258); h=pt(.087,2.629,.31)
        i=pt(.93,2.957,.29); j=pt(1.434,2.37,.325)
        k=pt(3.32,1.855,.296); l=pt(3.953,1.754,.275)
        top=pt(1.98,.48,.35); g=pt(2.61,1.035,.32)
        r=pt(3.28,2.96,.32)
        cell([tl,b,g,top,e,d],cab)
        cell([b,tr,l,k,g],door)
        cell([d,e,h],desk)
        cell([h,e,top,g,j,i],dial)
        cell([g,k,j],[(337,462),(393,538),(236,541)])
        cell([j,k,r,i],bed)
        cell([k,l,br,r],[(164,807),(211,806),(214,873),(161,873)])
    else:
        a=pt(.047,.045,.177); b=pt(2.475,.048,.243); c=pt(3.945,.04,.201)
        d=pt(.043,.922,.265); e=pt(1.397,1.142,.165)
        x=pt(2.385,.686,.207); y=pt(1.206,.051,.225)
        pt(1.14,.565,.205)

        # Cornice, clock hood and projecting waist
        top=pt(1.98,.48,.329); g=pt(2.61,1.035,.334)
        cell([a,y,b,x,top,e,d],cab)
        u=pt(1.936,.538,.35); v=pt(2.554,1.086,.35)
        w=pt(1.927,.623,.307); z=pt(2.477,1.107,.306)
        s=pt(1.353,1.19,.327); t=pt(1.977,1.744,.324)
        q=pt(1.286,1.267,.335); r=pt(1.918,1.815,.332)
        n=pt(1.241,1.375,.281); o=pt(1.792,1.845,.285)
        h=pt(.087,2.629,.317); i=pt(.92,2.957,.304)
        bs=pt(.482,2.953,.316); j=pt(1.434,2.37,.30)
        la=pt(.276,2.399,.316); lb=pt(1.014,2.836,.313)
        cell([top,g,v,u],dial)
        cell([u,v,z,w],dial)
        cell([w,z,t,s],dial)
        cell([s,t,r,q],dial)
        cell([q,r,o,n],dial)
        cell([n,o,j,lb,la],dial)
        cell([la,lb,i,bs,h],dial)
        # Recessed edge from hood into door, shallow lit reveal.
        star=pt(2.475,.561,.126)
        dd=pt(2.53,.076,.173); de=pt(2.762,.92,.245)
        df=pt(3.305,1.144,.193)
        k=pt(3.568,1.789,.227); l=pt(3.946,1.718,.272)
        pt(3.102,.957,.242); mid=pt(3.941,.87,.23)
        cell([dd,c,mid,l,k,df,de],door)
        cell([b,dd,de,star,x])
        cell([x,star,de,g,top])
        cell([e,top,u,w,s])
        # Pillow pinched against the long clock case.
        p1=pt(3.235,1.19,.271); p2=pt(3.387,1.475,.297)
        p3=pt(3.4,1.824,.257); p4=pt(2.675,2.032,.331)
        p5=pt(1.935,2.176,.263); p6=pt(1.89,1.916,.227)
        p7=pt(2.235,1.474,.266); pt(2.7,1.67,.336)
        pinch=pt(2.672,1.302,.322)
        cell([p1,p2,p3,p4,p5,p6,p7,pinch],pad)
        cell([g,pinch,p7],door)
        cell([g,de,p1,pinch],door)
        # Rolled, buttoned ticking and its coiled end
        ta=pt(1.534,2.294,.257); tb=pt(2.316,2.126,.272)
        tc=pt(3.12,1.943,.25); td=pt(3.553,1.853,.276)
        te=pt(3.211,2.08,.332); tf=pt(3.222,2.604,.345)
        tg=pt(3.518,2.952,.302); th=pt(2.426,2.959,.292)
        ti=pt(1.097,2.953,.242)
        pt(1.555,2.566,.345); pt(2.401,2.49,.35)
        tlip=pt(3.872,1.917,.236); tm=pt(3.958,2.242,.248)
        tn=pt(3.938,2.825,.243)
        cell([ta,tb,tc,td,te,tf,tg,th,ti],bed)
        cell([td,tlip,tm,tn,tg,tf,te],[(183,807),(206,813),(217,832),(209,862),(181,872),(156,853),(160,823)])
        # Tilted table edge and the one turned leg in front of it.
        f1=pt(.049,.97,.208); f2=pt(1.298,1.186,.184)
        f3=pt(.04,2.522,.193); f4=pt(.906,1.63,.19)
        f5=pt(.122,1.006,.29); f6=pt(.421,1.06,.29)
        f7=pt(.47,1.289,.3); f8=pt(.202,1.301,.3)
        f9=pt(.324,1.752,.303); fa=pt(.553,1.713,.303)
        fb=pt(.641,1.896,.303); fc=pt(.388,2.116,.303)
        cell([f1,f2,f4,f3],desk)
        cell([f5,f6,f7,f8],[(927,8),(970,8),(970,42),(927,42)])
        cell([f8,f7,fa,f9],[(927,42),(970,42),(970,109),(927,109)])
        cell([f9,fa,fb,fc],[(927,109),(970,109),(970,149),(927,183)])
        cell([d,e,f2,f1],desk)
        cell([de,df,p1],door)
        cell([i,ti,ta,j,lb])
        cell([p5,p4,p3,td,tc,tb,ta],bed)
        cell([j,p6,p5,ta],bed)
        cell([ti,lb,j,ta],bed)
    # Constrained tessellation welds all the patches, including the black ground,
    # into one relief. No coincident underlay or buried faces.
    vs=[Vector((a,b)) for a,b,c in verts]
    pts,edges,faces,vi,ei,fi=geometry.delaunay_2d_cdt(vs,[],[s for s,_ in cells],0,1e-6)
    if len(pts)!=len(verts):
        raise ValueError(('crossed layout',len(verts),len(pts),[tuple(p) for p,id in zip(pts,vi) if not id]))
    for face,ids in zip(faces,fi):
        a=[verts[vi[i][0]] for i in face]
        xyz=[(x-2,-h,3-y) for x,y,h in a]
        def inside(ids):
            X,Y=np.mean(a,axis=0)[:2]
            hits=0
            for i,o in zip(ids,ids[1:]+ids[:1]):
                x,y,_=verts[i]; u,v,_=verts[o]
                if (y>Y)!=(v>Y) and X<x+(Y-y)*(u-x)/(v-y): hits+=1
            return hits%2
        uv=next((fun for ids,fun in reversed(cells) if inside(ids)),None)
        outer=any(p[2]==0 for p in a)
        tex=restrain(xyz,[uv(p) for p in a]) if uv else shadow(xyz,outer and not far)
        if uv==desk and np.min(np.asarray(tex)[:,0])>925:
            tex=(np.asarray(tex)-[968,244])*.93+[968,244]
        m.face(xyz,tex,(0,-1,0))
    m.save('sw-heap-b'+('-far' if far else ''),24 if far else 140)
def chairs():
    src,n,uv,faces,*_=unpack_glb(refs/'sw-chairs.glb')
    m=Surface()
    for i in range(4):
        pts=np.unique(src[(src[:,0]>i-2)&(src[:,0]<i-1)],axis=0)
        high=pts[pts[:,2]>.9]
        front=pts[np.isclose(pts[:,2],.622)]
        feet=pts[pts[:,2]==0]
        center=front[:,0].mean()
        width=np.ptp(front[:,0])/2
        backwidth=np.ptp(high[:,0])/2
        height=high[:,2].max()
        toe=feet[:,1].min()
        # In profile the seat's side pinches in and branches to the two feet.
        # The outside ridge of the back leg runs all the way to the crest.
        def pt(x,y,z):return [(center-x,y,z),(center+x,y,z)]
        F=pt(width,-.262,.622)
        A=pt(width-.127,-.256,.537)
        M=pt(width-.016,.04,.51)
        B=pt(width-.091,.153,.395)
        K=pt(backwidth,high[:,1].max()-(0 if i==2 else .02),height)
        E=pt(width-.012,.079,0)
        P=pt(width-.026,toe,0)
        def band(a,b,st):
            m.face([a[0],a[1],b[1],b[0]],st)
        backs=[(420,462,514,545),(294,561,433,673),(394,689,526,844),(420,462,514,545)]
        u,v,U,V=backs[i]
        band(F,M,rect(928,261,1016,210) if i!=2 else rect(932,738,1015,690))
        def backface(a,b):
            dx=(U-u)*.5
            mid=(u+U)*.5
            bot=dx*(b[1][0]-center)/backwidth
            band(a,b,[(u,v),(U,v),(mid+bot,V),(mid-bot,V)])
        backface(K,B)
        dx=(U-u)*.5
        mid=(u+U)*.5
        bot=dx*(M[1][0]-center)/backwidth
        band(M,K,[(mid-bot,V),(mid+bot,V),(U,v),(u,v)])

        band(B,A,[(645-(width-.091)*91,692),(645+(width-.091)*91,692),(645+(width-.127)*91,736),(645-(width-.127)*91,736)])
        band(A,F,[(300-(width-.127)*184,1001),(300+(width-.127)*184,1001),(300+width*184,985),(300-width*184,985)])
        def spike(ids,box,right):
            pts=[v[right] for v in ids]
            po=np.array(pts)
            # Follow the long axis of each turned spindle or wooden edge.
            x,y,X,Y=box
            lo=np.argmin(po[:,2]); hi=np.argmax(po[:,2])
            b=unit(po[hi]-po[lo])
            a=unit(np.cross(np.cross(po[1]-po[0],po[2]-po[0]),b))
            p=po@np.array([a,-b]).T
            p-=p.min(0)
            tex=(p-p.max(0)*.5)*min(244,min(np.array([X-x,Y-y])/np.maximum(1e-6,p.max(0))))+np.array([x+X,y+Y])*.5
            if ids==(F,A,P):tex[:,0]+=4
            if not right:pts.reverse();tex=tex[::-1]
            m.face(pts,tex)
        for k in (0,1):
            for ids in [(M,F,P),(F,A,P),(A,M,P),(M,A,B),(K,M,E),(B,K,E),(M,B,E)]:
                spike(ids,(55,888,89,1015) if ids==(F,A,P) else (760,690,831,1015) if P in ids else (612,690,674,1015) if E in ids else (758,689,831,1015),k)
    m.save('sw-chairs-far',96)

def parapet(far=False):
    m=Surface()
    # Section runs from the inner shadow under the rail across the worn crown.
    spans=[-2,-1.17,-.83,.83,1.17,2]
    def run(a,b,box,diva=False,divb=False):
        normal=(0,a[1]-b[1],b[0]-a[0])
        u,v,U,V=box
        xa=spans if diva else [-2,2]
        xb=spans if divb else [-2,2]
        # zipper the profiles without T junctions
        i=j=0
        while i<len(xa)-1 or j<len(xb)-1:
            x=xa[i];y=xb[j]
            ia=i+1<len(xa); ib=j+1<len(xb)
            if ia and ib:
                if xa[i+1]<xb[j+1] and xa[i+1]+xa[i]<2*xb[j+1]: ib=xa[i+1]>0 and len(xb)==2
                elif xb[j+1]<xa[i+1] and xb[j+1]+xb[j]<2*xa[i+1]: ia=xb[j+1]>0 and len(xa)==2
            p=[(x,*a),(y,*b)]
            if ib:j+=1;p.append((xb[j],*b))
            if ia:i+=1;p.append((xa[i],*a))
            tex=[(u+(X+2)*(U-u)/4,v if (Y,Z)==a else V) for X,Y,Z in p]
            m.face(p,tex,normal)
    # The two long paintings supply cut limestone and the rubbed strip on its crown.
    face=(12,649,800,622)
    pale=(361,142,877,131)
    top=(12,663,800,722)
    if not far:
        for s in [-1,1]:
            def strip(l,h,box,a=False,b=False):
                if s==-1:run(l,h,box,a,b)
                else:run(h,l,(box[0],box[3],box[2],box[1]),b,a)
            strip((s*.17,.88),(s*.2,.923),(361,207,877,199),True)
            strip((s*.2,.923),(s*.2,1.052),face)
            strip((s*.2,1.052),(s*.15,1.1),pale)
            strip((s*.2,0),(s*.2,.252),(916,726,12,667),True,True)
            strip((s*.2,.252),(s*.17,.30),(12,623,916,612),True,True)
        run((-.15,1.1),(.15,1.1),top)
        for i,(left,right) in enumerate(zip(spans,spans[1:])):
            if i%2==0:
                for z,sign,box in [(.88,-1,(359,196,359+158*(right-left),246)),(.30,1,(14,86,14+142*(right-left),134))]:
                    m.face([(left,-.17,z),(right,-.17,z),(right,.17,z),(left,.17,z)],rect(*box),(0,0,sign))
            else:
                post=[(left,-.17),(right,-.17),(right,.17),(left,.17)]
                for j,(a,b) in enumerate(zip(post,post[1:]+post[:1])):
                    x= (88 if i==1 else 5) if j%2==0 else 159
                    st=rect(x,159,x+44,230) if not j%2 else rect(465,136,489,181)
                    m.face([(*a,.88),(*b,.88),(*b,.30),(*a,.30)],st,(b[1]-a[1],a[0]-b[0],0))
    else:
        # Double-sided distance version. Retain both fasciae, both upper
        # surfaces and the two outside returns. The posts touch the strips
        # along straight runs, sharing corner vertices at their junctions.
        def band(z,Z,y,Y,cuts,box,s):
            u,v,U,V=box
            for a,b in zip(cuts,cuts[1:]):
                p=[(a,y,z),(b,y,z),(-2 if a+b<0 else 2,Y,Z)]
                m.face(p,[(u+(x+2)*(U-u)/4,v if h==z else V) for x,_,h in p],(0,s,0))
            # vertex at which the two fans meet
            i=next((i for i,(a,b) in enumerate(zip(cuts,cuts[1:])) if a+b>=0),len(cuts)-1)
            p=[(cuts[i],y,z),(-2,Y,Z),(2,Y,Z)]
            m.face(p,[(u+(x+2)*(U-u)/4,v if h==z else V) for x,_,h in p],(0,s,0))
        band(.88,1.1,-.17,-.2,[-2,-1.17,1.17,2],(12,605,800,648),-1)
        run((-.2,1.1),(.2,1.1),(12,614,800,696))
        run((.2,1.1),(.17,.88),(12,648,800,605))
        band(.3,0,-.17,-.2,[-2,-1.17,2],(916,667,12,739),-1)
        kerb=[(-2,-.17,.3),(-1.17,-.17,.3),(2,-.17,.3),(2,.17,.3),(-2,.17,.3)]
        for tri in [(0,1,4),(1,2,3),(1,3,4)]:
            points=[kerb[k] for k in tri]
            m.face(points,[(6+(x+2)*63,101+y*63) for x,y,z in points],(0,0,1))
        run((.17,.30),(.2,0),(916,667,12,739))
        for i,c in enumerate([-1,1]):
            x=88 if i==0 else 5
            a=c-.17
            b=c+.17
            m.face([(a,-.17,.88),(b,-.17,.88),(b,-.17,.30),(a,-.17,.30)],rect(x,159,x+44,230),(0,-1,0))
            X=a if not i else b
            m.face([(X,-.17,.88),(X,-.17,.3),(X,.17,.3),(X,.17,.88)],[(465,136),(465,181),(489,181),(489,136)],(1 if i else -1,0,0))
    m.save('sw-parapet'+('-far' if far else ''),24 if far else 90,far)

shutil.copyfile(refs/'sw-chairs.glb',out/'sw-chairs.glb')
heap(True)
heap()
chairs()
parapet()
parapet(True)
