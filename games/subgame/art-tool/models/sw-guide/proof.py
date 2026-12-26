"""Orthographic wire registration and quick unlit working proofs."""
from atelier import *
from PIL import Image,ImageDraw
from portrait import *
def overlay(m):
    image=Image.open('plates.png').convert('RGBA').crop((0,0,1300,715))
    scale=3
    layer=Image.new("RGBA",(image.width*scale,image.height*scale))
    draw=ImageDraw.Draw(layer)
    for side in [True,False]:
        for f in m.f:
            if side and np.mean([m.p[i][0] for i in f])<0:continue
            P=[]
            for j in f:
                x,d,h=unpoint(m.p[j])
                P.append(((d if side else x+368)*scale,(h-(9 if side else 0))*scale))
            draw.line(P+[P[0]],fill=(10,77,94,170),width=2)
    Image.alpha_composite(image,layer.resize(image.size,Image.Resampling.LANCZOS)).save("tmp/wire.png")
if __name__=='__main__':
    m=Mesh('body');e=Mesh('eyes')
    portrait(m,e);overlay(m)


def render(meshes,atlas,target,height,res=(480,540),angle=0,elev=0,pose=None,cut=None,bg=(131,125,120)):
    W,H=res;zbuf=np.full((H,W),10000.);img=np.zeros((H,W,3))+bg
    R=rot(X,elev)@rot(Z,angle)
    for m in meshes:
        ps=np.array(m.p) if pose is None else pose.skin(m)
        p=(ps-target)@R.T
        p=p[:,[0,2,1]]*[H/height,-H/height,1]+[W/2,H/2,0]
        for f,UV,t in zip(m.f,m.uv,m.tex):
            P=p[f];a,b,c=P[:,:2]
            T=np.array([a-c,b-c]).T
            if abs(np.linalg.det(T))<.005:continue
            x,y=np.maximum(0,np.ceil(P[:,:2].min(0))).astype(int)
            r,e=np.minimum([W-1,H-1],np.floor(P[:,:2].max(0))).astype(int)
            if x>r or y>e:continue
            j,i=np.mgrid[y:e+1,x:r+1].reshape(2,-1)
            ab=np.linalg.inv(T)@(np.stack([i,j])-c[:,None])
            w=np.array([*ab,1-ab.sum(0)]).T
            dep=w@P[:,2]
            good=(w.min(1)>=-1e-5)&(dep<zbuf[j,i])
            if not np.any(good): continue
            i=i[good];j=j[good]
            U,V=(w[good]@np.array(UV)-.5).T
            C=sample(cut if t else atlas,U,V)
            good2=C[:,3]>128 if t else np.ones(len(i),bool)
            zbuf[j[good2],i[good2]]=dep[good][good2]
            img[j[good2],i[good2]]=C[good2,:3]
    return img
def proof_face():
    m=Mesh('body');e=Mesh('eyes')
    portrait(m,e);overlay(m)
    img=np.full((1024,1024,3),-1.)
    paint_face(img,m);pad(img)
    saveimg('tmp/skin.jpg',img[:512,:512])
    saveimg('tmp/head.png',np.hstack([render([m,e],img,v(0,-43,1596),190,angle=a) for a in [0,40,90]]))


def checkface():
    from hair import hair,paint_hair
    from rig import pose
    m=Mesh('body');e=Mesh('eyes');a=Mesh('hair')
    portrait(m,e);overlay(m);hair(a,m)
    img=np.full((1024,1024,3),-1.)
    paint_face(img,m);cut=paint_hair(img,a);pad(img)
    saveimg('tmp/hair.jpg',img)
    def shot(name,angle):
        p=pose(name)
        return render([m,e,a],img,p.transform('head',v(0,-51,1586)),260,angle=angle,elev=-6 if name=='lamp' else 0,pose=p,cut=cut)
    saveimg('tmp/check.png',np.vstack([np.hstack([shot(n,a) for n,a in group]) for group in [[('lamp',-9),('you',0),('closed',0)],[('you',-40),('you',-90),('lamp',-65)]]]))

