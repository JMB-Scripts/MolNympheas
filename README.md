# 🎨 MolNympheas: A Smart Color Palette Picker for PyMOL and ChimeraX and in between

**MolNympheas** is a plugin designed to bring harmonious palettes to your structural biology figures.

Instead of guessing hex codes or using the default PyMOL or ChimeraX rainbows, pick a palette from a scientific colormap, a harmony rule, a painting or a film, then click a colour to apply it to your structure.

<img width="760" alt="The Trends tab of MolNympheas, showing palettes named after film directors" src="docs/images/trends.png" />

The same channelrhodopsin (PDB 3UG9), coloured in ChimeraX and in PyMOL. These pictures are made by the **Share card** button:

| ChimeraX | PyMOL |
|---|---|
| <img width="400" alt="3UG9 in ChimeraX with the Royal 1 palette of wesanderson" src="docs/images/share-royal.png" /> | <img width="400" alt="3UG9 in PyMOL with the Klimt palette of MetBrewer" src="docs/images/share-klimt.png" /> |

> 🧪 **Try the beta (6.3.0-beta4):** textures on surfaces and cartoons, and lamps to place around the molecule. [See the pictures and how to try it](https://github.com/JMB-Scripts/MolNympheas/blob/beta-6.3.0/beta/README.md). It runs next to the official version without changing it.

**Contents:** [Features](#-features) · [Installation](#-installation) · [Usage](#-usage) · [Where the palettes come from](#-where-the-palettes-come-from) · [Version history](#version-history)

## ✨ Features

### Four ways to get a palette
* **Colormaps:** every [Matplotlib colormap](https://matplotlib.org/stable/users/explain/colors/colormaps.html), plus [cmcrameri](https://github.com/callumrollo/cmcrameri) and [cmocean](https://github.com/matplotlib/cmocean) when they are installed. Search by name, trim the ends, reverse. Best for values such as B-factor or pLDDT.
* **Harmony:** 33 rules built from one colour, from complementary to pastel, including rules made for chains, domains and ligands.
* **Trends:** 1776 ready-made palettes from paintings, films, graphic design and landscapes, all available offline, plus the newest ones from Lospec. Filter by mood, or press **Surprise me**. [See where they come from](#-where-the-palettes-come-from).
* **Custom:** your own palette, colour by colour. Import or paste one from almost anywhere: JSON, GIMP `.gpl`, Adobe `.ase`, `.pal`, CSS, CSV, a coolors.co address or a plain list of hex codes.

| Colormaps | Harmony |
|---|---|
| <img width="400" alt="The Colormaps tab" src="docs/images/colormaps.png" /> | <img width="400" alt="The Harmony tab, with its colour wheel" src="docs/images/harmony.png" /> |

### And around them
* **My palettes:** the heart keeps the palette on screen, from any tab. PyMOL and ChimeraX share the list.
* **Colour-vision check:** the eye shows your palette as people with deuteranopia, protanopia or tritanopia see it. The status bar warns you when two colours are too close.

<img width="400" alt="The colour-vision check" src="docs/images/colour-vision.png" />

* **Share card:** one picture with your structure, its palette and its name, ready to post.
* **Export:** JSON, a hex list, Adobe swatches (`.ase`), or a PyMOL (`.pml`) or ChimeraX (`.cxc`) script.
* **Undo and redo** in every tab, and a **?** button that explains the tab you are in.

## 📥 Installation

### PyMOL
1. Download `MolNympheas.py` from the [latest release](https://github.com/JMB-Scripts/MolNympheas/releases/latest).
2. In PyMOL, open **Plugin > Plugin Manager > Install New Plugin > Choose file...** and select it.
3. Start it from the **Plugin** menu: **MolNympheas**.

To try it without installing, type `run /path/to/MolNympheas.py` in the PyMOL command line.

Matplotlib is recommended. If it is missing, type `pip install matplotlib` in the PyMOL command line.

### ChimeraX
* **From the Toolshed** (once the bundle is published there): **Tools > More Tools...**, search for MolNympheas, click Install.
* **From a file:** download the `.whl` file from the [latest release](https://github.com/JMB-Scripts/MolNympheas/releases/latest), then type `toolshed install /path/to/the_file.whl` in the ChimeraX command line.

Start it from **Tools > Depiction > MolNympheas**, or type `molnympheas`.

To try it without installing, type `open /path/to/MolNympheas.py`.

### Updates
* **ChimeraX** reports new versions of bundles installed from the Toolshed.
* **PyMOL:** MolNympheas asks GitHub for the latest version once a day at most, and shows an **Update** button when there is one. Nothing is installed without your click, and the previous version is kept as `MolNympheas.py.bak`. Click the version number at the top of the window to check now or to turn the daily check off.

### Publishing a new version (maintainers)
1. Change the version in three places: the first line and `APP_VERSION` in `MolNympheas.py`, and `chimerax_bundle/pyproject.toml`.
2. Publish a GitHub release tagged with that version, such as `V6.3.0`. The PyMOL and ChimeraX files are built and attached to it automatically. The build stops if the numbers disagree.
3. Download the `.whl` file from the release and submit it on the [ChimeraX Toolshed](https://cxtoolshed.rbvi.ucsf.edu). The first submission is reviewed by the ChimeraX team.

## 🖌 Usage
1. Choose what to colour in **Target**, at the top right. It lists your objects, chains and selections; you can also type a selection. Click ⟳ after loading a new object.
2. Choose a palette in one of the tabs, and how many colours you want with **−** and **+**.
3. Click a colour to apply it to the target. The label under the colour shows where you used it.
4. Click the eye to check the palette for colour-blind readers.

Double-click a colour to edit it in **Custom**. Right-click it for everything else.

### Import a palette in Adobe Illustrator
1. Export your palette as `.ase` from the download icon.
2. In Illustrator, open the Swatches panel (**Window > Swatches**).
3. Click the menu icon in the top-right corner of the panel.
4. Choose **Open Swatch Library > Other Library...** and select the `.ase` file.

## 🎞 Where the palettes come from

Thank you to everyone who made these collections and shared them freely! The palettes in **Trends** come from:

| List in Trends | Palettes | Taken from | By | Licence |
|---|---:|---|---|---|
| **Art** |  |  |  |  |
| Metropolitan Museum | 56 | [MetBrewer](https://github.com/BlakeRMills/MetBrewer) | Blake R. Mills | CC0 |
| Museum of Modern Art | 35 | [MoMAColors](https://github.com/BlakeRMills/MoMAColors) | Blake R. Mills and the MoMAColors authors | MIT |
| **Cinema** |  |  |  |  |
| Wes Anderson films | 23 | [wesanderson](https://github.com/karthik/wesanderson) | Karthik Ram | MIT |
| Studio Ghibli films | 27 | [ghibli](https://github.com/ewenme/ghibli) | Ewen Henderson | MIT |
| Film directors | 30 | [awesome-director-color-palettes](https://github.com/andrew123431/awesome-director-color-palettes) | GladCut | MIT |
| The Lord of the Rings | 11 | [lotr](https://github.com/chaycereed/lotr) (9), [ThemePark](https://github.com/MatthewBJane/ThemePark) (2) | Chayce Reed, Matthew B. Jané | MIT |
| Alien | 3 | [ThemePark](https://github.com/MatthewBJane/ThemePark), [Nostromo](https://github.com/gvorbeck/Nostromo), [omarchy-weyland-yutani-theme](https://github.com/abaidan/omarchy-weyland-yutani-theme) | Matthew B. Jané, Garrett Vorbeck, Alex Baidan | MIT |
| Quentin Tarantino films | 10 | [tarantino](https://github.com/rexarski/tarantino), from [Movies in Color](https://moviesincolor.com) | Rui Qiu | MIT |
| David Lynch films | 6 | [Lynch](https://github.com/gkaramanis/Lynch) | Georgios Karamanis | MIT |
| Ari Aster films | 15 | [ariaster](https://github.com/zhorve/ariaster) | Zack Horve | MIT |
| La La Land | 10 | [lalaland](https://github.com/simranvatsa/lalaland) | Simran Vatsa | MIT |
| Star Wars films | 7 | [spaceMovie](https://github.com/butterflyology/spaceMovie) | Christopher Hamm | MIT |
| Horror films | 14 | [bloodyR](https://github.com/phillynerd/bloodyR) | Jess S | MIT |
| More films (Dune, Barbie, Avatar...) | 7 | [ThemePark](https://github.com/MatthewBJane/ThemePark) | Matthew B. Jané | MIT |
| **Design & nature** |  |  |  |  |
| Graphic design & illustration | 168 | [chromotome](https://github.com/kgolid/chromotome) | Kjetil Midtgarden Golid | MIT |
| Sanzo Wada, 1930s Japan | 348 | [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations) | Sanzo Wada (1883-1967); data by Dain M. Blodorn Kim and Matt DesLauriers | MIT |
| Pacific Northwest landscapes | 14 | [PNWColors](https://github.com/jakelawlor/PNWColors) | Jake Lawlor | CC0 |
| COLOURlovers favourites | 992 | [nice-color-palettes](https://github.com/Experience-Monks/nice-color-palettes) | the [COLOURlovers](https://www.colourlovers.com) community; collected by Jam3 | MIT |

* **[Lospec](https://lospec.com/palette-list)** is read live, only when you open that list, and shows the author of each palette.
* The film palettes are fan interpretations. They are not official, and are not endorsed by the artists, directors or studios.
* Some palettes were lightly adapted: repeated colours were removed, some names were spelled out, and colours meant only for text or backgrounds were left out of the ThemePark, Nostromo and Weyland-Yutani ones.
* The copyright and licence notices are in [`MolNympheas.py`](MolNympheas.py), above the palettes.

The colormaps come from [Matplotlib](https://matplotlib.org), cmcrameri (Fabio Crameri's scientific colour maps) and cmocean. The colour-vision check uses the model of Machado, Oliveira and Fernandes (2009).

## Why the name?
The idea came on a way back from Paris, on the train after visiting the Orsay museum. 
It has been named in honor of Claude Monet's *Nymphéas* (Water Lilies) and his mastery of visual perception

## Thanks to
* Florian Chenavier for the implementation of the colorblind (CVD) simulation matrix, and the scripts unification (one script to rule them all!!).
* Gemini, as i'm still a "tanche" in python
* Claude for the "Trend" add-on, which is very cool. I always wanted to have my protein coloured as Alien, or Pulp fiction.
* Shyam Saladi, whose original pymol_viridis script (go visit his github) served as the starting inspiration for this project.
* The authors of all the [palette collections](#-where-the-palettes-come-from).

## Version history

<details>
<summary>Show all versions</summary>

**v3.1.0**

            * - add a color picker tool
            
            * - add a gradient generator for custom color

**V4.0.0** 

    - Refactored into three independent workspaces (Matplotlib/Harmony/Custom).
    - Added automated Color Clash Detection (Delta-E math) in CVD Matrix.
    - Added Okabe-Ito colorblind-safe preset.
    - Added Smart-Paste functionality for Hex codes.
    - Fixed UI rendering for macOS and cross-platform Qt compatibility.
    - Added Illustrator palette export ".ase"
    
**V5.0.0** 

(The PyMeraX Integration)
    - Integrated the PyMeraX engine to bring ChimeraX-like rendering directly into PyMOL.
    - Added a dynamic "Tab D: PyMeraX" that exclusively loads in PyMOL or Standalone modes.
    - Included 1-click GUI buttons for Cartoon, Surface, Publication, and Ligand rendering presets.
 
 **V6.0.0**
 
The "Water Lily" Redesign
    - New light, flat, compact interface with one global stylesheet.
    - Colormaps: all Matplotlib maps grouped by family (incl. berlin, managua, vanimo),
      cmcrameri / cmocean when installed, search field, gradient previews,
      reverse toggle and range slider.
    - Harmony: 33 rules in 4 families (wheel, light & shade, mood, for structures),
      draggable hue wheel, spread / variation / lightness / vibrance, perceptual
      OKLCH or classic HSV engine, 4 orderings, "Vary", presets.
    - Compact tiles with hover actions, right-click menu, keyboard control and
      a label showing which target each colour was applied to.
    - Status bar with exact commands, live contrast readout, colour-vision popup.
    - Help panel for each tab. Exports to PyMOL (.pml) and ChimeraX (.cxc) scripts.

**V6.1.0**

Trends
    - New Trends tab: browse ready-made palettes chosen by people.
    - Live list from Lospec (newest), cached for a day.
    - Built in, works offline: 1776 palettes from paintings (Met, MoMA), films (Wes Anderson, Studio Ghibli, The Lord of the Rings, Alien, Tarantino, Lynch, Ari Aster, La La Land, Star Wars, horror, 30 directors),
      graphic design, landscapes, Sanzo Wada's 1930s colour combinations and community favourites.
    - Mood filter (pastel, vivid, dark, warm...) and "Surprise me". The eye icon shows any palette as colour-blind viewers see it.
 
**V6.2.0**

Installable
    - ChimeraX bundle with a Tools menu entry and a `molnympheas` command.
    - PyMOL plugin that offers new versions.
    - Share card: a picture of the structure with its palette, ready to post.
    - Custom reads JSON, GIMP, Adobe, CSS, CSV and hex lists, from a file or pasted.
    - My palettes: the heart keeps any palette for good, shared by PyMOL and ChimeraX.
    - Works with PySide6, which ChimeraX uses since version 1.13.
    - The Render tab (PyMeraX) is hidden while it is being reworked.
    - MIT license.

</details>

## Licence
[MIT](LICENSE). In short: do whatever you want with the scripts, and keep in mind that they have been coded by a stupid biochemist (for that matter me).
