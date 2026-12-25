# Modules consumed by the reference publisher and numerical validator.
from drape import *
def frames(n):return np.unique(np.r_[np.arange(0,lengths[n]),lengths[n]])
