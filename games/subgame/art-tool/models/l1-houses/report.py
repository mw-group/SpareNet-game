def notes():
    order=[m for n in names for m in [n,n+'-far'] if m in stats]
    rows=['| '+n+' | '+' | '.join(str(i) for i in stats[n])+' |' for n in order]
    with open('out/notes.md','w') as report:
        report.write("""# Valley Post

All nine GLBs embed one identical 1024 × 1024 JPEG. The four far models use the sixteen small views in its upper left corner.

| File | Triangles, including glass | hard shells | hard-light shells |
| --- | ---: | ---: | ---: |
"""+'\n'.join(rows)+"""

Shell counts join coincident vertices across UV seams within each mesh. The lamp glass separates each station cap from its post. Each far model is a single closed shell.

The fruit looks a little angular at eye level. At 60 m the stonework and shutters soften, and the hut loses some of the scalloping along its brim.

Rebuild with `node blender.mjs make.py`. Add `-- review` for the walking views and 60 m comparison in `tmp/`.
""")
notes()
