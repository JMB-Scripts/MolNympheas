# MolNympheas 6.3.0-beta4: materials and lights

**This is a test version.** The official one is still 6.2.0, in the [latest release](https://github.com/JMB-Scripts/MolNympheas/releases/latest).

One script, for PyMOL and ChimeraX. It adds two tabs to MolNympheas, **Materials** and **Lights**, and a **Save session** button. It never updates itself, and keeps its settings and textures in its own folder, `~/.molnympheas-beta`, so it does not touch those of the official version.

| Materials | Lights |
|---|---|
| <img width="400" alt="The Materials tab" src="images/tab-materials.png" /> | <img width="400" alt="The Lights tab, with its three views" src="images/tab-lights.png" /> |

## Try it
Download [`MolNympheas_beta.py`](MolNympheas_beta.py) (the "Download raw file" button), then:
* **PyMOL:** `run /path/to/MolNympheas_beta.py`
* **ChimeraX:** `open /path/to/MolNympheas_beta.py`

Tested on macOS with PyMOL 3.1.8 and ChimeraX 1.13rc. Not tested yet on Windows or Linux.

## Materials
Clay, leather, brick, wood, marble, or your own textures, on surfaces and cartoons. Made for covers, posters and posts: in a scientific figure, the relief could be mistaken for the shape of the protein.

| Rust on a cartoon (PyMOL, 8B8D) | One material on the surface, another on the cartoon |
|---|---|
| <img width="400" alt="Cartoon with a rusted steel texture" src="images/rust.jpg" /> | <img width="400" alt="See-through surface over a textured cartoon" src="images/both.jpg" /> |

* **Surface**, **Cartoon** or **Both**, each with its own material if you like.
* **Opacity**, size, detail and four projections: box, spherical, cylindrical, planar.
* **Applied** shows which material is on what. Click one, change its settings, press **Update**.

From the command line:

```
# PyMOL
material brick, chain A, cartoon
material none, all

# ChimeraX
molmaterial brick #1/A on cartoon size 0.6 opacity 0.5
molmaterial none #1
```

### Your own textures
Press **Add yours** and select together the pictures of one texture: colour, normal, ambient occlusion (AO) and height. No texture pictures are included here, because many cannot be passed on. Good places to find some:
* [Poly Haven](https://polyhaven.com/textures): CC0, free for any use.
* [FreePBR](https://freepbr.com) and [TextureCan](https://www.texturecan.com): read their terms before you share the files.

## Lights
Panels, discs, points and suns placed around the molecule, with soft shadows. They light materials and plain colours alike, on surfaces, cartoons, sticks and spheres.

<img width="700" alt="7PNO under different lights, in PyMOL and ChimeraX" src="images/lights.jpg" />

<img width="700" alt="Sticks and spheres under the lights" src="images/sticks.jpg" />

* Start from a look: Three-point, Window, Rim, Dramatic, Sunset, Neon.
* Drag the lamps in the three views: front, above, right side.
* A large lamp gives soft shadows, a small one hard shadows.

In both programs: `mollights three-point`, `mollights off`.

## Save session
One `.molnym` file keeps the 3D scene, the materials and their textures, the lights, the palettes and the window. It contains the texture pictures: check their licence before you share it.

## Known limits
* **PyMOL**
  * Large structures take time: about 7 to 10 s for a textured cartoon of 8B8D (3,200 atoms), with 2 to 3 GB of memory.
  * With the lights on, press **Refresh** after a change typed in the console, and turn them off before you show or hide something.
  * Lines, dots and meshes are not lit.
* **ChimeraX**
  * With the lights on, see-through atoms and dashed bonds cannot be clicked. The `select` command works.
  * A stick cut by the front of the view can show a small bright spot.

## Feedback
Please [open an issue](https://github.com/JMB-Scripts/MolNympheas/issues) with your program, its version, your system and the PDB code.
