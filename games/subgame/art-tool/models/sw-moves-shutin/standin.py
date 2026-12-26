"""Neutral scale figure for the Workbench contact strips only, metres.
Profile and overhead share the same camera scale, root and player positions.
No preview geometry is written to the game asset.
"""
from math import cos,sin,pi
import numpy as np

times={'gulp':(1.32,1.48,1.60,1.80,2.00,2.30),
       'gulp-hold':(0,.15,.32,.51,.68,1.10)}
scale=139
def station(j):
    return 32+256*j+128+.51*scale
def figure():
    verts=[];faces=[];values=[]
    def form(profile,tone,side=1):
        count=24
        for i,(z,x,y,a,b) in enumerate(profile):
            o=len(verts)
            for j in range(count):
                w=2*pi*j/count
                verts.append((side*x+a*cos(w),-.95+y+b*sin(w),z))
            if i:
                for j in range(count):
                    l=o+j;r=o+(j+1)%count
                    faces.append((l-count,r-count,r,l))
                    values.append(tone)
            else:
                faces.append(tuple(range(o+count-1,o-1,-1)))
                values.append(tone)
        faces.append(tuple(range(o,o+count)))
        values.append(tone)
    # The padded chest fills 0.50 m of depth. Shoulder span including
    # the two upper arms is 0.50 m. The man faces Blender +Y.
    form([(.84,0,-.013,.114,.127),(.97,0,-.021,.15,.145),
          (1.085,0,-.012,.131,.139),(1.18,0,0,.158,.195),
          (1.30,0,0,.172,.25),(1.39,0,0,.181,.238),
          (1.49,0,-.003,.176,.144),(1.52,0,0,.142,.101),
          (1.55,0,.003,.076,.072)],1)
    form([(1.49,0,0,.073,.078),(1.605,0,.023,.059,.063)],0)
    form([(1.554,0,.074,.041,.047),(1.578,0,.05,.064,.075),
          (1.616,0,.03,.078,.095),(1.657,0,.026,.081,.099),
          (1.69,0,.017,.083,.111),(1.735,0,.012,.085,.109),
          (1.774,0,.01,.065,.085),(1.795,0,.003,.036,.05),
          (1.8,0,.003,.022,.025)],3)
    form([(1.63,0,.113,.018,.022),(1.65,0,.122,.015,.029),(1.678,0,.11,.011,.016)],3)
    for s in (-1,1):
        form([(.007,.114,s*.022+.071,.06,.134),(.05,.114,s*.022+.067,.061,.137),
              (.076,.114,s*.022+.032,.054,.096),(.122,.113,s*.022,.047,.062)],0,s)
        form([(.09,.11,s*.022,.046,.056),(.19,.112,s*.02,.043,.051),
              (.346,.103,-.028+s*.028,.068,.073),(.479,.099,.021+s*.031,.063,.069),
              (.56,.096,.012+s*.035,.065,.084),(.77,.083,-.002+s*.015,.087,.106),
              (.927,.074,-.01,.082,.117),(.99,.068,-.01,.078,.111)],1 if s>0 else 0,s)
        form([(.703,.205,.098,.023,.029),(.79,.204,.093,.033,.058),
              (.859,.201,.074,.032,.041),(.987,.197,.026,.048,.06),
              (1.115,.193,-.041,.046,.056),(1.265,.187,-.008,.055,.072),
              (1.403,.184,.011,.066,.081),(1.47,.177,.012,.066,.079),
              (1.51,.171,.01,.043,.055)],2 if s>0 else 0,s)
    return np.array(verts),faces,values
def stage(scene,shots,height):
    import bpy
    from asset import rx,rz,v
    mesh=bpy.data.meshes.new('Scale guide')
    points,faces,tones=figure()
    verts=[];indices=[]
    for _,a,e,x,y,s,_ in shots:
        off=len(verts)
        verts.extend((points@(rx(e)@rz(-a)).T)*s+v(x,0,height-y))
        indices.extend(tuple(i+off for i in f) for f in faces)
    mesh.from_pydata(verts,[],indices)
    for l in (.095,.164,.245,.302):
        mat=bpy.data.materials.new('Grey')
        mat.diffuse_color=(l*.91,l,l*1.08,1.)
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',np.asarray(tones*len(shots),dtype='i'))
    obj=bpy.data.objects.new('Scale guide',mesh)
    scene.collection.objects.link(obj)
    return obj
