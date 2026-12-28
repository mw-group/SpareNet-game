"""Shared anchor points for the turned bottles and their painted shadows."""
from random import Random
def row(j):
    rdm=Random(823+13*j)
    for i in range(21):
        x=(i-10)*.137+rdm.uniform(-.017,.017)
        y=rdm.uniform(3.015,3.088)
        h=rdm.uniform(.209,.309)
        r=rdm.uniform(.029,.045)
        key='b'+str((j*3+i*4+rdm.randint(0,3))%7)
        yield x,y,h,r,key,rdm.randrange(3)
