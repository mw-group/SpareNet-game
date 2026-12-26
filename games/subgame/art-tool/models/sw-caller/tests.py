import controls as c,form,proof
from inspect_mesh import check
import numpy as np
body=form.body()
data=[proof.triangulate(m) for m in [body,form.stool()]]
def evaluate(pose,name):
    deform=pose.skin(body)
    dd=[(deform,*data[0][1:]),data[1]]
    print(name,'bell',pose.parts['bell'][0]+pose.parts['bell'][1]@form.D*(140*pose.parts['bell'][2]))
    check(dd,True)
    a,b=deform.min(0)*.001,deform.max(0)*.001
    proof.render(name,dd,75 if name!='fall' else -13,4 if name!='fall' else 23,max(1.63,b[2]*1.1) if name!='fall' else 1.36,(0,-.18,b[2]/2) if name!='fall' else (.88,-.15,.3),492 if name!='fall' else 940,950 if name!='fall' else 600,aa=1)
for mode in ('sky','knees','fall'):evaluate(c.test_pose(mode,body),mode)
for t in (0,28,45,61,73,102):evaluate(c.idle(t),'pose'+str(t))
