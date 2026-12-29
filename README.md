# 🎨 MolNympheas: A Smart Color Palette Picker for PyMOL and ChimeraX and in between

**MolNympheas** is a  plugin designed to bring mathematically perfect, palettes to your structural biology figures.

Instead of guessing hex codes or using default PyMOL or chimeraX rainbows, this tool uses Matplotlib to let you smoothly slide through perceptually uniform palettes (like *Viridis*, *Turbo*, *Plasma*, etc.) and automatically calculates the highest-contrast complementary colors for your complexes.


<img width="886" height="834" alt="image" src="https://github.com/user-attachments/assets/dfabc1a4-365f-42e6-9de8-8d29476baa6e" />





**PyMol**

<img width="956" height="385" alt="image" src="https://github.com/user-attachments/assets/781a7d31-6f5e-4045-b53c-1d4b15e0f564" />

**ChimeraX**

<img width="956" height="385" alt="image" src="https://github.com/user-attachments/assets/d79351f0-14cb-4b06-b1c3-23e928bbdb49" />


## Version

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

## ✨ Features
* **Universal Cross-Compatibility:** Export your exact color scheme to a `.json` file in PyMOL and load it directly into ChimeraX (and vice versa)! The shared save format makes it effortless to keep your visual identity consistent across different software.
* 
* **Colorblind Accessibility (CVD Matrix):** A dedicated tab calculates the RGB distance matrix between your selected colors, simulating Normal Vision, Protanopia, and Deuteranopia to ensure your figures are universally accessible.


<img width="408" height="175" alt="image" src="https://github.com/user-attachments/assets/d37ad7ff-6063-4035-b8b3-2a3908a7dbcf" />



* **Convenient Selection:** The **"Apply to"** dropdown automatically detects all loaded objects and models in your session. You can easily pick from the list, type a custom selection on the fly, and use the ↻ refresh button to instantly update the list without restarting the plugin.
* **Smart Contrast & Custom Overrides:** Click `+ Add Color` to automatically generate perfectly spaced colors from your chosen palette. Use the `⚙️` button on any generated color to lock in a specific, custom Hex code of your choice.
* **Massive Library:** Comes with the standard BIDS/Google colormaps, plus a button to unlock 80+ additional [Matplotlib palettes](https://matplotlib.org/stable/users/explain/colors/colormaps.html).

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

## Usage
* **Choose your palette**
   1. Either in the default list
   2. Or in the 80+ list from matplotlib
   3. Pick the shade
       
* **To apply the color**
  1. In the "Apply to" section choose the selection
  2. Click on the color box of your choice.
  3. If you make new selection or new object in the "Apply to" section click on the arrow to refresh the list.
 
 * **To import palette in Adobe Illustrator**
   1. Once you export your palette as an .ase file:
   2. Open Adobe Illustrator.
   3. Open your Swatches panel (Window > Swatches).
   4. Click the Menu icon in the top-right corner of the Swatches panel.
   5. Select Open Swatch Library > Other Library...
   6. Select the .ase file you just exported from MolNympheas.
  
## Why the name?
The idea came on a way back from Paris, on the train after visiting the Orsay museum. 
It has been named in honor of Claude Monet's *Nymphéas* (Water Lilies) and his mastery of visual perception 
  
## Thanks to
* Florian Chenavier for the implementation of the colorblind (CVD) simulation matrix, and the scripts unification (one script to rule them all!!).
* Gemini, as i'm still a "tanche" in python
* Shyam Saladi, whose original pymol_viridis script (go visit his github) served as the starting inspiration for this project.

* Cinema: [awesome-director-color-palettes](https://github.com/andrew123431/awesome-director-color-palettes), [tarantino](https://github.com/rexarski/tarantino), [Lynch](https://github.com/gkaramanis/Lynch), [ariaster](https://github.com/zhorve/ariaster), [lalaland](https://github.com/simranvatsa/lalaland), [spaceMovie](https://github.com/butterflyology/spaceMovie), [bloodyR](https://github.com/phillynerd/bloodyR), [lotr](https://github.com/chaycereed/lotr), [ThemePark](https://github.com/MatthewBJane/ThemePark), [Nostromo](https://github.com/gvorbeck/Nostromo), [omarchy-weyland-yutani-theme](https://github.com/abaidan/omarchy-weyland-yutani-theme).
* [nice-color-palettes](https://github.com/Experience-Monks/nice-color-palettes) (Jam3) and [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations) (Matt DesLauriers, Dain M. Blodorn Kim), [MoMAColors](https://github.com/BlakeRMills/MoMAColors) and [MetBrewer](https://github.com/BlakeRMills/MetBrewer) (Blake R. Mills), [wesanderson](https://github.com/karthik/wesanderson) (Karthik Ram), [ghibli](https://github.com/ewenme/ghibli) (Ewen Henderson), [PNWColors](https://github.com/jakelawlor/PNWColors) (Jake Lawlor) and [chromotome](https://github.com/kgolid/chromotome) (Kjetil Midtgarden Golid), all MIT or CC0, for the palettes built into the Trends tab, including the favourites of [COLOURlovers](https://www.colourlovers.com); [Lospec](https://lospec.com/palette-list) for the live ones.

## Licence
[MIT](LICENSE). In short: do whatever you want with the scripts, and keep in mind that they have been coded by a stupid biochemist (for that matter me).
