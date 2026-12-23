# Valley Post

All nine GLBs embed one identical 1024 × 1024 JPEG. The four far models use the sixteen small views in its upper left corner.

| File | Triangles, including glass | hard shells | hard-light shells |
| --- | ---: | ---: | ---: |
| house-b | 2281 | 1 | 5 |
| house-b-far | 90 | 1 | 0 |
| house-c | 2356 | 1 | 3 |
| house-c-far | 90 | 1 | 0 |
| station | 2533 | 5 | 5 |
| station-far | 170 | 1 | 0 |
| hut | 1361 | 1 | 1 |
| hut-far | 108 | 1 | 0 |
| stall | 1080 | 1 | 0 |

Shell counts join coincident vertices across UV seams within each mesh. The lamp glass separates each station cap from its post. Each far model is a single closed shell.

The fruit looks a little angular at eye level. At 60 m the stonework and shutters soften, and the hut loses some of the scalloping along its brim.

Rebuild with `node blender.mjs make.py`. Add `-- review` for the walking views and 60 m comparison in `tmp/`.
