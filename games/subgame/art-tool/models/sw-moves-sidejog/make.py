"""Run from the project root with node blender.mjs make.py.

The default builds all three deliverables. Optional stages after make.py
are refs (reference contact sheets), study (the IK controls), bake (GLB
and working Blend), sheet, check (metrics and reimport), camera (3.5 m)
and final (three views with tip paths from the exported file).
"""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import review
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
if 'refs' in args:
    review.references()
elif 'study' in args:
    import animate, checks
    review.strips('tmp/study',animate.pose)
    checks.survey(animate.pose)
else:
    import deliver
    deliver.build(args)
