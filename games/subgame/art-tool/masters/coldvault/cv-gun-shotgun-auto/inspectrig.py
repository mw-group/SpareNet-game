import numpy as np
class Matrix(np.ndarray):
 def __new__(cls, a):return np.array(a).view(cls)
 @property
 def translation(self):return self[:3,3]
 def inverted(self):return np.linalg.inv(self)
def mt(p,q):
 x,y,z,w=q
 return Matrix([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y,p[0]],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x,p[1]],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y,p[2]],[0.,0.,0.,1.]])
