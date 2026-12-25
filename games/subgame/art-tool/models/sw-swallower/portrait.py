"""Reshape the existing head cage after unwrapping. The original cage is also
our UV template. Keeping it through packing locks all the unrelated details,
down to the individual brush marks and the catchlights of the eyes.
"""
from rig import *

# Sections at the rear, working up through the nuchal crease and occiput.
# Radius, rear depth, centre height, side depth, height lost at the temples.
# All the sculpt tables are in millimetres.
NAPE = [
    None,
    None,
    (347,    8,3667,-442,79),
    (344,  -12,3717,-448,85),
    (331,  -47,3751,-455,85),
    (312,  -94,3771,-463,60),
    (318,  -78,3793,-471,58),
    (324,  -65,3828,-477,56),
    (322,  -56,3878,-486,54),
    (323,  -61,3930,-493,51),
    (316,  -77,3979,-502,47),
    (305, -105,4019,-512,40),
    (283, -147,4057,-531,35),
]
# Horizontal sections through the ear, from the cheek to the groove behind
# the helix. The narrow return on the fourth and fifth columns exposes the
# back of the ear. These are continuous with the scalp on all four edges.
EAR = [
    [(349,-628,3628),(353,-550,3641),(354,-510,3643),(360,-467,3651),(351,-418,3660),(339,-361,3673)],
    [(351,-642,3647),(355,-555,3661),(380,-506,3650),(399,-475,3658),(376,-442,3662),(330,-382,3698)],
    [(346,-649,3683),(348,-554,3704),(394,-523,3676),(412,-475,3682),(381,-432,3698),(330,-383,3726)],
    [(330,-651,3716),(340,-554,3739),(384,-509,3719),(410,-451,3729),(383,-421,3740),(318,-381,3759)],
    [(315,-651,3764),(344,-553,3779),(369,-485,3765),(422,-434,3783),(391,-402,3787),(311,-381,3806)],
    [(304,-652,3815),(327,-551,3821),(359,-496,3824),(431,-427,3855),(400,-393,3845),(307,-380,3854)],
    [(293,-652,3854),(332,-555,3862),(370,-504,3874),(419,-450,3908),(395,-421,3912),(306,-376,3881)],
    [(288,-669,3905),(323,-566,3901),(354,-521,3933),(379,-475,3938),(340,-407,3913),(307,-365,3905)],
    [(276,-680,3964),(292,-582,3922),(307,-525,3911),(311,-465,3903),(303,-403,3917),(287,-337,3953)]
]
# Corresponding landmarks on the side view in nape.png, from the root to the
# far edge of the ear. The soft lobule turns under much sooner than the rim.
PINNA = [
    [(1057,469),(1104,492),(1156,502),(1186,502),(1211,486),(1250,448)],
    [(1056,431),(1114,449),(1157,461),(1183,458),(1206,448),(1256,433)],
    [(1052,412),(1118,407),(1157,435),(1201,437),(1218,431),(1263,418)],
    [(1053,387),(1109,376),(1146,398),(1216,407),(1232,401),(1273,391)],
    [(1054,348),(1113,342),(1155,355),(1238,364),(1255,366),(1286,352)],
    [(1055,306),(1116,310),(1167,313),(1251,310),(1263,310),(1294,308)],
    [(1054,266),(1119,273),(1165,259),(1236,259),(1244,251),(1288,257)],
    [(1053,228),(1111,248),(1158,231),(1192,230),(1232,238),(1285,225)],
    [(1057,190),(1105,204),(1149,215),(1191,219),(1246,218),(1282,206)]
]
# Radii, centre y, height, downward tilt to forehead and offset along depth.
# Progressively closer meridians turn the top over into the pole.
DOME = [(254,343,-553,4067,47,-9),
        (184,250,-562,4138,23,-14),
        (97,135,-569,4185,6,-8)]

# Stagger the vertical intervals over the parietal arc. From the front or
# behind, neighbouring meridians contribute to the round outline in turn.
PARIETAL = [
    [(236,-628,4087),(261,-555,4058),(280,-468,4024),(266,-409,4033),(236,-359,4059),
     (193,-311,4082),(145,-270,4100),(98,-242,4109)],
    [(159,-609,4154),(184,-562,4140),(210,-502,4118),(204,-448,4115),(180,-412,4124),
     (150,-376,4137),(116,-351,4146),(76,-335,4154)],
    [( 74,-590,4190),( 98,-569,4185),(121,-533,4174),(115,-503,4173),( 97,-483,4178),
     ( 76,-464,4183),( 56,-455,4187),(38,-451,4190)]
]

def finish_head(m,ob):
    mesh=ob.data
    for vertex,src in zip(mesh.vertices,mesh.attributes['orig'].data):
        k=src.value
        if ('head',k) not in m.param:continue
        u,vv,z=m.param['head',k]
        h,j=divmod(k,32)
        a=abs(j-16)
        s=1 if j>16 else -1
        t=a*pi/16
        p=np.array(vertex.co)*1000
        if h==16: # Pole
            a=8
        elif h>=13:
            r,d,y,H,tilt,off=DOME[h-13]
            c=cos(t)
            q=np.array((s*r*sin(t),y-d*c+off*c*c,H-tilt*c))
            if 7<=a<=14:q=np.array(PARIETAL[h-13][a-7])*np.array((s,1,1))
            # Preserve the forehead and its transition to the brow ridge.
            p=lerp(p,q,ramp(2,7,a) if h==13 else 1)
        elif h>=2 and a>=6:
            r,b,H,y,tilt=NAPE[h]
            f=ramp(2,6,h)*ramp(14,11,h)
            angle=t-f*.209*ramp(16,11,a)
            c=-cos(angle)
            q=np.array((s*r*sin(angle),y+(b-y)*c,H-tilt*(1-c)))
            if a==12 and h>=10:q=np.array([(263,-273,3943),(252,-278,3989),(233,-283,4025)][h-10])*np.array((s,1,1))
            p=lerp(p,q,ramp(6,11,a))
            if 4<=h<=12 and a<=11:
                p=np.array(EAR[h-4][a-6])*np.array((s,1,1))
        if 4<=h<=12 and 6<=a<=11:
            U,V=PINNA[h-4][a-6]
        else:
            U=1180+.72*(p[1]+480)
            V=344-.86*(p[2]-3793)
        # Keep the first two rings fixed, including the normals shared with
        # the shoulder wash at the base of the neck.
        if 2<=h<16 and (a>=6 or h>=13):
            vertex.co=p*.001
            m.pos[k]=p*.001
        # Keep both portrait coordinates and an independent ear chart. Absolute
        # meridian number runs 0 at the nose to 16 at the centre of the nape.
        m.param['head',k]=(u,vv,z,a,h,U,V)
    mesh.update()
