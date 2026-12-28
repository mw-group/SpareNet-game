(BASE/'out/notes.md').write_text("""# SP-CAT · Marmalade

- 5,500 triangles across `body` (4,764) and `team` (736). The three loose shells are the continuous cat, scarf and pompom. Their matching boundaries weld into one closed surface.
- One embedded 1024 × 1024 JPEG. 26 UV islands, 81.8% coverage and 12 px gutters.
- 42 joints, up to four weights per vertex. The original 39 retain their indices and bind poses. The only clip is the two-second `idle` at 24 fps.
- The skull reaches 1.20 m and the pompom reaches 1.37 m. Center a 16 cm snowball on `hold.R`.

Move `mouth.L` and `mouth.R` up for a grin or down for a pout. For the tongue-out pose, open `jaw` 20°, lift `tongue` over the lower lip, then sweep sideways. The sheet poses are in `expressions.py`.

The cheek fur stretches slightly at the deepest pout. Extending the tongue before opening the jaw can clip the lower lip.
""")
