# Mailbox crab

| Mesh | Triangles | Loose shells before UV splits |
| --- | ---: | ---: |
| crab | 3,492 | 19 |
| shield | 504 | 8 |
| Total | 3,996 | 27 |

One 1024 × 1024 base-colour JPEG (221,736 bytes) in a 523,644-byte GLB. The crab from eye stalks to claws and feet is one continuous surface. The box, lid and their attachments account for the other shells.

The rest dimensions are within 3.5% of the reference on every axis. The kelp reaches 2.23 m above the ground. All nine action ranges, original samples and inverse binds match the source.

**What still bothers me**  
The limbs overlap inside the box in hide and briefly touch during walk. The swinging arm clips the cheek and feeler. The original motions dip below ground, especially in dazed and rest, where the new curved claw reaches about 1.2 m below the origin.

Rebuild with `node blender.mjs make.py`. The sheet shows the reimported GLB.
