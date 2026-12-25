# Detached props, in hand-local space. Their own atlases use the same
# painted swatches and grain coordinates as the equipped version.
def lid(m):
    V=-X; H=Z; U=Y
    org=U*82
    chart('shFront',294,294);chart('shBack',272,272);chart('shEdge',198,45)
    n=16
    def polar(j,r):
        t=2*pi*j/n
        return .5+r*cos(t),.5+r*sin(t)
    rows=[(256,-12,.455),(273,-14,.48),(280,-7,.5),(280,13,.5),(270,20,.48),(244,9,.432),(76,25,.135),(60,49,.107),(35,63,.060)]
    for i,(r,z,rad) in enumerate(rows):
        a=[m.pt(org+V*r*cos(t)+H*r*sin(t)+U*z,'foreL') for j,t in ring(n)]
        if i in (0,len(rows)-1):
            c=m.pt(org+U*(68 if i else -12),'foreL')
            for j in range(n):
                m.face([c,a[j],a[(j+1)%n]],[(.5,.5),polar(j,rad),polar(j+1,rad)],'shFront' if i else 'shBack',not i)
        if i==3:m.strip('shEdge',prev,a,0,1)
        elif i:
            for j in range(n):
                h=(j+1)%n
                m.face([prev[j],prev[h],a[h],a[j]],[polar(j,prad),polar(h,prad),polar(h,rad),polar(j,rad)],'shFront' if i>3 else 'shBack')
        prev=a;prad=rad
    # The bridge handle and the broad hide loop terminate on the back board.
    chart('handle',196,124);chart('rawhide',195,151)
    for key,x,pattern in [
        ('handle',0,[(-85,70),(-85,26),(-64,0),(64,0),(85,26),(85,70)]),
        ('rawhide',131,[(-79,70),(-72,3),(-50,-36),(0,-53),(50,-36),(72,3),(79,70)])]:
        for i,(z,y) in enumerate(pattern):
            center=x*V+z*H+y*U
            end=i==0 or i==len(pattern)-1
            p0=pattern[max(0,i-1)];p1=pattern[min(i+1,len(pattern)-1)]
            T=unit((p1[0]-p0[0])*H+(p1[1]-p0[1])*U)
            if end:T=U*(-1 if not i else 1)
            side=np.cross(T,V)
            if key=='handle':
                r=19 if end else 15
                a=[m.pt(center+r*(V*cos(t)+side*sin(t)),'foreL') for j,t in ring(6)]
            else:
                a=[m.pt(center+V*(21*dx)+side*(7*dy),'foreL') for dx,dy in [(1,1),(-1,1),(-1,-1),(1,-1)]]
            if i:m.strip(key,prev,a,(i-1)/(len(pattern)-1),i/(len(pattern)-1))
            prev=a
def propfile(m,path,size,layout,basis,origin):
    # Each entry is a disjoint rectangle except the two polar shield charts
    # which share the empty corners of their bounding boxes.
    uv=[]
    for key,face in zip(m.group,m.tex):
        x,y,w,h=layout[key]
        uv.append(v(x,y)+np.array(face)*v(w,h))
    srcuv=m.uv if hasattr(m,'uv') else None
    m.uv=np.asarray(uv)
    img='tmp/'+path+'.jpg'
    paint([m],size,img)
    data=np.column_stack([m.F.ravel(),m.uv.reshape(-1,2)])
    uniq,ind=np.unique(data,axis=0,return_inverse=True)
    vi=uniq[:,0].astype(int)
    points=((np.array(m.p)[vi]-origin)@basis.T*.001).astype('<f4')
    uv=(uniq[:,1:]/size).astype('<f4');uv[:,1]=1-uv[:,1]
    normals=(m.N[vi]@basis.T).astype('<f4')
    m.uv=srcuv
    # Reuse the GLB buffer writer, keeping the object unparented and unskinned.
    global g,buf
    hero,hero_buffer=g,buf
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Ink'),scene=0,scenes=[dict(nodes=[0])],
           nodes=[dict(name=m.name,mesh=0)],meshes=[],accessors=[],bufferViews=[],
           materials=hero['materials'],textures=hero['textures'],extensionsUsed=hero['extensionsUsed'])
    buf=bytearray()
    attributes=dict(POSITION=acc(points,mins=True),NORMAL=acc(normals),TEXCOORD_0=acc(uv))
    g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attributes,indices=acc(ind.ravel().astype('<u2'),'SCALAR'),material=0)]))
    g['images']=[dict(bufferView=chunk(open(img,'rb').read()),mimeType='image/jpeg',name=path)]
    savegl('out/'+path+'.glb',g,buf)
    g,buf=hero,hero_buffer
def props():
    m=Model('shield');lid(m);m.make()
    propfile(m,'sw-lid',512,dict(shFront=(5,5,294,294),shBack=(235,235,272,272),
            shEdge=(309,5,198,45),handle=(310,61,196,124),rawhide=(6,354,195,151)),GL,v(0,0,0))
    bpy.data.objects.remove(m.obj,do_unlink=True)
    G,Q=rest['gripR'];D,A,B=Q.T
    propfile(models['sword'],'sw-sword',256,dict(blade=(5,5,87,246),hilt=(102,5,149,178),
            pommel=(102,193,58,58),point=(170,193,49,49)),np.stack([A,D,-B]),G*1000-41*D)
props()
