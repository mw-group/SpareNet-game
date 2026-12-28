import numpy as np, struct, json, io
from PIL import Image, ImageDraw
from pathlib import Path

def unpack(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+n])
    def view(i):
        v=g['bufferViews'][i]
        start=28+n+v.get('byteOffset',0)
        return b[start:start+v['byteLength']]
    def acc(i):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    tex=np.array(Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))) if 'images' in g else None
    for ob in g['nodes']:
        mesh=g['meshes'][ob['mesh']]
        for p in mesh['primitives']:
            att=p['attributes']
            v=acc(att['POSITION'])[:,[0,2,1]]*[1,-1,1]
            t=acc(p['indices']).reshape(-1,3)
            c=acc(att['COLOR_0']) if 'COLOR_0' in att else acc(att['TEXCOORD_0'])
            yield v,t,c,tex,ob['name']
def render(obj,az=25,el=25,S=384,pad=1.0,s=2):
    vs=np.vstack([p[0] for p in obj])
    center=(vs.max(0)+vs.min(0))/2
    a,e=np.deg2rad([az,el])
    ca,sa,ce,se=np.cos(a),np.sin(a),np.cos(e),np.sin(e)
    mat=np.array([[ca,sa,0],[sa*se,-ca*se,-ce],[sa*ce,-ca*ce,se]])
    w=S*s
    fac=w/(1.47*max(np.ptp(vs,axis=0))*pad)
    z=np.full((w,w),-np.inf)
    img=np.full((w,w,3),[239,236,225],dtype='uint8')
    for v,t,c,tex,ob in obj:
        v=(v-center)@mat.T*fac+w/2
        if tex is None: c=255*np.clip(np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055),0,1)
        for tri in t:
            xyz=v[tri]
            x,y=np.maximum(0,np.floor(xyz[:,:2].min(0)).astype(int))
            r,b=np.minimum(w,np.ceil(xyz[:,:2].max(0)).astype(int)+1)
            if r<=x or b<=y: continue
            ax,ay,az=xyz[0]
            bx,by,bz=xyz[1]-xyz[0]
            cx,cy,cz=xyz[2]-xyz[0]
            det=bx*cy-by*cx
            if abs(det)<1e-7: continue
            dy,dx=np.ogrid[y:b,x:r]
            u=((dx-ax)*cy-(dy-ay)*cx)/det
            h=((dy-ay)*bx-(dx-ax)*by)/det
            d=az+bz*u+cz*h
            valid=(u>=-1e-6)&(h>=-1e-6)&(u+h<=1.000001)&(d>z[y:b,x:r])
            z[y:b,x:r][valid]=d[valid]
            vals=c[tri]
            col=vals[0]+(vals[1]-vals[0])*u[valid,None]+(vals[2]-vals[0])*h[valid,None]
            if tex is not None:
                U,V=(col*tex.shape[0]-.5).T
                i=U.astype(int); j=V.astype(int)
                A=(U-i)[:,None]; B=(V-j)[:,None]
                col=(tex[j,i]*(1-A)+tex[j,i+1]*A)*(1-B)+(tex[j+1,i]*(1-A)+tex[j+1,i+1]*A)*B
            img[y:b,x:r][valid]=col.clip(0,255)
    return Image.fromarray(img).resize((S,S),Image.Resampling.LANCZOS)
def grid(names,fn,views,S,src='out',pad=1,s=2):
    board=Image.new('RGB',(S*len(views),S*len(names)))
    for j,name in enumerate(names):
        obj=list(unpack(src+'/'+name+'.glb'))
        for i,(a,e) in enumerate(views):
            board.paste(render(obj,a,e,S,pad,s),(i*S,j*S))
        ImageDraw.Draw(board).text((6,j*S+4),name,fill='#314063',font_size=17)
    board.save(fn)
if __name__=='__main__':
    grid([k+'-'+v for k in ['door','home','parcel'] for v in 'abc'],'tmp/references.png',[(0,10),(42,36),(-133,28),(0,84)],238,'refs',.95)
