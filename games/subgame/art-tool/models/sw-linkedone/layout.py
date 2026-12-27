from controls import *
# sheet coordinates. Orthographic inspection, with one scale per distance.
W,H=1600,5500
DETAILS=[3480,4270,5060]
def view_mat(az,el):
    r,e=radians(az),radians(el)
    right=v(cos(r),sin(r),0);eye=v(sin(r)*cos(e),-cos(r)*cos(e),sin(e))
    return np.stack((right,np.cross(eye,right),eye),1)
def plates(m):
    def add(name,t,az,el,x,y,w,h,scale=None,mask=False):
        p=m.V if name=='bind' else m.deform(pose(name,t))
        q=view_mat(az,el)
        if scale is not None:
            mid=v(0,-40,156)@q
        else:
            mid=((p@q).max(0)+(p@q).min(0))/2
            scale=min(w/np.ptp((p@q)[:,0]),h/np.ptp((p@q)[:,1]))
        pos=(p@q-mid)*scale+v(x,H-y,0)
        c.append((pos,mask))
    c=[]
    add('bind',0,26,14,539,313,1010,429)
    add('bind',0,151,58,1305,312,516,437)
    for r,(a,e) in enumerate([(0,10),(90,8),(180,40),(135,37)]):
        add('bind',0,a,e,200+400*r,739,366,241)
    for x in (0,533,1066):
        for y,f in [(1199,.16),(1439,.048)]:
            for j,az in enumerate((0,180)):
                add('bind',0,az,29,x+110+j*213,y,0,0,f)
    for i,a in enumerate([0,45,90,180]):
        add('bind',0,a,27 if i!=2 else 6,200+400*i,1652,349,163,mask=True)
    for i,(n,az,el) in enumerate([('brace',30,11),('reach',-53,36),('roll',-58,44),('curl',80,69)]):
        add(n,0,az,el,200+400*i,1936,368,212)
    for i in range(10):
        add('lies',i*9,8,17,i*160+80,2218,0,0,.102)
        add('crawls',round(i*3.3),16,51,i*160+80,2465,0,0,.091)
    # Additional overhead study on ink
    for j,(a,e) in enumerate([(65,58),(-116,24),(157,62)]):
        add('bind',0,a,e,266+j*533,2712,490,166)
    # Magnified studies of the undivided mesh. Allow 100 px overscan.
    for y,(mid,angle,elev,zoom) in zip(DETAILS,[
        (v(292,-684,66),-7,21,1.84),
        (v(-26,-190,316),-126,57,.66),
        (v(237,776,73),114,49,1.10)]):
        q=view_mat(angle,elev)
        pos=(m.V-mid)@q*zoom+v(800,H-y,0)
        c.append((pos,y))
    return c
