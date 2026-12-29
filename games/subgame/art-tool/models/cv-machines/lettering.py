import blf, imbuf
from mathutils.geometry import convex_hull_2d
def make_sheet():
    W=1600;H=2864
    entries=[
        [('turbine',[(28,17),(-143,16)])],
        [('pump',[(26,19),(-142,21)]),('tank',[(35,15),(-139,12)])],
        [('pipe-straight',[(34,17),(-132,20)]),('ducts',[(32,19),(-138,15)])],
        [('pipe-bend',[(-29,36),(138,43)]),('pipe-valve',[(32,25),(-129,27)])],
        [('desk-control',[(24,26),(-144,18)])],
        [('switchgear',[(28,13),(-143,19)]),('cable-drum',[(-34,17),(130,19)])],
        [('crane',[(21,11),(-144,18)])]]
    heights=[478,382,266,332,425,353,575]
    pairs=[]
    for row,hh in zip(entries,heights):
        pairs.append((row,hh))
    H=sum(heights)+118
    data=np.empty((H,W,3),np.float32)
    data[:]=[217,216,208]
    data[:86]=[34,44,45]
    data[86:91]=[201,132,46]
    labels=[]
    def label(x,y,txt,size,color=(.11,.15,.15),right=False):
        labels.append((x,y,txt,size,color,right))
    label(42,56,'Station machinery',40,(.93,.93,.89))
    label(1558,53,'11 MODELS    /    UNLIT    /    '+f'{sum(counts.values()):,}'+' TRIANGLES',18,(.83,.83,.78),True)
    y=105
    items=[]
    for row,hh in pairs:
        ww=(W-48)//len(row)
        for i,(m,angles) in enumerate(row):
            x=24+ww*i
            if i:data[y+10:y+hh-13,x:x+1]=[174,175,166]
            data[y+hh-1:y+hh,x+16:x+ww-16]=[169,170,163]
            data[y+19:y+40,x+18:x+24]=[181,103,22]
            label(x+35,y+38,m,26)
            label(x+ww-18,y+37,str(counts[m])+' TRI',15,(.34,.36,.34),True)
            for j,(a,e) in enumerate(angles):
                X=x+(j+.5)*ww*.5
                Y=y+49+(hh-64)*.5
                w=ww*.5-39
                h=hh-90
                items.append((m,a,e,X,Y,w,h))
                _,rot,center,dims=view(m,a,e)
                s=min(w/dims.x,h/dims.y)
                # Soft contact on the proof ground only. No geometry or shadows exported with a model.
                mask=data[y+45:y+hh-2,x+int(j*ww/2)+2:x+int((j+1)*ww/2)-2]
                yy,xx=np.ogrid[y+45:y+hh-2,x+int(j*ww/2)+2:x+int((j+1)*ww/2)-2]
                corners=[rot@v.co for o in assets[m] for v in o.data.vertices if v.co.z<.001]
                hull=convex_hull_2d([p.xy for p in corners])
                outline=[(X+(corners[k].x-center.x)*s,Y-(corners[k].y-center.y)*s) for k in hull]
                occlusion=np.full(mask.shape[:2],1e5)
                for k,(x1,y1) in enumerate(outline):
                    x2,y2=outline[(k+1)%len(outline)]
                    if hypot(x2-x1,y2-y1)<1e-4:continue
                    if m=='pipe-bend' and hypot(x2-x1,y2-y1)>s*.17:continue
                    t=np.clip(((xx-x1)*(x2-x1)+(yy-y1)*(y2-y1))/((x2-x1)**2+(y2-y1)**2),0,1)
                    dist=np.hypot(xx-x1-t*(x2-x1),yy-y1-t*(y2-y1))
                    occlusion=np.minimum(occlusion,dist)
                f=occlusion if m!="pipe-bend" else occlusion*.75
                mask-=(59*np.exp(-.153*f)+24*np.exp(-.082*f))[:,:,None]
        y+=hh
    proof('layout',W,H,items)
    sheet=bpy.data.images.load(str(root/'tmp/layout.png'))
    raw=np.empty(W*H*4,dtype=np.float32);sheet.pixels.foreach_get(raw)
    raw=raw.reshape(H,W,4)[::-1]
    print('render data range',raw.min(),raw.max())
    a=raw[:,:,3:4]
    data=data*(1-a)+raw[:,:,:3]*a*255.
    save_image('tmp/paper.png',data)
    buff=imbuf.load(str(root/'tmp/paper.png'))
    with blf.bind_imbuf(0,buff):
        for x,y,t,size,c,right in labels:
            blf.size(0,size)
            if right:x-=blf.dimensions(0,t)[0]
            blf.color(0,*c,1)
            blf.position(0,x,H-y,0)
            blf.draw_buffer(0,t)
    imbuf.write(buff,filepath=str(root/'out/sheet.png'))
    print('Sheet',W,H)
if 'quick' not in args:make_sheet()
