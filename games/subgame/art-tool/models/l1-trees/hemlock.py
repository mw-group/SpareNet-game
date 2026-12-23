"""Pine distance mesh. Three relief steps and four painted edges.
The two centre boughs share a long skirt, with the upper one in the paint.
Both the stake and its folded underside belong to the same closed skin.
"""
from pathlib import Path
import numpy as np

def profile(s,paint=True):
    toe=[(.401,.040,-.4),(-.29,.294,-.4),(-.129,-.337,-.4)]
    stem=[(.191,.043,1.955),(-.314,.213,1.955),(-.15,-.211,1.955)]
    bottom=[(1.75,.368,1.513),(.056,1.75,1.735),(-1.75,.58,1.642),
            (-1.214,-1.481,1.73),(.61,-1.75,1.904)]
    collar=[(1.079,.032,2.568),(-1.044,1.148,2.707),(-.635,-1.12,2.667)]
    middle=[(.012,1.591,2.814),(-1.553,.749,2.836),
            (-1.016,-1.421,2.922),(1.307,-.774,2.675)]
    throat=[(.848,.578,5.211),(-.771,.11,5.192),(.539,-1.097,5.123)]
    hood=[(1.216,.365,5.353),(-.009,1.063,5.399),(-.854,-.583,5.498),(.873,-.973,5.261)]
    def points(row):return [s.pt(p) for p in row]
    a,b,c,d,e,f,g=map(points,[toe,stem,bottom,collar,middle,throat,hood])
    s.face(a[::-1],'lbark',[(.1,.92),(.4,.97),(.54,.9)])
    s.band(a,b,'lbark',.97,.04,3)
    s.band(b,c,'lfir',.96,.884)
    s.band(c,d,'lfir',.904,.77)
    # Lay the long diagonal across the empty corner between successive
    # points. This allows the collar to tuck inside without a folded face.
    A,B,C=d
    h,i,j,k=e
    for tri in [(A,h,k),(A,B,h),(B,i,h),(B,C,i),(C,j,i),(C,k,j),(C,A,k)]:
        s.face(tri,'lfir',[(.18,.74),(.35,.706),(.48,.649)])
    s.band(e,f,'lfir',.729,.34)
    s.band(f,g,'lfir',.38,.301)
    s.cap(g,s.pt([1.006175,-.07900462,7.4]),'lfir',.29,.01)
    if paint:
        xy=np.loadtxt(Path(__file__).with_name('revision')/'pine-uv.txt').reshape(-1,3,2)
        s.uv=(xy/[1024,-1024]+[0,1]).tolist()
