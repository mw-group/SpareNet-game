summary="""# Night Porter · Personal effects

Every GLB embeds the same 1024 × 1024 high-quality JPEG. The atlas has 10-pixel gutters between painted regions. Paired pieces and repeated trims share UVs.

| Model | Triangles / limit | Shells |
| --- | ---: | ---: |
"""+"\n".join(report)+"""

Shells are counted after joining coincident positions at UV seams and material boundaries. The lantern body and its separate `glass` mesh meet along two open rings. Together they form one closed shell. Only the chimney uses `Belvedere_shine`.

The hand and lantern share a grip pivot. The sign hangs from its eyelet. Other pieces sit on the table plane. The score and wallet lie open, and the spectacles rest face down with one arm raised.

## Trade-offs

The watch chain still looks chunky in profile. Its links, the lantern guards and the wallet ticket are painted. The spectacles have open rims, and the chimney has a painted glow with no transparency. The ball shows facets up close.
"""
Path('out/notes.md').write_text(summary)
