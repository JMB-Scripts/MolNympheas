# Version: 6.3.0-beta4 (test version, kept apart from the official MolNympheas)
# Author: JMB-Scripts
# License: MIT
# URL: https://github.com/JMB-Scripts/MolNympheas
'''
==============================================================================
MolNympheas: A Smart Color Palette Picker for ChimeraX & PyMOL
==============================================================================

DESCRIPTION
    MolNympheas is a universal plugin designed to bring mathematically "perfect"
    palettes to your structural biology figures.
    Named in honor of Claude Monet's "Nymphéas" (Water Lilies), this tool
    uses Matplotlib to generate perceptually uniform colors (Viridis, Magma,
    etc.) and automatically calculates harmonious color schemes.
    It automatically detects whether it is running inside PyMOL or ChimeraX
    and adapts its commands accordingly.

FEATURES
    - Universal Environment Detection (PyMOL / ChimeraX). (Thanks To Florian Chenavier)
    - Four tabs:
        Colormaps : every Matplotlib colormap (+ cmcrameri / cmocean if installed),
                    grouped, searchable, with gradient previews, reverse and range.
        Harmony   : 33 rules in 4 families, hue wheel, perceptual (OKLCH) engine.
        Trends    : ready-made palettes from art, cinema, design and online communities.
        Custom    : free-form palette, edited colour by colour.
    - Compact colour tiles: click to apply, hover for Copy / Edit / More,
      right-click for every action, label showing where each colour was applied.
    - Colour-vision check (Machado 2009 simulation) and live contrast readout.
    - Share card: the structure and its palette in one picture for social media.
    - Undo/Redo per tab, JSON / ASE / PyMOL / ChimeraX export.

USAGE
    In ChimeraX: open /path/to/MolNympheas.py
    In PyMOL:    run /path/to/MolNympheas.py
    (Matplotlib is recommended: pip install matplotlib. Without it, a small
     built-in set of colormaps is used.)

INSPIRATION
    Initially inspired by the `pymol_viridis` script by Shyam Saladi.
    Orsay Museum Paris for the fantastic collections.

VERSIONING:

03-03-2026: v3.0.0
    One script to rule them all !! ChimeraX and PyMol.

13-03-2026: V3.1.0
    Added Color picker for the main color, gradient generator.

22-06-2026: V4.0.0 (The "Universal Workspace" Update)
    - Refactored into three independent workspaces (Matplotlib/Harmony/Custom).
    - Added automated Color Clash Detection (Delta-E math) in CVD Matrix.
    - Added Okabe-Ito colorblind-safe preset.
    - Added Smart-Paste functionality for Hex codes.
    - Fixed UI rendering for macOS and cross-platform Qt compatibility.
    - Added Illustrator palette export .ase

04-07-2026: V5.0.0 (The PyMeraX Integration)
    - Integrated the PyMeraX engine to bring ChimeraX-like rendering directly into PyMOL.
    - Added a dynamic "Tab D: PyMeraX" that exclusively loads in PyMOL or Standalone modes.
    - Included 1-click GUI buttons for Cartoon, Surface, Publication, and Ligand rendering presets.

19-11-2026: V6.0.0 (The "Water Lily" Redesign)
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

28-12-2026: V6.1.0 (Trends)
    - New Trends tab: browse palettes made by people. Lospec is read
      live and cached for a day. 1776 palettes are built in and work offline: Met, MoMA,
      cinema (Wes Anderson, Ghibli, The Lord of the Rings, Alien, 30 directors...), graphic design, landscapes, Sanzo Wada, community.
    - Mood filter and "Surprise me".

28-12-2026: V6.2.0 (Installable)
    - ChimeraX bundle: Tools menu entry, `molnympheas` command, updates through the Toolshed.
    - PyMOL plugin: install MolNympheas.py with the Plugin Manager. It checks GitHub once a
      day at most and offers new versions. Nothing is installed without a click.
    - Share card: a picture of the structure with its palette, ready to post.
    - Custom reads JSON, GIMP, Adobe, CSS, CSV and hex lists, from a file or pasted.
    - My palettes: the heart keeps any palette for good, shared by PyMOL and ChimeraX.
    - Works with PySide6, which ChimeraX uses since version 1.13.
    - The Render tab (PyMeraX) is hidden while it is being reworked.
    - MIT license.

V6.3.0-beta4 (test version)
    - Materials in ChimeraX: textures on the graphics card, after the uvtexture script by JMB, with the relief,
      projections and picture library of the PyMOL version. Command: molmaterial.
    - Fixed: a cartoon material no longer stays hidden inside an opaque surface; 16-bit height maps keep their
      relief; two folders with the same name are two textures; clear messages for a wrong folder; no freeze
      with ChimeraX --nogui. In PyMOL, materials can be changed on the same target as often as needed,
      cartoons are no longer striped with black, and pictures are rougher and load faster. In ChimeraX, no more
      thin lines on pictures with the box projection.
    - Save session: one .molnym file keeps the 3D scene, the materials, their textures, the palettes and the window.
    - Materials tab: no colours any more, a texture brings its own. "Applied" shows which material is on what, and
      Update gives it the new settings. Opacity slider, in both programs.
    - Fabrics and other fine pictures no longer come out as spikes: only relief the mesh can draw moves the surface.
    - PyMOL cartoons keep the grain of a material with fancy helices too, and several objects with the same chain
      names no longer get mixed into one ribbon.
    - The surface and the cartoon can each have their own material at the same time, or the same with "Both".
    - Lights tab: panels, discs, points and suns to place around the molecule, with soft shadows, the same in both
      programs. They light materials, plain colours, sticks and spheres alike, and are kept in the session. Command: mollights.
==============================================================================
'''
# PyMOL's `run` gives every script the same names. Keep what was there, and put it back at the end.
if __name__ == "pymol":
    _mn_beta_kept = dict(globals())

import sys
import json
import math
import random
import struct
import hashlib
import functools
import importlib
import os
import re
import shutil
import ssl
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile

# Not __version__: PyMOL's `run` executes this file inside the pymol module.
APP_VERSION = "6.3.0-beta4"  # not a plain number, so no updater ever replaces this file
REPO = "JMB-Scripts/MolNympheas"
RENDER_TAB = False  # PyMeraX is still in development: set to True to show the Render tab in PyMOL

# ==========================================
# ENVIRONMENT DETECTION
# ==========================================
ENV = "standalone"
ENV_NAMES = {"pymol": "PyMOL", "chimerax": "ChimeraX"}
try:
    import pymol
    from pymol import cmd
    ENV = "pymol"
except ImportError:
    pass

try:
    from chimerax.core.commands import run
    ENV = "chimerax"
except ImportError:
    pass

# ==========================================
# QT IMPORT (pymol.Qt / PyQt / PySide)
# ==========================================
QtCore = QtGui = QtWidgets = None
if ENV == "pymol":
    try:
        from pymol.Qt import QtCore, QtGui, QtWidgets
    except Exception:
        QtWidgets = None
if QtWidgets is None:
    # ChimeraX used PyQt5, then PyQt6, and PySide6 since 1.13. Two of them in one program crash, so take
    # the one the host has already loaded.
    _order = ["PySide6", "PyQt6", "PyQt5"] if ENV == "chimerax" else ["PyQt5", "PyQt6", "PySide6", "PySide2"]
    _order.sort(key=lambda p: p + ".QtCore" not in sys.modules)
    for _pkg in _order:
        try:
            QtCore = importlib.import_module(_pkg + ".QtCore")
            QtGui = importlib.import_module(_pkg + ".QtGui")
            QtWidgets = importlib.import_module(_pkg + ".QtWidgets")
            break
        except ImportError:
            QtWidgets = None
    if QtWidgets is None:
        raise ImportError("MolNympheas Error: no Qt for Python was found (PyQt5, PyQt6, PySide6 or PySide2).")

QtSvg = None
try:
    QtSvg = importlib.import_module(QtCore.__name__.split(".")[0] + ".QtSvg")
except Exception:
    QtSvg = None

Qt = QtCore.Qt
Signal = getattr(QtCore, "pyqtSignal", None) or getattr(QtCore, "Signal")
QShortcut = getattr(QtGui, "QShortcut", None) or getattr(QtWidgets, "QShortcut")


def _e(owner, scope, name):
    """Enum lookup that works with both scoped (Qt6) and flat (Qt5) enums."""
    sc = getattr(owner, scope, None)
    if sc is not None and hasattr(sc, name):
        return getattr(sc, name)
    return getattr(owner, name)


def _exec(obj, *args):
    fn = getattr(obj, "exec", None) or getattr(obj, "exec_")  # PySide2 only has exec_
    return fn(*args)


def _pos(ev):
    return ev.position().toPoint() if hasattr(ev, "position") else ev.pos()


AlignCenter = _e(Qt, "AlignmentFlag", "AlignCenter")
AlignLeft = _e(Qt, "AlignmentFlag", "AlignLeft")
AlignRight = _e(Qt, "AlignmentFlag", "AlignRight")
AlignVCenter = _e(Qt, "AlignmentFlag", "AlignVCenter")
AlignTop = _e(Qt, "AlignmentFlag", "AlignTop")
AlignBottom = _e(Qt, "AlignmentFlag", "AlignBottom")
PointingHand = _e(Qt, "CursorShape", "PointingHandCursor")
OpenHand = _e(Qt, "CursorShape", "OpenHandCursor")
ClosedHand = _e(Qt, "CursorShape", "ClosedHandCursor")
LeftButton = _e(Qt, "MouseButton", "LeftButton")
StrongFocus = _e(Qt, "FocusPolicy", "StrongFocus")
NoFocus = _e(Qt, "FocusPolicy", "NoFocus")
Horizontal = _e(Qt, "Orientation", "Horizontal")
NoPen = _e(Qt, "PenStyle", "NoPen")
NoBrush = _e(Qt, "BrushStyle", "NoBrush")
RoundCap = _e(Qt, "PenCapStyle", "RoundCap")
ElideRight = _e(Qt, "TextElideMode", "ElideRight")
Transparent = _e(Qt, "GlobalColor", "transparent")
UserRole = _e(Qt, "ItemDataRole", "UserRole")
NoItemFlags = _e(Qt, "ItemFlag", "NoItemFlags")
PopupFlag = _e(Qt, "WindowType", "Popup")
TransparentForMouse = _e(Qt, "WidgetAttribute", "WA_TransparentForMouseEvents")
ScrollOff = _e(Qt, "ScrollBarPolicy", "ScrollBarAlwaysOff")
ShiftMod = _e(Qt, "KeyboardModifier", "ShiftModifier")
CtrlMod = _e(Qt, "KeyboardModifier", "ControlModifier")
MetaMod = _e(Qt, "KeyboardModifier", "MetaModifier")
K = lambda n: _e(Qt, "Key", n)
Antialias = _e(QtGui.QPainter, "RenderHint", "Antialiasing")
SmoothPix = _e(QtGui.QPainter, "RenderHint", "SmoothPixmapTransform")
FixedFont = _e(QtGui.QFontDatabase, "SystemFont", "FixedFont")
StateSelected = _e(QtWidgets.QStyle, "StateFlag", "State_Selected")
StateHover = _e(QtWidgets.QStyle, "StateFlag", "State_MouseOver")
IconNormal = _e(QtGui.QIcon, "Mode", "Normal")
IconActive = _e(QtGui.QIcon, "Mode", "Active")
IconDisabled = _e(QtGui.QIcon, "Mode", "Disabled")
SPExpanding = _e(QtWidgets.QSizePolicy, "Policy", "Expanding")
SPPreferred = _e(QtWidgets.QSizePolicy, "Policy", "Preferred")
SPFixed = _e(QtWidgets.QSizePolicy, "Policy", "Fixed")
ScrollPerPixel = _e(QtWidgets.QAbstractItemView, "ScrollMode", "ScrollPerPixel")
AbsSpacing = _e(QtGui.QFont, "SpacingType", "AbsoluteSpacing")
WDemi = _e(QtGui.QFont, "Weight", "DemiBold")
WMedium = _e(QtGui.QFont, "Weight", "Medium")
QRectF, QPointF, QSize, QPoint = QtCore.QRectF, QtCore.QPointF, QtCore.QSize, QtCore.QPoint

# ==========================================
# MATPLOTLIB (optional)
# ==========================================
HAS_MATPLOTLIB = False
try:
    import matplotlib
    try:
        matplotlib.use("Agg")
    except Exception:
        pass
    import matplotlib.colors as mcolors
    HAS_MATPLOTLIB = True
except Exception as _err:
    print(f"MolNympheas Warning: Matplotlib disabled, using built-in colormaps. Reason: {_err}")

for _extra in ("cmcrameri.cm", "cmocean"):
    if HAS_MATPLOTLIB:
        try:
            importlib.import_module(_extra)
        except Exception:
            pass

# ==========================================
# DESIGN TOKENS
# ==========================================
WIN = "#FFFFFF"
SURFACE = "#F2EFF7"
LINE = "#E6E1EE"
INK = "#1F1B2D"
MUTED = "#6E6883"
ACCENT = "#D63F79"
ACCENT_SOFT = "#FBE6EE"
OK = "#178A5B"
WARN = "#B07800"
BAD = "#C93636"

QSS = f"""
QMainWindow#mnRoot, QFrame#mnCentral, QScrollArea#mnScroll, QWidget#mnBody {{ background:{WIN}; }}
QFrame#mnCentral QLabel {{ color:{INK}; background:transparent; }}
QLabel[cls="lbl"] {{ color:{MUTED}; font-size:10px; font-weight:600; }}
QLabel[cls="hint"], QLabel[cls="cap"] {{ color:{MUTED}; }}
QLabel[cls="cap"] {{ font-size:11px; }}
QPushButton[cls="env"] {{ border:0; color:{MUTED}; background:{SURFACE}; border-radius:9px; padding:2px 9px; font-size:11px; }}
QPushButton[cls="env"]:hover {{ color:{INK}; }}
QPushButton[cls="update"] {{ border:0; color:{ACCENT}; background:{ACCENT_SOFT}; border-radius:9px; padding:2px 9px; font-size:11px; font-weight:600; }}
QLabel[cls="metric"] {{ background:{SURFACE}; border-radius:10px; padding:3px 9px; font-size:11px; }}
QLabel[cls="msg"] {{ color:{MUTED}; font-size:12px; }}
QLabel[cls="val"] {{ font-size:11px; }}
QToolButton[cls="ib"] {{ border:0; border-radius:8px; padding:5px; background:transparent; }}
QToolButton[cls="ib"]:hover {{ background:{SURFACE}; }}
QToolButton[cls="ib"]:checked {{ background:{ACCENT_SOFT}; }}
QToolButton[cls="ib"]::menu-indicator {{ image:none; width:0; }}
QPushButton[cls="btn"] {{ border:0; border-radius:8px; background:{SURFACE}; padding:6px 11px; color:{INK}; font-weight:500; }}
QPushButton[cls="btn"]:hover {{ background:{LINE}; }}
QFrame[cls="tabs"], QFrame[cls="seg"], QFrame[cls="stepper"], QFrame[cls="seedbox"] {{ background:{SURFACE}; border-radius:9px; }}
QPushButton[cls="tab"], QPushButton[cls="segb"] {{ border:0; border-radius:7px; padding:6px 10px; color:{MUTED}; background:transparent; font-weight:500; }}
QPushButton[cls="segb"] {{ padding:4px 10px; font-size:12px; }}
QPushButton[cls="tab"]:hover, QPushButton[cls="segb"]:hover {{ color:{INK}; }}
QPushButton[cls="tab"]:checked, QPushButton[cls="segb"]:checked {{ background:{WIN}; color:{INK}; }}
QPushButton[cls="chip"] {{ border:1px solid {LINE}; border-radius:12px; padding:3px 10px; background:transparent; color:{INK}; font-size:12px; }}
QPushButton[cls="chip"]:hover {{ border-color:{ACCENT}; }}
QPushButton[cls="link"] {{ border:0; background:transparent; color:{MUTED}; text-decoration:underline; font-size:12px; padding:2px 4px; }}
QPushButton[cls="link"]:hover {{ color:{INK}; }}
QPushButton[cls="card"] {{ border:1px solid transparent; border-radius:10px; background:{SURFACE}; text-align:left; padding:0; }}
QPushButton[cls="card"]:hover {{ border-color:{ACCENT}; }}
QPushButton[cls="swatch"] {{ border:0; border-radius:6px; }}
QLineEdit[cls="fld"], QComboBox[cls="fld"] {{ background:{SURFACE}; border:1px solid transparent; border-radius:8px; padding:4px 8px; color:{INK}; selection-background-color:{ACCENT}; min-height:20px; }}
QLineEdit[cls="fld"]:focus, QComboBox[cls="fld"]:focus {{ border-color:{ACCENT}; background:{WIN}; }}
QLineEdit[cls="seedhex"] {{ background:transparent; border:0; color:{INK}; padding:0 4px; }}
QLineEdit[cls="tileedit"] {{ background:{WIN}; border:1px solid {ACCENT}; border-radius:5px; color:{INK}; padding:0; }}
QComboBox[cls="fld"]::drop-down {{ border:0; width:24px; subcontrol-origin:padding; subcontrol-position:center right; }}
QComboBox QAbstractItemView {{ background:{WIN}; border:1px solid {LINE}; selection-background-color:{SURFACE}; selection-color:{INK}; color:{INK}; outline:0; }}
QSlider::groove:horizontal {{ height:4px; background:{LINE}; border-radius:2px; }}
QSlider::sub-page:horizontal {{ background:{ACCENT}; border-radius:2px; }}
QSlider::handle:horizontal {{ background:{WIN}; border:2px solid {ACCENT}; width:10px; height:10px; margin:-5px 0; border-radius:7px; }}
QSlider::sub-page:horizontal:disabled {{ background:{LINE}; }}
QSlider::handle:horizontal:disabled {{ border-color:{LINE}; }}
QFrame[cls="help"] {{ background:{ACCENT_SOFT}; border-radius:10px; }}
QFrame[cls="hline"] {{ background:{LINE}; max-height:1px; min-height:1px; }}
QFrame[cls="vline"] {{ background:{LINE}; max-width:1px; min-width:1px; }}
QFrame[cls="footer"] {{ border-top:1px solid {LINE}; background:{WIN}; }}
QFrame[cls="popup"] {{ background:{WIN}; border:1px solid {LINE}; border-radius:10px; }}
QFrame[cls="popup"] QLabel {{ color:{INK}; background:transparent; }}
QLineEdit[cls="search"] {{ border:0; border-bottom:1px solid {LINE}; background:{WIN}; padding:6px 8px; color:{INK}; }}
QLineEdit[cls="search"]:focus {{ border-bottom-color:{ACCENT}; }}
QListWidget {{ border:0; background:transparent; outline:0; }}
QMenu {{ background:{WIN}; border:1px solid {LINE}; border-radius:8px; padding:5px; color:{INK}; }}
QMenu::item {{ padding:6px 24px 6px 10px; border-radius:5px; }}
QMenu::item:selected {{ background:{SURFACE}; color:{INK}; }}
QMenu::item:disabled {{ color:{MUTED}; }}
QMenu::separator {{ height:1px; background:{LINE}; margin:4px 2px; }}
QDialog {{ background:{WIN}; }}
QDialog QLabel, QDialog QCheckBox {{ color:{INK}; background:transparent; }}
QToolTip {{ background:{INK}; color:{WIN}; border:0; padding:4px 6px; }}
QScrollBar:vertical {{ background:transparent; width:8px; margin:2px; }}
QScrollBar::handle:vertical {{ background:{LINE}; border-radius:3px; min-height:24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
"""

# ==========================================
# COLOUR MATH
# ==========================================
def clamp(x, a, b):
    return max(a, min(b, x))


def wrap360(h):
    return h % 360.0


def norm_hex(text):
    """Accepts '#abc', 'abc', 'AABBCC', '0xAABBCC'. Returns '#AABBCC' or None."""
    if not text:
        return None
    v = text.strip()
    if v.lower().startswith("0x"):
        v = v[2:]
    v = v.lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6 or any(c not in "0123456789abcdefABCDEF" for c in v):
        return None
    return "#" + v.upper()


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def rgb_to_hex(r, g, b):
    return "#{:02X}{:02X}{:02X}".format(*(int(round(clamp(v, 0, 1) * 255)) for v in (r, g, b)))


def _to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _to_srgb(c):
    c = clamp(c, 0, 1)
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _cbrt(x):
    return math.copysign(abs(x) ** (1 / 3), x)


def lin_to_oklab(r, g, b):
    l = _cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = _cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = _cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklab_to_lin(L, a, b):
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def hex_to_oklab(h):
    return lin_to_oklab(*(_to_lin(c) for c in hex_to_rgb(h)))


def hex_to_oklch(h):
    L, a, b = hex_to_oklab(h)
    return L, math.hypot(a, b), wrap360(math.degrees(math.atan2(b, a)))


def oklch_to_hex(L, C, h):
    L = clamp(L, 0, 1)
    C = max(0.0, C)
    hr = math.radians(h)

    def in_gamut(c):
        return all(-1e-4 <= v <= 1 + 1e-4 for v in oklab_to_lin(L, c * math.cos(hr), c * math.sin(hr)))

    if not in_gamut(C):  # reduce chroma until the colour fits in sRGB
        lo, hi = 0.0, C
        for _ in range(22):
            mid = (lo + hi) / 2
            if in_gamut(mid):
                lo = mid
            else:
                hi = mid
        C = lo
    r, g, b = oklab_to_lin(L, C * math.cos(hr), C * math.sin(hr))
    return rgb_to_hex(_to_srgb(r), _to_srgb(g), _to_srgb(b))


def hex_to_hsv(h):
    r, g, b = hex_to_rgb(h)
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    hue = 0.0
    if d:
        if mx == r:
            hue = ((g - b) / d) % 6
        elif mx == g:
            hue = (b - r) / d + 2
        else:
            hue = (r - g) / d + 4
        hue = wrap360(hue * 60)
    return hue, (d / mx if mx else 0.0), mx


def hsv_to_hex(h, s, v):
    h = wrap360(h)
    s, v = clamp(s, 0, 1), clamp(v, 0, 1)
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return rgb_to_hex(r + m, g + m, b + m)


ENGINES = {
    "oklch": {"base": lambda hx: hex_to_oklch(hx), "make": oklch_to_hex, "cmax": 0.32},
    "hsv": {"base": lambda hx: (lambda h, s, v: (v, s * 0.25, h))(*hex_to_hsv(hx)),
            "make": lambda L, C, h: hsv_to_hex(h, C / 0.25, L), "cmax": 0.25},
}

# Machado, Oliveira & Fernandes (2009), severity 1.0, applied in linear RGB
CVD_MATRICES = {
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "tritan": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def simulate_cvd(hex_color, kind):
    m = CVD_MATRICES.get(kind)
    if not m:
        return hex_color
    c = [_to_lin(v) for v in hex_to_rgb(hex_color)]
    return rgb_to_hex(*(_to_srgb(clamp(row[0] * c[0] + row[1] * c[1] + row[2] * c[2], 0, 1)) for row in m))


def delta_e(a, b):
    """Perceptual distance (OKLab Euclidean x100). <6 hard to tell apart, >10 clear."""
    p, q = hex_to_oklab(a), hex_to_oklab(b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q))) * 100


def min_pair(pal):
    best, pair = float("inf"), None
    for i in range(len(pal)):
        for j in range(i + 1, len(pal)):
            d = delta_e(pal[i], pal[j])
            if d < best:
                best, pair = d, (i, j)
    return best, pair


def rgb01(hx):
    return "[" + ", ".join(f"{v:.3f}" for v in hex_to_rgb(hx)) + "]"


# ==========================================
# HARMONY RULES
# ==========================================
def _lin(i, n):
    return i / (n - 1) if n > 1 else 0.5


def _cycle(b, n, anchors, o):
    k = len(anchors)
    out = []
    for i in range(n):
        p = i // k
        step = 0 if p == 0 else (1 if p % 2 else -1) * math.ceil(p / 2) * (0.06 + 0.14 * o["variation"])
        out.append((b[0] + step, b[1] * (0.85 if p else 1), b[2] + anchors[i % k]))
    return out


def _even(k):
    return [i * 360.0 / k for i in range(k)]


def _vary(i, o, a=0.05):
    return (-1 if i % 2 else 1) * a * o["variation"]


def _r_mono(b, n, o):
    amp = 0.15 + 0.3 * o["variation"]
    hi, lo = min(0.95, b[0] + amp), max(0.22, b[0] - amp)
    return [(hi + (lo - hi) * _lin(i, n), b[1] * (1 - 0.5 * abs(_lin(i, n) - 0.5)), b[2]) for i in range(n)]


def _r_analog(b, n, o):
    return [(b[0] + _vary(i, o, 0.06), b[1], b[2] + (i - (n - 1) / 2) * o["spread"]) for i in range(n)]


def _r_accent(b, n, o):
    out = []
    for i in range(n):
        if i == n - 1 and n > 2:
            out.append((b[0], b[1] * 1.1, b[2] + 180))
        else:
            out.append((b[0] + _vary(i, o, 0.06), b[1], b[2] + (i - (n - 2) / 2) * o["spread"]))
    return out


def _r_golden(b, n, o):
    return [(b[0] + (0, 0.1, -0.1)[i % 3] * o["variation"] * 1.5, b[1], b[2] + i * 137.508) for i in range(n)]


def _t(i, n):
    return _lin(i, n) if n > 1 else 0.0


def _r_shades(b, n, o):
    return [(b[0] - (b[0] - 0.2) * _t(i, n), b[1] * (1 - 0.4 * _t(i, n)), b[2]) for i in range(n)]


def _r_tints(b, n, o):
    return [(b[0] + (0.96 - b[0]) * _t(i, n), b[1] * (1 - 0.8 * _t(i, n)), b[2]) for i in range(n)]


def _r_tones(b, n, o):
    return [(b[0] + (0.6 - b[0]) * _t(i, n) * 0.6, b[1] * (1 - 0.85 * _t(i, n)), b[2]) for i in range(n)]


def _r_ramp(b, n, o):
    return [(0.95 - 0.75 * _lin(i, n), b[1] * math.sin(math.pi * (0.12 + 0.76 * _lin(i, n))), b[2]) for i in range(n)]


def _mood(L, C, a=0.05):
    def f(b, n, o):
        return [(L + _vary(i, o, a), C, b[2] + i * 360.0 / n) for i in range(n)]
    return f


def _r_earthy(b, n, o):
    return [((0.45, 0.62, 0.76)[i % 3] + _vary(i, o, 0.03), 0.085, 30 + _lin(i, n) * 85) for i in range(n)]


def _r_warm(b, n, o):
    return [(0.74 - (i % 2) * 0.1 * (0.4 + o["variation"]), 0.16, 15 + _lin(i, n) * 85) for i in range(n)]


def _r_cool(b, n, o):
    return [(0.68 - (i % 2) * 0.1 * (0.4 + o["variation"]), 0.13, 160 + _lin(i, n) * 140) for i in range(n)]


def _r_distinct(b, n, o):
    return [((0.58, 0.78, 0.68, 0.48)[i % 4], 0.15, b[2] + i * 137.508) for i in range(n)]


def _r_equal(b, n, o):
    return [(clamp(b[0], 0.55, 0.8), clamp(b[1], 0.08, 0.14), b[2] + i * 360.0 / n) for i in range(n)]


def _r_seq(b, n, o):
    out = []
    for i in range(n):
        t = _lin(i, n)
        out.append((0.95 - 0.7 * t, max(b[1], 0.1) * (0.25 + 0.75 * min(1, t * 1.4)), b[2] + (t - 0.5) * o["spread"]))
    return out


def _r_div(b, n, o):
    out = []
    for i in range(n):
        t = _lin(i, n)
        d = abs(2 * t - 1)
        out.append((0.95 - 0.48 * d, max(b[1], 0.1) * d, b[2] if t < 0.5 else b[2] + 180))
    return out


def _r_paired(b, n, o):
    k = math.ceil(n / 2)
    return [(0.5 if i % 2 else 0.82, 0.15 if i % 2 else 0.08, b[2] + (i // 2) * 360.0 / k) for i in range(n)]


def _r_cvd(b, n, o):
    return [(0.32 + 0.6 * _lin(i, n), 0.13, (255, 65, 330, 200)[i % 4]) for i in range(n)]


def _r_chainlig(b, n, o):
    out = []
    for i in range(n):
        if i == n - 1 and n > 1:
            out.append((0.72, 0.2, b[2] + 180))
        else:
            out.append((0.78 - (i % 2) * 0.1, 0.07, b[2] + (i - (n - 2) / 2) * o["spread"]))
    return out


_W, _LS, _MO, _ST = "Colour wheel", "Light & shade", "Mood", "For structures"
RULES = [
    (_W, "mono", "Monochromatic", "One hue in light-to-dark steps", ("variation",), _r_mono),
    (_W, "analog", "Analogous", "Neighbouring hues on the wheel", ("spread", "variation"), _r_analog),
    (_W, "accent", "Analogous + accent", "Neighbours plus one opposite accent", ("spread", "variation"), _r_accent),
    (_W, "compl", "Complementary", "Seed and its opposite", ("variation",), lambda b, n, o: _cycle(b, n, [0, 180], o)),
    (_W, "split", "Split complementary", "Seed plus the two neighbours of its opposite", ("spread", "variation"),
     lambda b, n, o: _cycle(b, n, [0, 180 - o["spread"], 180 + o["spread"]], o)),
    (_W, "dsplit", "Double split", "Two hues each side of the seed–opposite axis", ("spread", "variation"),
     lambda b, n, o: _cycle(b, n, [-o["spread"] / 2, o["spread"] / 2, 180 - o["spread"] / 2, 180 + o["spread"] / 2], o)),
    (_W, "triad", "Triadic", "Three hues 120° apart", ("variation",), lambda b, n, o: _cycle(b, n, _even(3), o)),
    (_W, "rect", "Rectangle", "Two opposite pairs, set apart by the spread", ("spread", "variation"),
     lambda b, n, o: _cycle(b, n, [0, o["spread"] * 2, 180, 180 + o["spread"] * 2], o)),
    (_W, "square", "Square", "Four hues 90° apart", ("variation",), lambda b, n, o: _cycle(b, n, _even(4), o)),
    (_W, "penta", "Pentadic", "Five hues 72° apart", ("variation",), lambda b, n, o: _cycle(b, n, _even(5), o)),
    (_W, "hexa", "Hexadic", "Six hues 60° apart", ("variation",), lambda b, n, o: _cycle(b, n, _even(6), o)),
    (_W, "golden", "Golden angle", "Each hue 137.5° after the previous one", ("variation",), _r_golden),
    (_W, "clash", "Clash", "Seed with hues 90° either side: bold, energetic", ("variation",),
     lambda b, n, o: _cycle(b, n, [0, 90, 270], o)),
    (_LS, "shades", "Shades", "Seed mixed toward black", (), _r_shades),
    (_LS, "tints", "Tints", "Seed mixed toward white", (), _r_tints),
    (_LS, "tones", "Tones", "Seed mixed toward grey", (), _r_tones),
    (_LS, "ramp", "Tint to shade", "Full light-to-dark ramp through the seed", (), _r_ramp),
    (_MO, "pastel", "Pastel", "Soft and light. Good for surfaces", ("variation",), _mood(0.88, 0.075, 0.03)),
    (_MO, "vivid", "Vivid", "Saturated and bright. Good for cartoons", ("variation",), _mood(0.7, 0.19)),
    (_MO, "muted", "Muted", "Calm, greyed colours", ("variation",), _mood(0.62, 0.055)),
    (_MO, "earthy", "Earthy", "Browns, ochres and olives (ignores the seed hue)", ("variation",), _r_earthy),
    (_MO, "neon", "Neon", "Electric colours for dark backgrounds", ("variation",), _mood(0.82, 0.3, 0.04)),
    (_MO, "jewel", "Jewel tones", "Deep, rich colours", ("variation",), _mood(0.5, 0.16)),
    (_MO, "candy", "Candy", "Bright pinks, mints and lemons", ("variation",), _mood(0.85, 0.14, 0.03)),
    (_MO, "warm", "Warm", "Reds, oranges and yellows only (ignores the seed hue)", ("variation",), _r_warm),
    (_MO, "cool", "Cool", "Greens, blues and violets only (ignores the seed hue)", ("variation",), _r_cool),
    (_ST, "distinct", "Maximally distinct", "Golden-angle hues, stepped lightness. For many chains", (), _r_distinct),
    (_ST, "equalL", "Equal lightness", "Same brightness, only the hue differs", (), _r_equal),
    (_ST, "seq", "Sequential", "Light to dark with a hue drift. For B-factor or pLDDT", ("spread",), _r_seq),
    (_ST, "div", "Diverging", "Seed to its opposite through a light centre. For charge or ΔΔG", (), _r_div),
    (_ST, "paired", "Paired", "A light and a dark of each hue. For domains within chains", (), _r_paired),
    (_ST, "cvd", "Colour-blind friendly", "Blue, orange and magenta with large lightness steps (ignores the seed hue)", (), _r_cvd),
    (_ST, "chainlig", "Chain & ligand", "Calm protein chains plus one vivid ligand accent", ("spread",), _r_chainlig),
]
RULE = {r[1]: r for r in RULES}


def harmony_points(seed, rule_id, n, s, no_jitter=False):
    """Returns [{'L','C','h','hex'}] for a rule. `s` holds the harmony settings."""
    eng = ENGINES[s["engine"]]
    L0, C0, h0 = eng["base"](seed)
    if C0 < 0.02:
        C0 = 0.1
    o = {"spread": s["spread"], "variation": s["variation"]}
    rnd = random.Random(s["jitter"] or 1)
    pts = []
    for L, C, h in RULE[rule_id][5]((L0, C0, h0), n, o):
        L, C = L + s["light"], max(0.0, C * s["vib"])
        if s["jitter"] and not no_jitter:
            h += (rnd.random() - 0.5) * 24
            L += (rnd.random() - 0.5) * 0.08
        L, h = clamp(L, 0.12, 0.97), wrap360(h)
        pts.append({"L": L, "C": C, "h": h, "hex": eng["make"](L, C, h)})
    return order_points(pts, "gen" if no_jitter else s["order"])


def order_points(pts, mode):
    if mode == "hue":
        return sorted(pts, key=lambda p: p["h"])
    if mode == "light":
        return sorted(pts, key=lambda p: -hex_to_oklab(p["hex"])[0])
    if mode == "contrast" and len(pts) > 2:
        left, out = list(pts[1:]), [pts[0]]
        while left:
            last = out[-1]["hex"]
            j = max(range(len(left)), key=lambda k: delta_e(last, left[k]["hex"]))
            out.append(left.pop(j))
        return out
    return pts


# ==========================================
# COLORMAP CATALOGUE
# ==========================================
OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]
TOL_BRIGHT = ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"]

# Used only when Matplotlib is not installed.
FALLBACK_STOPS = {
    "viridis": "#440154 #482878 #3E4A89 #31688E #26828E #1F9E89 #35B779 #6DCD59 #B4DE2C #FDE725",
    "plasma": "#0D0887 #46039F #7201A8 #9C179E #BD3786 #D8576B #ED7953 #FB9F3A #FDCA26 #F0F921",
    "magma": "#000004 #180F3D #440F76 #721F81 #9E2F7F #CD4071 #F1605D #FD9668 #FECA8D #FCFDBF",
    "cividis": "#00224E #123570 #3B496C #575D6D #707173 #8A8779 #A69D75 #C4B56C #E4CF5B #FEE838",
    "coolwarm": "#3B4CC0 #6889EE #9ABBFF #C9D7F0 #EDD1C2 #F7A889 #E26952 #B40426",
    "RdBu": "#67001F #B2182B #D6604D #F4A582 #FDDBC7 #F7F7F7 #D1E5F0 #92C5DE #4393C3 #2166AC #053061",
    "Spectral": "#9E0142 #D53E4F #F46D43 #FDAE61 #FEE08B #FFFFBF #E6F598 #ABDDA4 #66C2A5 #3288BD #5E4FA2",
    "Blues": "#F7FBFF #DEEBF7 #C6DBEF #9ECAE1 #6BAED6 #4292C6 #2171B5 #08519C #08306B",
}
FALLBACK_LISTS = {
    "tab10": "#1F77B4 #FF7F0E #2CA02C #D62728 #9467BD #8C564B #E377C2 #7F7F7F #BCBD22 #17BECF",
    "Set2": "#66C2A5 #FC8D62 #8DA0CB #E78AC3 #A6D854 #FFD92F #E5C494 #B3B3B3",
}

MPL_GROUPS = [
    ("Perceptually uniform", ["viridis", "plasma", "inferno", "magma", "cividis"]),
    ("Sequential", ["Greys", "Purples", "Blues", "Greens", "Oranges", "Reds", "YlOrBr", "YlOrRd", "OrRd", "PuRd",
                    "RdPu", "BuPu", "GnBu", "PuBu", "YlGnBu", "PuBuGn", "BuGn", "YlGn"]),
    ("Sequential (2)", ["binary", "gist_yarg", "gist_gray", "gray", "bone", "pink", "spring", "summer", "autumn",
                        "winter", "cool", "Wistia", "hot", "afmhot", "gist_heat", "copper"]),
    ("Diverging", ["PiYG", "PRGn", "BrBG", "PuOr", "RdGy", "RdBu", "RdYlBu", "RdYlGn", "Spectral", "coolwarm",
                   "bwr", "seismic"]),
    ("Diverging · dark centre", ["berlin", "managua", "vanimo"]),
    ("Cyclic", ["twilight", "twilight_shifted", "hsv"]),
    ("Qualitative", ["Pastel1", "Pastel2", "Paired", "Accent", "Dark2", "Set1", "Set2", "Set3", "tab10", "tab20",
                     "tab20b", "tab20c"]),
    ("Miscellaneous", ["turbo", "cubehelix", "terrain", "ocean", "gist_earth", "gist_stern", "gnuplot", "gnuplot2",
                       "CMRmap", "brg", "gist_rainbow", "rainbow", "jet", "nipy_spectral", "gist_ncar", "flag", "prism"]),
]
CMAP_ALIASES = {"Grays", "grey", "gist_grey", "gist_yerg"}
CVD_SAFE = {"viridis", "plasma", "inferno", "magma", "cividis", "Okabe-Ito", "Tol bright"}
NEW_310 = {"berlin", "managua", "vanimo"}


class CmapEntry:
    def __init__(self, name, group, kind, data=None, qual=False):
        self.name, self.group, self.kind, self.data, self.qual = name, group, kind, data, qual
        self.badges = []
        if name in CVD_SAFE or name.startswith("cmc."):
            self.badges.append("CVD-safe")
        if name in NEW_310:
            self.badges.append("New · mpl 3.10")
        if name.startswith("cmc."):
            self.badges.append("cmcrameri")
        if name.startswith("cmo."):
            self.badges.append("cmocean")


def _mpl_cmap(name):
    try:
        return matplotlib.colormaps[name]
    except Exception:
        import matplotlib.cm as mcm
        return mcm.get_cmap(name)


def build_catalogue():
    cat = [CmapEntry("Okabe-Ito", "Colour-blind safe", "list", OKABE_ITO, True),
           CmapEntry("Tol bright", "Colour-blind safe", "list", TOL_BRIGHT, True)]
    if not HAS_MATPLOTLIB:
        for n, s in FALLBACK_STOPS.items():
            cat.append(CmapEntry(n, "Built-in", "stops", s.split()))
        for n, s in FALLBACK_LISTS.items():
            cat.append(CmapEntry(n, "Built-in", "list", s.split(), True))
        return cat
    try:
        registered = [n for n in matplotlib.colormaps if not n.endswith("_r")]
    except Exception:
        import matplotlib.pyplot as plt
        registered = [n for n in plt.colormaps() if not n.endswith("_r")]
    reg = set(registered)
    used = set()
    for group, names in MPL_GROUPS:
        for n in names:
            if n in reg:
                cat.append(_mpl_entry(n, group))
                used.add(n)
    extra = {"cmc.": "Scientific · cmcrameri", "cmo.": "Scientific · cmocean"}
    for n in sorted(reg - used - CMAP_ALIASES, key=str.lower):
        group = next((g for p, g in extra.items() if n.startswith(p)), "Other")
        cat.append(_mpl_entry(n, group))
    group_order = ["Colour-blind safe"] + [g for g, _ in MPL_GROUPS] + list(extra.values()) + ["Other"]
    cat.sort(key=lambda e: group_order.index(e.group) if e.group in group_order else 99)
    return cat


def _mpl_entry(name, group):
    cm = _mpl_cmap(name)
    qual = isinstance(cm, mcolors.ListedColormap) and cm.N <= 24
    return CmapEntry(name, group, "mpl", cm, qual)


def cmap_sample(entry, t):
    if entry.kind == "mpl":
        # float() matters: matplotlib treats an int 1 as a lookup-table index, not the end of the map
        return mcolors.to_hex(entry.data(float(clamp(t, 0.0, 1.0)))).upper()
    s = entry.data
    x = clamp(t, 0, 1) * (len(s) - 1)
    i = min(int(x), len(s) - 2)
    f = x - i
    a, b = hex_to_rgb(s[i]), hex_to_rgb(s[i + 1])
    return rgb_to_hex(*(u + (v - u) * f for u, v in zip(a, b)))


def cmap_list(entry):
    if entry.kind == "mpl":
        return [mcolors.to_hex(c).upper() for c in entry.data.colors]
    return list(entry.data)


def cmap_colors(entry, n, a=0.0, b=1.0, rev=False):
    if entry.qual:
        lst = cmap_list(entry)
        out = [lst[i % len(lst)] for i in range(n)]
        return out[::-1] if rev else out
    out = []
    for i in range(n):
        t = a + (b - a) * _lin(i, n)
        out.append(cmap_sample(entry, 1 - t if rev else t))
    return out


def cmap_preview(entry, rev=False, k=40):
    if entry.qual:
        lst = cmap_list(entry)
        return lst[::-1] if rev else lst
    return [cmap_sample(entry, 1 - i / (k - 1) if rev else i / (k - 1)) for i in range(k)]


# ==========================================
# TRENDS: ready-made palettes made by people
# ==========================================
# These open collections are bundled so that the tab works offline.
# Public domain (CC0):
#   MET_PALETTES  : MetBrewer, Blake R. Mills
#   PNW_PALETTES  : PNWColors, Jake Lawlor
# MIT licensed:
#   MOMA_PALETTES : MoMAColors, Copyright (c) 2023 MoMAColors authors
#   WES_PALETTES  : wesanderson, Copyright (c) 2022 Karthik Ram
#   GHIBLI_PALETTES : ghibli, Copyright (c) 2020 Ewen Henderson
#   DIRECTOR_PALETTES : awesome-director-color-palettes, Copyright (c) 2026 GladCut
#   TARANTINO_PALETTES : tarantino, Copyright (c) 2021 Rui Qiu
#   LYNCH_PALETTES : Lynch, Copyright (c) 2019-2020 Georgios Karamanis
#   LALALAND_PALETTES : lalaland, Copyright (c) 2019 Simran Vatsa
#   STARWARS_PALETTES : spaceMovie, Copyright (c) 2017 Christopher Hamm
#   LOTR_PALETTES : lotr, Copyright (c) 2025 Chayce Reed
#   PARK_* : ThemePark, Copyright (c) 2023 Matthew B. Jané
#   NOSTROMO_PALETTES : Nostromo, Copyright (c) 2025 Garrett Vorbeck
#   MUTHUR_PALETTES : omarchy-weyland-yutani-theme, Copyright (c) 2026 Alex Baidan
#   HORROR_PALETTES : bloodyR, Copyright (c) 2019 Jess S
#   ASTER_PALETTES : ariaster, Copyright (c) 2026 Zack Horve
#   CHROMOTOME_PALETTES : chromotome, Copyright (c) 2019 Kjetil Midtgarden Golid
#   COMMUNITY_TOP : nice-color-palettes, Copyright (c) 2016 Jam3 (top palettes of COLOURlovers)
#   WADA_*        : dictionary-of-colour-combinations, Copyright (c) 2020 Matt DesLauriers
#                   (Sanzo Wada, 1883-1967; data first compiled by Dain M. Blodorn Kim)
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
# documentation files (the "Software"), to deal in the Software without restriction, including without limitation
# the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and
# to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above
# copyright notice and this permission notice shall be included in all copies or substantial portions of the
# Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
# LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT
# SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
# DEALINGS IN THE SOFTWARE.
COMMUNITY_TOP = (
    "69D2E7-A7DBD8-E0E4CC-F38630-FA6900 FE4365-FC9D9A-F9CDAD-C8C8A9-83AF9B ECD078-D95B43-C02942-542437-53777A "
    "556270-4ECDC4-C7F464-FF6B6B-C44D58 774F38-E08E79-F1D4AF-ECE5CE-C5E0DC E8DDCB-CDB380-036564-033649-031634 "
    "490A3D-BD1550-E97F02-F8CA00-8A9B0F 594F4F-547980-45ADA8-9DE0AD-E5FCC2 00A0B0-6A4A3C-CC333F-EB6841-EDC951 "
    "E94E77-D68189-C6A49A-C6E5D9-F4EAD5 3FB8AF-7FC7AF-DAD8A7-FF9E9D-FF3D7F D9CEB2-948C75-D5DED9-7A6A53-99B2B7 "
    "FFFFFF-CBE86B-F2E9E1-1C140D-CBE86B EFFFCD-DCE9BE-555152-2E2633-99173C 343838-005F6B-008C9E-00B4CC-00DFFC "
    "413E4A-73626E-B38184-F0B49E-F7E4BE FF4E50-FC913A-F9D423-EDE574-E1F5C4 99B898-FECEA8-FF847C-E84A5F-2A363B "
    "655643-80BCA3-F6F7BD-E6AC27-BF4D28 00A8C6-40C0CB-F9F2E7-AEE239-8FBE00 351330-424254-64908A-E8CAA4-CC2A41 "
    "554236-F77825-D3CE3D-F1EFA5-60B99A 5D4157-838689-A8CABA-CAD7B2-EBE3AA 8C2318-5E8C6A-88A65E-BFB35A-F2C45A "
    "FAD089-FF9C5B-F5634A-ED303C-3B8183 FF4242-F4FAD2-D4EE5E-E1EDB9-F0F2EB F8B195-F67280-C06C84-6C5B7B-355C7D "
    "D1E751-FFFFFF-000000-4DBCE9-26ADE4 1B676B-519548-88C425-BEF202-EAFDE6 5E412F-FCEBB6-78C0A8-F07818-F0A830 "
    "BCBDAC-CFBE27-F27435-F02475-3B2D38 452632-91204D-E4844A-E8BF56-E2F7CE EEE6AB-C5BC8E-696758-45484B-36393B "
    "F0D8A8-3D1C00-86B8B1-F2D694-FA2A00 2A044A-0B2E59-0D6759-7AB317-A0C55F F04155-FF823A-F2F26F-FFF7BD-95CFB7 "
    "B9D7D9-668284-2A2829-493736-7B3B3B BBBB88-CCC68D-EEDD99-EEC290-EEAA88 B3CC57-ECF081-FFBE40-EF746F-AB3E5B "
    "A3A948-EDB92E-F85931-CE1836-009989 300030-480048-601848-C04848-F07241 67917A-170409-B8AF03-CCBF82-E33258 "
    "AAB3AB-C4CBB7-EBEFC9-EEE0B7-E8CAAF E8D5B7-0E2430-FC3A51-F5B349-E8D5B9 AB526B-BCA297-C5CEAE-F0E2A4-F4EBC3 "
    "607848-789048-C0D860-F0F0D8-604848 B6D8C0-C8D9BF-DADABD-ECDBBC-FEDCBA A8E6CE-DCEDC2-FFD3B5-FFAAA6-FF8C94 "
    "3E4147-FFFEDF-DFBA69-5A2E2E-2A2C31 FC354C-29221F-13747D-0ABFBC-FCF7C5 CC0C39-E6781E-C8CF02-F8FCC1-1693A7 "
    "1C2130-028F76-B3E099-FFEAAD-D14334 A7C5BD-E5DDCB-EB7B59-CF4647-524656 DAD6CA-1BB0CE-4F8699-6A5E72-563444 "
    "5C323E-A82743-E15E32-C0D23E-E5F04C EDEBE6-D6E1C7-94C7B6-403B33-D3643B FDF1CC-C6D6B8-987F69-E3AD40-FCD036 "
    "230F2B-F21D41-EBEBBC-BCE3C5-82B3AE B9D3B0-81BDA4-B28774-F88F79-F6AA93 3A111C-574951-83988E-BCDEA5-E6F9BC "
    "5E3929-CD8C52-B7D1A3-DEE8BE-FCF7D3 1C0113-6B0103-A30006-C21A01-F03C02 000000-9F111B-B11623-292C37-CCCCCC "
    "382F32-FFEAF2-FCD9E5-FBC5D8-F1396D E3DFBA-C8D6BF-93CCC6-6CBDB5-1A1F1E F6F6F6-E8E8E8-333333-990100-B90504 "
    "1B325F-9CC4E4-E9F2F9-3A89C9-F26C4F A1DBB2-FEE5AD-FACA66-F7A541-F45D4C C1B398-605951-FBEEC2-61A6AB-ACCEC0 "
    "5E9FA3-DCD1B4-FAB87F-F87E7B-B05574 951F2B-F5F4D7-E0DFB1-A5A36C-535233 8DCCAD-988864-FEA6A2-F9D6AC-FFE9AF "
    "2D2D29-215A6D-3CA2A2-92C7A3-DFECE6 413D3D-040004-C8FF00-FA023C-4B000F EFF3CD-B2D5BA-61ADA0-248F8D-605063 "
    "FFEFD3-FFFEE4-D0ECEA-9FD6D2-8B7A5E CFFFDD-B4DEC1-5C5863-A85163-FF1F4C 9DC9AC-FFFEC7-F56218-FF9D2E-919167 "
    "4E395D-827085-8EBE94-CCFC8E-DC5B3E A8A7A7-CC527A-E8175D-474747-363636 F8EDD1-D88A8A-474843-9D9D93-C5CFC6 "
    "046D8B-309292-2FB8AC-93A42A-ECBE13 F38A8A-55443D-A0CAB5-CDE9CA-F1EDD0 A70267-F10C49-FB6B41-F6D86B-339194 "
    "FF003C-FF8A00-FABE28-88C100-00C176 FFEDBF-F7803C-F54828-2E0D23-F8E4C1 4E4D4A-353432-94BA65-2790B0-2B4E72 "
    "0CA5B0-4E3F30-FEFEEB-F8F4E4-A5B3AA 4D3B3B-DE6262-FFB88C-FFD0B3-F5E0D3 FFFBB7-A6F6AF-66B6AB-5B7C8D-4F2958 "
    "EDF6EE-D1C089-B3204D-412E28-151101 9D7E79-CCAC95-9A947C-748B83-5B756C FCFEF5-E9FFE1-CDCFB7-D6E6C3-FAFBE3 "
    "9CDDC8-BFD8AD-DDD9AB-F7AF63-633D2E 30261C-403831-36544F-1F5F61-0B8185 AAFF00-FFAA00-FF00AA-AA00FF-00AAFF "
    "D1313D-E5625C-F9BF76-8EB2C5-615375 FFE181-EEE9E5-FAD3B2-FFBA7F-FF9C97 73C8A9-DEE1B6-E1B866-BD5532-373B44 "
    "805841-DCF7F3-FFFCDD-FFD8D8-F5A2A2 379F7A-78AE62-BBB749-E0FBAC-1F1C0D CAFF42-EBF7F8-D0E0EB-88ABC2-49708A "
    "C2412D-D1AA34-A7A844-A46583-5A1E4A 75616B-BFCFF7-DCE4F7-F8F3BF-D34017 111625-341931-571B3C-7A1E48-9D2053 "
    "82837E-94B053-BDEB07-BFFA37-E0E0E0 7E5686-A5AAD9-E8F9A2-F8A13F-BA3C3D 312736-D4838F-D6ABB1-D9D9D9-C4FFEB "
    "395A4F-432330-853C43-F25C5E-FFA566 FDE6BD-A1C5AB-F4DD51-D11E48-632F53 84B295-ECCF8D-BB8138-AC2005-2C1507 "
    "058789-503D2E-D54B1A-E3A72F-F0ECC9 6DA67A-77B885-86C28B-859987-4A4857 BED6C7-ADC0B4-8A7E66-A79B83-BBB2A1 "
    "261C21-6E1E62-B0254F-DE4126-EB9605 EFD9B4-D6A692-A39081-4D6160-292522 E21B5A-9E0C39-333333-FBFFE3-83A300 "
    "F2E3C6-FFC6A5-E6324B-2B2B2B-353634 C75233-C78933-D6CEAA-79B5AC-5E2F46 793A57-4D3339-8C873E-D1C5A5-A38A5F "
    "512B52-635274-7BB0A8-A7DBAB-E4F5B1 11644D-A0B046-F2C94E-F78145-F24E4E 59B390-F0DDAA-E47C5D-E32D40-152B3C "
    "FDFFD9-FFF0B8-FFD6A3-FAAD8E-142F30 B5AC01-ECBA09-E86E1C-D41E45-1B1521 C7FCD7-D9D5A7-D9AB91-E6867A-ED4A6A "
    "11766D-410936-A40B54-E46F0A-F0B300 595643-4E6B66-ED834E-EBCC6E-EBE1C5 F1396D-FD6081-F3FFEB-ACC95F-8F9924 "
    "331327-991766-D90F5A-F34739-FF6E27 EFEECC-FE8B05-FE0557-400403-0AABBA BF496A-B39C82-B8C99D-F0D399-595151 "
    "B7CBBF-8C886F-F9A799-F4BFAD-F5DABD FFB884-F5DF98-FFF8D4-C0D1C2-2E4347 E5EAA4-A8C4A2-69A5A4-616382-66245B "
    "E0EFF1-7DB4B5-FFFFFF-680148-000000 B1E6D1-77B1A9-3D7B80-270A33-451A3E E4DED0-ABCCBD-7DBEB8-181619-E32F21 "
    "E9E0D1-91A398-33605A-070001-68462B FC284F-FF824A-FEA887-F6E7F7-D1D0D7 FFAB07-E9D558-72AD75-0E8D94-434D53 "
    "6DA67A-99A66D-A9BD68-B5CC6A-C0DE5D 311D39-67434F-9B8E7E-C3CCAF-A51A41 CFB590-9E9A41-758918-564334-49281F "
    "5CACC4-8CD19D-CEE879-FCB653-FF5254 44749D-C6D4E1-FFFFFF-EBE7E0-BDB8AD 807462-A69785-B8FAFF-E8FDFF-665C49 "
    "E7EDEA-FFC52C-FB0C06-030D4F-CEECEF CCF390-E0E05A-F7C41F-FC930A-FF003D 2B222C-5E4352-965D62-C7956D-F2D974 "
    "CC5D4C-FFFEC6-C7D1AF-96B49C-5B5847 E4E4C5-B9D48B-8D2036-CE0A31-D3E4C5 E3E8CD-BCD8BF-D3B9A3-EE9C92-FE857E "
    "360745-D61C59-E7D84B-EFEAC5-1B8798 EC4401-CC9B25-13CD4A-7B6ED6-5E525C EB9C4D-F2D680-F3FFCF-BAC9A9-697060 "
    "F2E8C4-98D9B6-3EC9A7-2B879E-616668 F5DD9D-BCC499-92A68A-7B8F8A-506266 FFF3DB-E7E4D5-D3C8B4-C84648-703E3B "
    "041122-259073-7FDA89-C8E98E-E6F99D 8D7966-A8A39D-D8C8B8-E2DDD9-F8F1E9 C6CCA5-8AB8A8-6B9997-54787D-615145 "
    "1D1313-24B694-D22042-A3B808-30C4C9 4B1139-3B4058-2A6E78-7A907C-C9B180 2D1B33-F36A71-EE887A-E4E391-9ABC8A "
    "F0FFC9-A9DA88-62997A-72243D-3B0819 429398-6B5D4D-B0A18F-DFCDB4-FBEED3 9D9E94-C99E93-F59D92-E5B8AD-D5D2C8 "
    "95A131-C8CD3B-F6F1DE-F5B9AE-EE0B5B 322938-89A194-CFC89A-CC883A-A14016 540045-C60052-FF714B-EAFF87-ACFFE9 "
    "79254A-795C64-79927D-AEB18E-E3CF9E 452E3C-FF3D5A-FFB969-EAF27E-3B8C88 2B2726-0A516D-018790-7DAD93-BACCA4 "
    "027B7F-FFA588-D62957-BF1E62-572E4F FA6A64-7A4E48-4A4031-F6E2BB-9EC6B8 FB6900-F63700-004853-007E80-00B9BD "
    "F06D61-DA825F-C4975C-A8AB7B-8CBF99 23192D-FD0A54-F57576-FEBF97-F5ECB7 F6D76B-FF9036-D6254D-FF5475-FDEBA9 "
    "A3C68C-879676-6E6662-4F364A-340735 A32C28-1C090B-384030-7B8055-BCA875 80A8A8-909D9E-A88C8C-FF0D51-7A8C89 "
    "6D9788-1E2528-7E1C13-BF0A0D-E6E1C2 373737-8DB986-ACCE91-BADB73-EFEAE4 E6B39A-E6CBA5-EDE3B4-8B9E9B-6D7578 "
    "280904-680E34-9A151A-C21B12-FC4B2A 4B3E4D-1E8C93-DBD8A2-C4AC30-D74F33 161616-C94D65-E7C049-92B35A-1F6764 "
    "234D20-36802D-77AB59-C9DF8A-F0F7DA A69E80-E0BA9B-E7A97E-D28574-3B1922 641F5E-676077-65AC92-C2C092-EDD48E "
    "E6EBA9-ABBB9F-6F8B94-706482-703D6F 26251C-EB0A44-F2643D-F2A73D-A0E8B7 FDCFBF-FEB89F-E23D75-5F0D3B-742365 "
    "FF7474-F59B71-C7C77F-E0E0A8-F1F1C1 4F364C-5E405F-6B6B6B-8F9E6F-B1CF72 230B00-A29D7F-D4CFA5-F8ECD4-AABE9B "
    "D4F7DC-DBE7B4-DBC092-E0846D-F51441 62A07B-4F8B89-536C8D-5C4F79-613860 6F5846-A95A52-E35B5D-F18052-FFA446 "
    "85847E-AB6A6E-F7345B-353130-CBCFB4 FF3366-C74066-8F4D65-575A65-1F6764 D3D5B0-B5CEA4-9DC19D-8C7C62-71443F "
    "FFFF99-D9CC8C-B39980-8C6673-663366 ED6464-BF6370-87586C-574759-1A1B1C D24858-EA8676-EAB05E-FDEECD-493831 "
    "F0F0D8-B4DEBE-77CCA4-666666-B4DF37 F3E7D7-F7D7CD-F8C7C9-E0C0C7-C7B9C5 CCB24C-F7D683-FFFDC0-FFFFFD-457D97 "
    "1A081F-4D1D4D-05676E-489C79-EBC288 C46564-F0E999-B8C99D-9B726F-EEB15B 7A5B3E-FAFAFA-FA4B00-CDBDAE-1F1F1F "
    "EEDA95-B7C27E-9A927B-8A6A6B-805566 D31900-FF6600-FFF2AF-7CB490-000000 E8C382-B39D69-A86B4C-7D1A0C-340A0B "
    "EBEAA9-EBC588-7D2948-3B0032-0E0B29 566965-948A71-CC9476-F2A176-FF7373 595B5A-14C3A2-0DE5A8-7CF49A-B8FD99 "
    "063940-195E63-3E838C-8EBDB6-ECE1C3 411F2D-AC4147-F88863-FFC27F-FFE29A 9DBCBC-F0F0AF-FF370F-332717-6BACBF "
    "E7E79D-C0D890-78A890-606078-D8A878 94654C-F89FA1-FABDBD-FAD6D6-FEFCD0 CDDBC2-F7E4C6-FB9274-F5565B-875346 "
    "F0DDBD-BA3622-851E25-520C30-1C997F 312C20-494D4B-7C7052-B3A176-E2CB92 029DAF-E5D599-FFC219-F07C19-E32551 "
    "3F2C26-DD423E-A2A384-EAC388-C5AD4B 0A0310-49007E-FF005B-FF7D10-FFB238 ECBE13-738C79-6A6B5F-2C2B26-A43955 "
    "FFF5DE-B8D9C8-917081-750E49-4D002B 1F1F20-2B4C7E-567EBB-606D80-DCE0E6 E7DD96-E16639-AD860A-B7023F-55024A "
    "CDECCC-EDD269-E88460-F23460-321D2E 574C41-E36B6B-E3A56B-E3C77B-96875A DDE0CF-C6BE9A-AD8B32-937460-8C5B7B "
    "213435-46685B-648A64-A6B985-E1E3AC 181419-4A073C-9E0B41-CC3E18-F0971C 413040-6C6368-B9A173-EAA353-FFEFA9 "
    "4D3B36-EB613B-F98F6F-C1D9CD-F7EADC FFCDB8-FDEECF-C8C696-97BEA9-37260C E8D3A9-E39B7D-6E6460-89B399-BCBFA3 "
    "FFFFFF-FFFAEB-F0F0D8-CFCFCF-967C52 001449-012677-005BC5-00B4FC-17F9FF ED5672-160E32-9EAE8A-CDBB93-FBC599 "
    "130912-3E1C33-602749-B14623-F6921D FFFF00-CCD91A-99B333-668C4D-336666 4DAB8C-542638-8F244D-C9306B-E86F9E "
    "2B1719-02483E-057C46-9BB61B-F8BE00 FFABAB-FFDAAB-DDFFAB-ABE4FF-D9ABFF E6A06F-9E9C71-5E8271-33454E-242739 "
    "67BE9B-95D0B8-FCFCD7-F1DB42-F04158 1693A5-45B5C4-7ECECA-A0DED6-C7EDE8 CC2649-992C4B-66324C-33384E-003E4F "
    "E7EED0-CAD1C3-948E99-51425F-2E1437 785D56-BE4C54-C6B299-E6D5C1-FFF4E3 F7F3D5-FFDABF-FA9B9B-E88087-635063 "
    "E25858-E9D6AF-FFFFDD-C0EFD2-384252 ACDEB2-E1EAB5-EDAD9E-FE4B74-390D2D 42282C-6CA19E-84ABAA-DED1B6-6D997A "
    "A7CD2C-BADA5F-CEE891-E1F5C4-50C8C6 B2CBA3-E0DF9F-E7A83E-9A736E-EA525F FC580C-FC6B0A-F8872E-FFA927-FDCA49 "
    "FDFFD9-73185E-36BBA6-0C0D02-8B911A 9F0A28-D55C2B-F6E7D3-89A46F-55203C 8A8780-E6E5C4-D6D1AF-E47267-D7D8C5 "
    "418E8E-5A4E3C-C4D428-D8E472-E9EBBF A69A90-4A403D-FFF1C1-FACF7D-EA804C FAF6D0-C7D8AB-909A92-744F78-30091E "
    "AADEAD-BBDEAD-CCDEAD-DDDEAD-EEDEAD F0371A-000000-F7E6A6-3E6B48-B5B479 A7321C-FFDC68-CC982A-928941-352504 "
    "FA2E59-FF703F-F7BC05-ECF6BB-76BCAD F1E8B4-B2BB91-D7BF5E-D16344-83555E AFC7B9-FFE1C9-FAC7B4-FCA89D-998B82 "
    "F6C7B7-F7A398-FA7F77-B42529-000000 C9D1D3-F7F7F7-9DD3DF-3B3737-991818 000000-001F36-1C5560-79AE92-FBFFCD "
    "E0DC8B-F6AA3D-ED4C57-574435-6CC4B9 42393B-75C9A3-BAC99A-FFC897-F7EFA2 F4F4F4-9BA657-F0E5C9-A68C69-594433 "
    "F2CC67-F38264-F40034-5F051F-75BAA8 FBFEE5-C91842-98173D-25232D-A8E7CA DBD9B7-C1C9C8-A5B5AB-949A8E-615566 "
    "F3E6BC-F1C972-F5886B-72AE95-5A3226 674F23-E48B69-E1B365-E5DB84-FFEEAC FF0092-FFCA1B-B6FF00-228DFF-BA01FF "
    "D9D4A8-D15C57-CC3747-5C374B-4A5F67 998496-F7E0AE-FA748F-2D2C26-C3B457 FA8CB1-FDC5C9-FFFEE1-CFB699-9E6D4E "
    "84C1B1-AD849A-D64783-FD135A-40202A 00CCBE-09A6A3-9DBFAF-EDEBC9-FCF9D8 020304-541F14-938172-CC9E61-626266 "
    "71DBD2-EEFFDB-ADE4B5-D0EAA3-FFF18C B88000-D56F00-F15500-FF2654-FF0C71 BF2A23-A6AD3C-F0CE4E-CF872E-8A211D "
    "FFC870-F7F7C6-C8E3C5-9CAD9A-755858 002C2B-FF3D00-FFBC11-0A837F-076461 244242-51BD9C-A3E3B1-FFE8B3-FF2121 "
    "4EB3DE-8DE0A6-FCF09F-F27C7C-DE528C 001848-301860-483078-604878-906090 1F0310-442433-A3D95B-AAE3AB-F6F0BC "
    "B31237-F03813-FF8826-FFB914-2C9FA3 FFFDC0-B9D7A1-FEAD26-CA221F-590F0C 4C3D31-F18273-F2BD76-F4F5DE-C4CEB0 "
    "84BFC3-FFF5D6-FFB870-D96153-000511 E2DF9A-EBE54D-757449-4B490B-FF0051 B2B39F-C8C9B5-DEDFC5-F5F7BD-3D423C "
    "2F2BAD-AD2BAD-E42692-F71568-F7DB15 651366-A71A5B-E7204E-F76E2A-F0C505 241811-D4A979-E3C88F-C2C995-A8BD95 "
    "2197A3-F71E6C-F07868-EBB970-E7D3B0 85A29E-FFEBBF-F0D442-F59330-B22148 15212A-99C9BD-D7B89C-FEAB8D-F4C9A3 "
    "FE6C2B-D43B2D-9F102C-340016-020001 F88F89-EEC276-FBF6D0-79C3AA-1F0E1A FFFFFF-A1C1BE-59554E-F3F4E5-E2E3D9 "
    "CCDED2-FFFBD4-F5DDBB-E3B8B2-A18093 79A687-718063-67594D-4F2B38-1D1016 45AAB8-E1D772-FAF4B1-394240-F06B50 "
    "E6E1CD-C6D8C0-D6B3B1-F97992-231B42 69D0B3-9BDAB3-B4DFB3-CDE4B3-D9CF85 332C26-DB1414-E8591C-7FB8B0-C5E65C "
    "75372D-928854-96A782-D4CE9E-D8523D D1B68D-87555C-492D49-51445F-5A5C75 8E407A-FE6962-F9BA84-EEE097-FFFFE5 "
    "FFE4AA-FCA699-E2869B-C9729F-583B7E 9E1E4C-FF1168-25020F-8F8F8F-ECECEC 272D4D-B83564-FF6A5A-FFB350-83B8AA "
    "B5F4BC-FFF19E-FFDC8A-FFBA6B-FF6543 539FA2-72B1A4-ABCCB1-C4DBB4-D4E2B6 80D3BB-BAFDC2-E5F3BA-5C493D-3A352F "
    "5ADB94-0BA18C-368986-8A034D-2E0331 101942-80043A-F60C49-F09580-FDF2B4 C9B849-C96823-BE3100-6F0B00-241714 "
    "FF4746-E8DA5E-92B55F-487D76-4B4452 A8BCBD-FCDCB3-F88D87-D65981-823772 002E34-004443-00755C-00C16C-90FF17 "
    "1F0A1D-334F53-45936C-9ACC77-E5EAD4 444444-FCF7D1-A9A17A-B52C00-8C0005 0FC3E8-0194BE-E2D397-F07E13-481800 "
    "D8D8D8-E2D9D8-ECDAD8-F5DBD8-FFDCD8 4B538B-15191D-F7A21B-E45635-D60257 C4DDD6-D4DDD6-E4DDD6-E4E3CD-ECECDD "
    "4D4A4B-F60069-FF41A1-FF90AB-FFCCD1 899AA1-BDA2A2-FBBE9A-FAD889-FAF5C8 000000-FF8830-D1B8A0-AECED2-CBDCDF "
    "36173D-FF4845-FF745F-FFC55F-FFEC5E F8F8EC-AEDD2B-066699-0A5483-02416D 184848-006060-007878-A8C030-F0F0D8 "
    "706767-E87474-E6A37A-D9C777-C0DBAB DACDBD-F2B8A0-EF97A3-DF5C7E-D4486F 170132-361542-573E54-85AE72-BCE1AB "
    "E9DFCC-F3A36B-CD5B51-554865-352630 DB5643-1C0F0E-70AA87-9FB38F-C5BD99 C8D197-D89845-C54B2C-473430-11BAAC "
    "AAB69B-9E906E-9684A3-8870FF-000000 000706-00272D-134647-0C7E7E-BFAC8B F1ECDF-D4C9AD-C7BA99-000000-F58723 "
    "565175-538A95-67B79E-FFB727-E4491C FCFDEB-E3CEBD-C1A2A0-725B75-322030 D7E8D5-E6F0AF-E8ED76-FFCD57-4A3A47 "
    "288D85-B9D9B4-D18E8F-B05574-F0A991 260729-2A2344-495168-CCBD9E-D8CCB2 AEF055-E0FFC3-25E4BC-3F8978-514442 "
    "AFFBFF-D2FDFE-FEFAC2-FEBF97-FE6960 F7F799-E0D124-F0823F-BD374C-443A37 DBDA97-EFAE54-EF6771-4B1D37-977E77 "
    "C8CE13-F8F5C1-349E97-2C0D1A-DE1A72 B9113F-A8636E-97B59D-CFCCA8-FFE3B3 ED7B83-EC8A90-EBA2A4-E6D1CA-EEE9C7 "
    "002930-FFFFFF-F8F0AF-AC4A00-000000 913F33-FF705F-FFAA67-FFDFAB-9FB9C2 EDECCF-F1C694-DC6378-207178-101652 "
    "FEE9A6-FEC0AB-FA5894-660860-9380B7 D3C8B4-D4F1DB-EECAB1-FE6C63-240910 EDD58F-C2BF92-66AC92-686077-641F5E "
    "E04891-E1B7ED-F5E1E2-D1E389-B9DE51 43777A-442432-C02948-D95B45-ECD079 4180AB-FFFFFF-8AB3CF-BDD1DE-E4EBF0 "
    "F9D423-EDE574-E1F5C4-ADD6BC-79B7B4 F4F8E6-F2E9E6-4A3D3D-FF6161-D8DEC3 F9F6EC-88A1A8-502940-790614-0D0C0C "
    "FFAB03-FC7F03-FC3903-D1024E-A6026C 50232E-F77C3E-FABA66-FCE185-A2CCA5 F9EBF2-F3E2E8-FCD7DA-F58F9A-3C363B "
    "FFFFFF-A1AC88-757575-464D70-000000 736558-FD65A0-FEF5C6-AAF2E4-31D5DE F7F6E4-E2D5C1-5F3711-F6F6E2-D4C098 "
    "95DE90-CEF781-F7C081-FF7857-6B6B6B F2502C-CAD17A-FCF59B-91C494-C42311 B2D9F7-487AA1-3D3C3B-7C8071-DDE3CA "
    "F7DECE-EED7C5-CCCCBB-9EC4BB-2D2E2C E3BA6A-BFA374-6D756A-4D686F-364461 686466-839CB5-96D7EB-B1E1E9-F2E4F9 "
    "F7F1E1-FFDBD7-FFB2C1-CE7095-855E6E 2E1E45-612A52-BA3259-FF695C-CCBCA1 8DC9B5-F6F4C2-FFC391-FF695C-8C315D "
    "0DB2AC-F5DD7E-FC8D4D-FC694D-FABA32 FFFAB3-A2E5D2-63B397-9DAB34-2C2321 EBF2F2-D0F2E7-BCEBDF-ADE0DB-D9DBDB "
    "E4E6C3-88BAA3-BA1E4A-63203D-361F2D 204B5E-426B65-BAAB6A-FBEA80-FDFAC7 DADAD8-FE6196-FF2C69-1EA49D-CBE65B "
    "910142-6C043C-210123-FEF7D5-0EC0C1 AB505E-D9A071-CFC88F-A5B090-607873 43204A-7F1E47-422343-C22047-EA284B "
    "482C21-A73E2B-D07E0E-E9DEB0-2F615E 042608-2A5C0B-808F12-FAEDD9-EA2A15 FF275E-E6BC56-7F440A-6A9277-F8D9BD "
    "3F324D-93C2B1-FFEACC-FF995E-DE1D6A FFC2CE-80B3FF-FD6E8A-A2122F-693726 F3D915-E9E4BB-BFD4B7-A89907-1A1C27 "
    "9C8680-EB5E7F-F98F6F-DBBF6B-C8EB6A 917F6E-EFBC98-EFD2BE-EFE1D1-D9DDCD C72546-66424C-768A4F-B3C262-D5CA98 "
    "E6E8E3-D7DACF-BEC3BC-8F9A9C-65727A 2F3559-9A5071-E394A7-F1BBBB-E6D8CB 63594D-B18272-C2B291-D6E4C3-EAE3D1 "
    "E8DE92-810E0B-FEBEA3-FCE5B1-F6F5DA F8F69F-BAB986-7C7B6C-3E3E53-000039 C3DFD7-C8DFD2-CDDFCD-D2DFC8-D7DFC3 "
    "172C3C-274862-995052-D96831-E6B33D 678D6C-FC7D23-FA3C08-BD0A41-772A53 DAE2CB-96C3A6-6CB6A5-221D34-90425C "
    "8C0E48-80AB99-E8DBAD-B39E58-99822D DBF73B-C0CC39-EB0258-A6033F-2B2628 F1EBEB-EEE8E8-CACACA-24C0EB-5CCEEE "
    "454545-743455-A22365-D11174-FF0084 796C86-74AA9B-91C68D-ECE488-F6F5CD 7375A5-21A3A3-13C8B5-6CF3D5-2B364A "
    "EFAC41-DE8531-B32900-6C1305-330A04 FFFBF0-968F4B-7A6248-AB9597-030506 31827C-95C68F-F7E9AA-FC8A80-FD4E6D "
    "615050-776A6A-AD9A6F-F5F1E8-FCFCFC F26B7A-F0F2DC-D9EB52-8AC7DE-87796F B877A8-B8008A-FF3366-FFCC33-CCFF33 "
    "B9340B-CEA45C-C5BE8B-498379-3F261C F4E196-A6BF91-5F9982-78576B-400428 72BCA5-F4DDB4-F1AE2B-BC0B27-4A2512 "
    "DDCAA2-AEBEA3-B97479-D83957-4E5C69 141827-62455B-736681-C1D9D0-FFFAE3 2B9EB3-85CC9C-BCD9A0-EDF79E-FAFAD7 "
    "CFB698-FF5D57-DD0B64-6F0550-401C2A A8C078-A89048-A84818-61290E-330C0C 171133-581E44-C5485A-D4BE99-E0FFCC "
    "EBE5B2-F6F3C2-F7C69F-F89B7E-B5A28B FF0F35-F86254-FEA189-F3D5A5-BAB997 20130A-142026-123142-3B657A-E9F0C9 "
    "BDBF90-35352B-E7E9C4-EC6C2B-FEAE4B EECCBB-F1731F-E03E36-BD0D59-730662 FFCFAD-FFE4B8-E6D1B1-B8AA95-5E5A54 "
    "FF9934-FFC018-F8FEF4-CDE54E-B3C631 D1DBC8-B8C2A0-C97C7A-DA3754-1F1106 BDA0A2-FFE6DB-D1EAEE-CBC8B5-EFB0A9 "
    "4D433D-525C5A-56877D-8CCC81-BADE57 262525-525252-E6DDBC-822626-690202 9D9F89-84AF97-8BC59B-B2DE93-CCEE8D "
    "52423C-AD5C70-D3AD98-EDD4BE-B9C3C4 353437-53576B-7A7B7C-A39B7E-E2C99F A22C27-4F2621-9F8241-EBD592-929867 "
    "839074-939E78-A8A878-061013-CDCD76 EB9D8D-93865A-A8BB9A-C5CBA6-EFD8A9 6A3D5A-66666E-6D8D76-B0C65A-EBF74F "
    "FF9966-D99973-B39980-8C998C-669999 D1DAB9-92BEA5-6F646C-671045-31233E F9DED3-FDD1B6-FAB4B6-C7B6BE-89ABB4 "
    "4B4B55-F4324A-FF516C-FB9C5A-FCC755 820081-FE59C2-FE40B9-FE1CAC-390039 000000-ED0B65-B2A700-FCAE11-770493 "
    "941F1F-CE6B5D-FFEFB9-7B9971-34502B 482344-2B5166-429867-FAB243-E02130 031C30-5A3546-B5485F-FC6747-FA8D3B "
    "A9B79E-E8DDBD-DBA887-C25848-9D1D36 666666-ABDB25-999999-FFFFFF-CCCCCC 27081D-47232C-66997B-A4CA8B-D2E7AA "
    "8FC9B9-D8D9C0-D18E8F-AB5C72-91334F 8BA6AC-D7D7B8-E5E6C9-F8F8EC-BDCDD0 FFE7BF-FFC978-C9C987-D1A664-C27B57 "
    "0C0636-095169-059B9A-53BA83-9FD86B F3DCB2-FACB97-F59982-ED616F-F2116C FF3366-E64066-CC4D66-B35966-996666 "
    "FDF4B0-A4DCB9-5BCEBF-32B9BE-2E97B7 302727-BA2D2D-F2511B-F2861B-C7C730 FDBF5C-F69A0B-D43A00-9B0800-1D2440 "
    "DFD0AF-E8ACAC-A45785-85586C-A1C0A1 F3214E-CF023B-000000-F4A854-FFF8BC EC4B59-9A2848-130716-FC8C77-F8DFBD "
    "1F0B0C-E7FCCF-D6C396-B3544F-300511 6E9167-FFDD8C-FF8030-CC4E00-700808 332E1D-5AC7AA-9ADCB9-FAFCD3-EFEBA9 "
    "ADEADA-BDEADB-CDEADC-DDEADD-EDEADE FFAD08-EDD75A-73B06F-0C8F8F-405059 295264-FAD9A6-BD2F28-89373D-142433 "
    "331436-7A1745-CB4F57-EB9961-FCF4B6 FEF0A5-F8D28B-E3B18B-A78D9E-74819D F7EAD9-E1D2A9-88B499-619885-67594E "
    "210518-3D1C33-5E4B55-7C917F-93BD9A ECF8D4-E0DEAB-CB8E5F-85685A-0D0502 A2C7BB-DDE29F-AC8D49-AC0D0D-320606 "
    "FCE7D2-E0DBBD-C0CEAA-FD8086-EB5874 FF667C-FBBAA4-F9E5C0-2C171C-B6D0A0 FCF3E3-ED4C87-63526E-6CBAA4-F2AD5E "
    "A8AB84-000000-C6C99D-0C0D05-E7EBB0 940533-C0012A-F5061D-FF8800-FFB300 D45E80-C6838C-CFBF9E-F7DEA8-F6BE5F "
    "D6D578-B1BF63-9DAD42-258A60-0A3740 A6988A-88A19F-6AABB5-4BB4CA-1EC3EA 470D3B-7E2F56-C0576F-E48679-FEBD84 "
    "99CCCC-A8BDC2-B8AEB8-C79EAD-D78FA3 D1F7BA-DBDEA6-D1BD95-8C686B-391B4A 3F264D-5D2747-9F3647-DB4648-FB9553 "
    "FFFFFF-FF97CA-FF348E-BE0049-770021 E1E6E3-BFD6C7-C7BD93-FF7876-574B45 ABECE4-C4D004-FF9F15-FB7991-926D40 "
    "1C0B2B-301C41-413B6B-5C65C0-6F95FF 0CCABA-E3F5B7-E6AE00-D46700-9E3F00 B7AEA5-F77014-E33C08-433D3D-221D21 "
    "FB6F24-8CA315-5191C1-1E6495-0A4B75 2C2B4B-A75293-9C7A9D-9DDACB-F8DCB4 DE4C45-D9764D-CC9E8A-C1C5C7-EBDFC6 "
    "D24D6C-AD8484-D9D5BB-C1858F-B05574 060212-FE5412-FC1A1A-795C06-4F504F D9D9DB-B7AE8F-978F84-4A362F-121210 "
    "E9D7A9-D2D09F-D5A57F-B56A65-4B3132 FF7A24-FF6D54-F76D75-E8728F-C97BA5 7F135F-A0667A-C2B895-C4CAB0-C7DCCA "
    "5D917D-FFF9DE-CDD071-B81C48-632739 FFE6BD-FFCC7A-E68A6C-8A2F62-260016 FCD8AF-FEC49B-FE9B91-FD6084-045071 "
    "F4FCE2-D3EBC7-AABFAA-BF9692-FC0284 3C515D-3D6868-40957F-A7C686-FCEE8C D46419-B34212-341405-166665-83870E "
    "F19601-F21F26-251819-EBC83A-73B295 27191C-2D3839-114D4D-6E9987-E0E4CE C3B68C-6E5B54-B94866-AFB7A0-F4EED4 "
    "F6EDDC-E3E5D7-BDD6D2-A5C8CA-586875 88D1CA-DED6C9-E68A2E-C90A00-452B34 EDF3C5-F2CC49-B7BE5F-24B399-2D1C28 "
    "200E38-6A0E47-B50D57-FF0D66-DEC790 EBEBAB-78BD91-4D8F81-9B4B54-F22B56 EFECE2-81D7CD-FF0048-B13756-5B1023 "
    "95AA61-121310-F6F8EE-D6E68A-899752 0D0210-4D3147-866A80-C9B7C7-FFFBFF FFFFF7-E9FCCF-D8FCB3-B1FCB3-89FCB3 "
    "1A2B2B-332222-4D1A1A-661111-800909 F7F0BA-E0DBA4-A9CBA6-7EBEA3-53A08E FCF9CE-C4E0A6-DEA37A-BD3737-D54C4A "
    "F8DB7E-EC6349-CE2340-6F1B2C-310A26 689195-050000-AB8288-CEA4A6-FFCDC5 B6D9C3-C6A9AC-D48299-E64E81-FD0A60 "
    "551BB3-268FBE-2CB8B2-3DDB8F-A9F04D 7E949E-AEC2AB-EBCEA0-FC7765-FF335F FCF6D2-FCF6D2-FBE2B9-C6C39A-281F20 "
    "F5C8BF-E0D2C5-CAD9CA-A7E3C1-495453 8D1042-A25D47-A08447-97AA66-B8B884 F9F9E7-505045-161613-C0A1AE-C1E0E0 "
    "CAD5AD-F9DF94-F6A570-E77A77-54343F 73C5AA-C6C085-F9A177-F76157-4C1B05 CF3A69-8F4254-7CAA96-B6C474-D4D489 "
    "F5EA95-FC8E5B-FC5956-C93E4F-3D1734 16C1C8-49CCCC-7CD7CF-AEE1D3-E1ECD6 807070-9A8FC8-8DBDEB-A5E6C8-D9F5B5 "
    "1F2F3A-98092B-DF931B-E0DAA3-9FB982 020202-493D3F-BDB495-F8F2CE-D8D989 D8F5D1-9DDBCA-92B395-726C81-565164 "
    "0F132E-19274E-536D88-B49B85-EAC195 E85A50-FEFFD6-5BB7B6-010002-FDF37A 939473-4F784E-2D5E4C-13444D-252326 "
    "BFE4CD-DDB37D-FA8331-FB4848-FD0A60 F0F0D8-D8D8C0-7A8370-DF8615-F84600 EF4335-F68B36-F2CD4F-CAE081-88EED0 "
    "04394E-00875E-A7CC15-F5CC17-F56217 5A3938-847B6D-A3AB98-D2D5AF-DFA49B 75727A-997F87-B88C87-D39679-F3A76D "
    "B68810-301406-7F9473-D3C795-C02C20 423431-F70B17-050000-9A8C29-E7CBA4 F6B149-F8572D-DF2A33-A22543-6B312D "
    "404467-5C627A-A3B6A2-B2CCAF-FFFAAC 4A3333-E1473F-9A9088-80B0AB-DBD1B3 9E9E9E-5ECDE0-00FFF2-C4FFC9-E0E0E0 "
    "2F1335-620E5D-9D007A-CE3762-FF6E49 FF8591-EFAAA3-8CAAA2-5A9B95-44878F 524E4E-FF2B73-FF5A6A-FF9563-FFCD37 "
    "0F7D7E-76B5A0-FFFDD1-FF7575-D33649 3E3742-825E65-CC8383-EBC4A9-E6E0C5 EEC77A-E77155-C71755-7B3336-5B9B9A "
    "D0DCCB-D7C7BE-B3C5BA-88C3B5-6D6168 F7F4E8-DAF3EA-85E6C0-6BB39B-0B0B0D 541E35-DF5D2E-FFB43E-A4C972-6BB38E "
    "C39738-FFFF96-7F4311-5E4318-361F00 D94052-EE7E4C-EAD56C-94C5A5-898B75 741952-FE3174-F1C15D-94BB68-09A3AD "
    "FFFFFF-000000-FF006F-FFB300-FFF538 516D7D-2A728E-9D870C-F93F03-F9EEE2 220114-811628-BD3038-FF7E57-F8B068 "
    "33242B-E30842-FC4630-FF9317-C4FF0D F1FFD5-D6E6B7-A35481-B8136F-EA0063 58534C-F1D3AB-DBCE79-F95842-0EAEAB "
    "FB545C-99662D-B7E1A1-CDEDA1-FDF5A4 FFEEC2-FE9E8E-F80174-C4037A-322C8E FE9600-FFC501-FFEE4A-77477E-03001C "
    "CB6F84-291D21-5D544D-CFCCBB-E1DACA FF8D7B-C88984-947280-D6B58C-DCD392 22806B-A89F1D-FACB4B-FCAF14-ED7615 "
    "E0DCB8-C4BC16-918F61-C21F40-302C25 79ABA2-B4B943-B7833A-A04B26-301E1A 3B3E37-E19563-9FB39B-D39088-F0DDB5 "
    "CBDAD5-89A7B1-566981-3A415A-34344E 281B24-D02941-F57E67-D9C9A5-8CAB94 EBE7A7-A7EBC9-78B395-917C67-5E5953 "
    "582770-773D94-943D8A-C22760-E81764 B19676-766862-92BF9F-E3D49C-F9F0B7 FEF1E0-F6E6CE-3B2E2A-3F0632-A47F1A "
    "670D0F-F01945-F36444-FFCE6F-FFE3C9 555231-9C8C51-BCAC71-E9DB9C-79927D D3DBD9-A4BDBC-FFDABF-FFBF91-FF9A52 "
    "D2D2D2-58AFB8-269199-EC225E-020305 F5D393-F39772-EB6765-261329-1A0B2A AF0745-FA4069-FE9C6B-FCDA90-C8B080 "
    "FE958F-F3D7C2-8BB6A3-17A7A8-122F51 2A1E1E-503850-AA6581-F99FA9-FFC5C1 281916-E86786-F4A1B5-FFD2CB-96B5AD "
    "E4F3D8-AFCACC-FFA02E-E80560-331D4A FFF4CE-D0DEB8-FFA492-FF7F81-FF5C71 8E3F65-73738D-72A5AE-98E9D0-D8FFCC "
    "D2FAE2-E6F8B1-F6D5AD-F6B794-E59DA0 AD2003-E0E6AE-BDD3B6-836868-5F0609 942222-BD3737-D4CDAD-98C3A1-25857D "
    "3D2304-7F6000-DEB069-C41026-3D0604 001F21-029B99-EBE7B7-DE4F15-ECC039 FB6A3D-FBE5AC-361D20-A2BC97-F7CD67 "
    "81749C-4D3E6B-8DAEC3-C5DFE0-FCFCE2 8E978D-97C4AD-BFEDBE-E6FCD9-CDF2D6 5E3848-666163-A7B381-CAD197-CDE0BF "
    "817A8A-CDBBBB-FCDDC8-FFFEEA-EFCABA 160D18-23145B-09456C-026F6E-1CA39E 907071-7BBDA1-A4D9A3-C6D7A0-FBDCB0 "
    "420B58-FC036C-F1A20B-8D9C09-08807B CC8F60-B7A075-9EB48E-8CC2A0-77D4B6 3A3232-D83018-F07848-FDFCCE-C0D8D8 "
    "CF0638-FA6632-FECD23-0A996F-0A6789 FF4000-FFEFB5-319190-FFC803-260D0D 4ACABB-CBE5C0-FCF9C2-EDC5BD-84407B "
    "C75F77-FEFAB6-77A493-836177-654B49 D1DC5A-E0F7E0-77F2DE-6AC5CB-45444E 400E28-992F4D-F25872-F08E73-E8B787 "
    "6C788E-A6AEC1-CFD5E1-EDEDF2-FCFDFF 96B5A6-FCE1CB-FEBEAC-4E383D-D9434F D6496C-7DB8A2-D6DD90-FFFAD3-7E638C "
    "A2825C-88D3AB-F9FAD2-F5DA7A-FF985E EC6363-EC7963-ECB163-DFD487-BDEBCA 282832-77181E-A92727-C6D6D6-DEE7E7 "
    "1C31A5-101F78-020F59-010937-000524 2F2E30-E84B2C-E6D839-7CD164-2EB8AC BECEC4-688A7C-9D7C5B-E35241-E49183 "
    "CDB27B-DE7C04-E4211B-C00353-5E2025 2A0308-924F1B-E2AC3F-F8EBBE-7BA58D 966C80-96BDA8-BFD4AD-F7D3A3-ECA36C "
    "9AEDB5-AB9A89-A3606D-4F2D4B-291E40 636363-85827E-D1B39F-FFECD1-FFD1B3 4D4D4D-637566-A39C67-D69E60-FF704D "
    "EFD8A4-E8AE96-E49D89-E47F83-A8C99E 281A1A-4E2D28-70454E-AE736F-DDA8B0 F2F2F2-348E91-1C5052-213635-0A0C0D "
    "C9AD9B-FFBDA1-E05576-703951-452A37 E0BE7E-E89D10-DB4B23-382924-136066 40122C-656273-59BAA9-D8F171-FCFFD9 "
    "1A110E-4E051C-F7114B-C4B432-BCB7AB F0DEBB-59A87D-16453F-091C1A-541734 8D9C9D-E00B5B-F5B04B-FCDFBD-45373E "
    "EEAEAA-DAAEAA-C6AEAA-B2AEAA-9EAEAA F67968-F67968-F68C68-F68C68-F6A168 EF7270-EE9F80-F3ECBE-CDAF7B-59291B "
    "2A8B8B-75C58E-BFFF91-DFE9A8-FFD2BF B0DA09-F99400-F00A5E-B80090-544F51 F5E1A4-D9D593-EE7F27-BC162A-302325 "
    "93BA85-BDA372-F49859-FF494B-5E363F EDA08C-876F55-A19153-B1B080-B1CEAF FB7968-F9C593-FAFAD4-B0D1B2-89B2A2 "
    "C0B19E-FFB48F-F68B7B-F6464A-911440 FFFFE5-DFFDA7-6ECF42-31A252-6B456C C92C2C-CF6123-F3C363-F1E9BB-5C483A "
    "FFFFC2-F0FFC2-E0FFC2-D1FFC2-C2FFC2 FFFFFF-5E9188-3E5954-253342-232226 110303-C3062C-FF194B-8FA080-708066 "
    "96958A-76877D-88B8A9-B2CBAE-DBDDB4 FFF7BC-FEE78A-F8A348-E15244-3A7B50 FAF4E0-D2FF1F-FFC300-FF6A00-3B0C2C "
    "2B2318-524835-56704B-5D9E7E-78B3A4 615C5C-E30075-FF4A4A-FFB319-EBE8E8 F46472-F2ECC3-FFF9D8-BED6AB-999175 "
    "3B5274-9C667D-CE938B-E8CC9C-E3E1B1 092B5A-09738A-78A890-9ED1B7-E7D9B4 CDE9CA-CED89D-DFBA74-E8A249-575E55 "
    "2F2C2B-413726-79451D-D7621A-FD8D32 B7B09E-493443-EB6077-F0B49E-F0E2BE D0D167-FFFCFF-E6DDDC-FF0C66-969BA2 "
    "010D23-03223F-038BBB-FCCB6F-E19F41 30182B-F0F1BC-60F0C0-FF360E-191F04 D8C358-6D0839-D0E799-25271E-FBEFF4 "
    "F28A49-F7E3B2-E3967D-57342D-9DBFA4 2F003F-BE0001-FF8006-F3C75F-E9CFAA 504375-39324D-FFE8EF-C22557-ED5887 "
    "BEED80-59D999-31ADA1-51647A-453C5C D8D3AB-B0B19F-784D5F-BA456A-D04969 548C82-D1CE95-FCFADE-D55D63-452D3D "
    "BECB7C-84967E-962C4C-F05D67-FAA191 89666D-D2C29F-E3A868-F76F6D-F2306D 07F9A2-09C184-0A8967-0C5149-0D192B "
    "C3AAA5-D76483-EF9CA4-FFC2BB-F6E5CB C3D297-FFFFFF-C3B199-3A2D19-E8373E F7E6BE-E89A80-A93545-4D4143-485755 "
    "FDF2C5-EFE8B2-C6D1A6-82BFA0-7A6F5D F00065-FA9F43-F9FAD2-262324-B3DBC8 DFCCCC-FFD3D3-FFA4A4-D17878-965959 "
    "A1A6AA-BD928B-DE7571-FF4E44-282634 FDEC6F-F2E9B0-ECDFDB-EDE3FB-FEDFAE 4AEDD7-705647-ED6D4A-FFCA64-3FD97F "
    "352640-92394B-A9767A-D1B4A2-F1F2CE 330708-E84624-E87624-E8A726-E8D826 FB6066-FFEFC1-FDD86E-FFA463-F66B40 "
    "62462A-01FFAC-8FF638-A2FA1B-855D46 F7C097-829D74-DE3C2F-EB5F07-F18809 AAAA91-848478-5E5E5E-383845-12122B "
    "3B0503-F67704-F85313-FEDC57-9ECFBC 140D1A-42142A-FF2E5F-FFD452-FAEECA 7EBEB2-D1F3DB-DA9C3C-BC1953-7D144C "
    "678C99-B8C7CC-FFF1CF-D6C292-B59E67 21203F-FFF1CE-E7BFA5-C5A898-4B3C5D 81657E-3EA3AF-9FD9B3-F0F6B9-FF1D44 "
    "368986-E79A32-F84339-D40F60-005C81 FCF7D7-FEA667-FFE461-C4C776-F4D092 E8608C-71CBC4-FFF9F4-CDD56E-FFBD68 "
    "FF5252-FF7752-FF9A52-FFB752-5E405B D5D8C7-D4D6CE-D3D5D5-D1D3DC-D0D2E3 829B86-96B7A2-A6AA56-B4B969-DFDB9C "
    "050003-496940-93842F-FFA739-FCE07F 382A2A-FF3D3D-FF9D7D-E5EBBC-8DC4B7 3D0A49-5015BD-027FE9-00CAF8-E0DAF7 "
    "EDFFB3-99928E-BFE3C3-DBEDC2-FFF2D4 471754-991D5D-F2445E-F07951-DEC87A F2ECDC-574345-E3DACB-C5FFE5-F5EED4 "
    "D4CDC5-5B88A5-F4F4F2-191013-243A69 A6E094-E8E490-F07360-BF2A7F-5C3D5B 622824-2F0618-412A9C-1B66FF-00CEF5 "
    "10100F-26503C-849112-9D4E0F-840943 FFFEC7-E1F5C4-9DC9AC-919167-FF4E50 DACDAC-F39708-F85741-0E9094-1E1801 "
    "46294A-AD4C6B-E07767-E0AE67-D4E067 FF9B8F-EF7689-9E6A90-766788-71556B 5E0324-692764-7B7893-7FB1A8-94F9BF "
    "2B2C30-35313B-453745-613C4C-FF1457 F8DAC2-F2A297-F4436F-CA1444-142738 92B2A7-6E7B8C-B69198-EFA09B-E7C7B0 "
    "E1EDD1-AAB69B-9E906E-B47941-CF391D E5E6B8-C6D4B8-6CA6A3-856A6A-9C325C E81E4A-0B1D21-078A85-68BAAB-EDD5C5 "
    "6EA49B-D9D0AC-6B8F0B-7D3F60-372B2E 333237-FB8351-FFAD64-E9E2DA-ADD4D3 E4FFD4-EBE7A7-EDC68E-A49E7E-6E8F85 "
    "F2E7D2-F79EB1-AE8FBA-4C5E91-473469 FE495F-FE9D97-FFFEC8-D8FD94-BDED7E 240F03-4B2409-BD7A22-E79022-DF621C "
    "F5F5F5-E9E9E9-006666-008584-CCCCCC FA7785-24211A-D5D87D-B1D4B6-53CBBF 37AB98-80BC96-A6C88C-E1CE8A-37053B "
    "3B331F-ED6362-FF8E65-DCEB5B-58CE74 DB3026-E88A25-F9E14B-EFED89-7ABF66 24434B-FC325B-FA7F4B-BFBC84-63997A "
    "06D9B6-A4F479-D4D323-D13775-9C3C86 260D33-003F69-106B87-157A8C-B3ACA4 D6CE8B-8FD053-02907D-03453D-2C1001 "
    "402B30-FADDB4-F4C790-F2977E-BA6868 F5E3AE-FFF5D6-E1E6D3-B1CCC4-4E5861 3B4344-51615B-BBBD91-F06F6B-F12F5D "
    "85B394-A7BA59-F0F0D8-F0D890-AE2F27 AF162A-95003A-830024-5A0E3D-44021E B9030F-9E0004-70160E-161917-E1E3DB "
    "070705-3E4B51-6F737E-89A09A-C1C0AE E4A691-F7EFD8-C8C8A9-556270-273142 9CD6C8-F1FFCF-F8DF82-FAC055-E57C3A "
    "FBE4AE-DACB8A-897632-392E0E-6BB88A C1DDC7-F5E8C6-BBCD77-DC8051-F4D279 A7848B-B88F93-F5D5C6-F9EFD4-B8CABE "
    "585D5D-E06F72-E7A17A-E4B17D-D1CBC0 4E3150-C7777F-B6DEC1-D6ECDF-FBF6B5 259B9B-6FBCAA-B8D6B0-FEEDBF-FF1964 "
    "E6626F-EFAE78-F5E19C-A2CA8E-66AF91 EFE2BF-F5A489-EF8184-A76378-A8C896 17181F-314D4A-0B8770-A6C288-EBE68D "
    "02FCF3-A9E4CF-CAE0C8-DEDDC4-E8E7D2 801245-F4F4DD-DCDBAF-5D5C49-3D3D34 878286-88B6A3-BDBA9E-E2C18D-E2BB64 "
    "E5E5E5-F1DBDA-FCD0CF-CFBDBF-A2A9AF E7DDD3-C0C2BD-9C9994-29251C-E6AA9F 000000-7890A8-304878-181848-F0A818 "
    "FAB96B-F19474-EA777B-94919A-69A2A8 2EB3A1-4FB37C-79B36B-A2AB5E-BCA95B 72BAB0-F0C69C-D1284F-9E0E30-301A1A "
    "6D165A-A0346E-EC5C8D-FF8C91-FFC4A6 D0DCB3-DABD90-DF7670-F4065E-837D72 F7F3CF-C2E4CB-36CECC-27B1BF-176585 "
    "61D4B0-8EE696-BAF77C-E8FF65-ECEDD5 322F3E-E63C6D-F5B494-EDE7A5-ABDECB C0B698-647E37-300013-6E9A81-D2C8A7 "
    "594747-6743A5-7345D6-2E2E2E-BFAB93 4E031E-5D2D4E-5A4C6E-447390-05A1AD F9EBC4-FFB391-FC2F68-472F5F-08295E "
    "D3C6CC-E2C3C6-EECFC4-F8E6C6-FFFFCC 02031A-021B2B-B10C43-FF0841-EBDFCC 463A2A-5C4B37-DDDD92-57C5C7-00B5B9 "
    "E72313-FFFCF7-67B588-65A675-141325 648285-B4A68E-080D0D-F3DAAA-A3C4C2 3A3132-0F4571-386DBD-009DDD-05D3F8 "
    "010300-314C53-5A7F78-BBDEC6-F7F8FC 66FFFF-8CBFE6-B380CC-D940B3-FF0099 63072C-910F43-A65D53-D59500-F7F7A1 "
    "A69A81-E0D3B8-EB9E6E-EB6E6E-706F6B EDD8BB-E2AA87-FEF7E1-A2D3C7-EF8E7D 070743-169D99-B9CC01-FAE894-AB0768 "
    "EDB886-F1C691-FFE498-F9F9F1-B9A58D 87B091-C4D4AB-E0E0B6-171430-EFF0D5 FF7C70-F2DFB1-B7C9A9-674D69-2E292E "
    "1F0441-FC1068-FCAB10-F9CE07-0CE3E8 2A091C-87758F-85AAB0-A3C3B8-E3EDD2 211C33-2B818C-FFC994-ED2860-990069 "
    "F75E50-EAC761-E8DF9C-91C09E-7D7769 FFF7E5-FECDD0-F8AFB8-F5A3AF-59483E 11091A-2F2F4D-626970-BAB195-E8D18E "
    "68B2F8-506EE5-7037CD-651F71-1D0C20 C9031A-9D1722-4A2723-07A2A6-FFECCB FA3419-F3E1B6-7CBC9A-23998E-1D5E69 "
    "000000-A69682-7E9991-737373-D8770C CC063E-E83535-FD9407-E2D9C2-10898B CBE4EA-EAD1CB-AF9C98-657275-000000 "
    "A9BAAE-E6D0B1-DEB297-C98D7B-8A6662 FB573B-4F393C-8EA88D-9CD0AC-F4EB9E 9D9382-FFC1B2-FFDBC8-FFF6C7-DCD7C2 "
    "A89D87-BAB100-F91659-B31D6A-2E2444 DECBA0-A0AB94-6B9795-594461-6E1538 FEF7D5-ABEE93-2D938E-0B4462-F7A48B "
    "4B1623-75233D-C4594B-F0B96B-FDF57E 00686C-32C2B9-EDECB3-FAD928-FF9915 F3FFD2-BFF1CE-82BDA7-6E837C-2E0527 "
    "E0EEBD-DAE98A-E17572-CE1446-2B0B16 40223C-42988F-B1C592-F1DDBA-FB718A 8FBFB9-649EA7-BDDB88-E0F3B2-EEFAA8 "
    "3B1A01-A5CC7A-DCFFB6-633B1C-DB3C6E 865A19-C4B282-85005B-520647-0E002F 0E0036-4C264B-A04F62-D2A391-E6D7B8 "
    "B9F8F0-B6D3A5-EE9B57-EF2B41-11130E A4F7D4-9AE07D-ADA241-A13866-381C30 320139-331B3B-333E50-5C6E6E-F1DEBD "
    "E5FEC5-C5FEC6-A3FEC7-29FFC9-392A35 E3604D-D1C8A3-ACBA9D-7B5D5E-C6AD71 300D28-70615C-8CA38B-F7EEAA-EDB552 "
    "1F192F-2D6073-65B8A6-B5E8C3-F0F7DA EBE5CE-CED1C0-BAD1C9-8C162A-660022 1A0C12-F70A71-FFDAA6-FFB145-74AB90 "
    "BBAA9A-849B95-90856F-B6554C-D83A31 E4E2AF-FFA590-E5CBB4-FFF1D7-56413E 7E6762-CF5A60-F85A69-F0B593-E3DFBC "
    "484450-466067-459A96-34BAAB-C4C8C5 F2ECB0-EBB667-D65C56-823C3C-1B1C26 FBFFCC-CAF2BE-DDC996-F67975-F13565 "
    "574D4F-FFFFFF-969091-FFE999-FFD952 CAF729-79DD7E-2ECBAA-21B6B6-888DDA FFE3B3-FF9A52-FF5252-C91E5A-3D2922 "
    "99DB49-069E8C-211D19-575048-9E064A E2E2B2-49FECF-370128-E42355-FE7945 F3B578-F78376-DA4C66-8F3C68-3F3557 "
    "EED47F-F2E0A0-D8D8B2-8CB0B0-432332 5C1B35-D43F5D-F2A772-E8D890-E2EDB7 79D6B7-CCD6BD-D7C3AB-F0AFAB-F58696 "
    "CDB28A-F9F4E3-D4DDB1-B1BA8E-7A6448 F1F7CD-D3F7CD-B5F7CD-403A26-81876C C7003F-F90050-F96A00-FAAB00-DAF204 "
    "412973-753979-B1476D-EB9064-BED9C8 8F9044-F8A523-FC8020-CF1500-352F3D 48586F-FFFFC0-D6C496-D62E2E-283D3E "
    "7D677E-4F2C4D-360B41-CCC9AA-FAFDEA F8F8D6-B3C67F-5D7E62-50595C-FA3E3E F4FCB8-DAE681-95A868-452C18-CC7254 "
    "5E5473-19B5A5-EDE89D-FF6933-FF0048 723E4E-B03851-EF3353-F17144-F4B036 F3DDB6-D6BF93-532728-CED0BA-F2EFCE "
    "663333-994D4D-CC6666-E6B280-FFFF99 FEA304-909320-125A44-37192C-220315 52BAA7-718F85-BA5252-FC0F52-FC3D73 "
    "EDAB8B-F5EBB0-DAD061-ACC59D-776C5A F8F4C4-D5E0B5-A5C3A7-6D8B89-47667B C8CFAE-96B397-525574-5C3E62-9B5F7B "
    "E4B302-158FA2-DE4F3A-722731-BD1B43 0B110D-2C4D56-C3AA72-DC7612-BD3200 52493A-7C8569-A4AB80-E8E0AE-DE733E "
    "665C52-74B3A7-A3CCAF-E6E1CF-CC5B14 53AC59-3B8952-0F684B-03484C-1C232E 111113-D18681-ACBFB7-F6EBDD-8E6D86 "
    "745E50-FF948B-FDAF8A-FCD487-F79585 090F13-171F25-752E2B-C90A02-F2EAB7 D3B390-B8A38B-A78B83-C76B79-F1416B "
    "210210-EE2853-2B0215-8F2F45-D24D6C CEEBD1-B6DEB9-B1CCB4-AEBFAF-A6ADA7 545454-7B8A84-8CBFAF-EDE7D5-B7CC18 "
    "E6546B-DA8F72-FFE792-C9DAA4-8ACBB5 FFFFEA-A795A5-7A959E-424E5E-3B2B46 ADDFD3-EAE3D0-DBC4B6-FFA5AA-EFD5C4 "
    "C5F7F0-A9C2C9-8E8CA3-72577C-562155 394736-696B46-B99555-A8462D-5C584C 5A372C-8B8B70-98C7B0-F0F0D8-C94B0C "
    "FF548F-9061C2-BE80FF-63D3FF-02779E 9ED99E-F0DDA6-EB6427-EB214E-1A1623 000000-1693A5-D8D8C0-F0F0D8-FFFFFF "
    "383939-149C68-38C958-AEE637-FFFEDB FFDEB3-73BC91-342220-FC370C-FF8716 CCE4D1-D2E1A7-D8DE7D-DEDB53-E4D829 "
    "3B234A-523961-BAAFC4-C3BBC9-D4C7BF 4D4250-B66E6F-CF8884-E6A972-F6D169 F0C0A8-F0D8A8-A8C090-789090-787878 "
    "5F545C-EB7072-F5BA90-F5E2B8-A2CAA5 CCCC66-A6BF73-80B380-59A68C-339999 FDEFB0-E7A8B1-B998B3-77779D-4771A3 "
    "473334-B3C8A7-FFEBB9-E3536C-DA1A29 DAE5AB-E9A385-FA154B-87313F-604E48 E6E6E6-AAE6D9-C8CBC1-E6B0AA-A1A1A1 "
    "3B3F49-FDFAEB-FAEDDF-F3C6B9-F7A29E F23E02-FEF5C8-00988D-2C6B74-013750 332D27-8A0015-E30224-85725F-FAE1C0 "
    "BFE0C0-160921-F06E75-F2AF60-D0D26F EDDBC4-A3C9A7-FFB353-FF6E4A-5C5259 FBB498-F8C681-BEC47E-9BB78F-98908D "
    "CB7CA2-ED9DA1-C9E5AF-DCEEB1-FEF9F6 C95C7A-DE9153-D6D644-DCEBAF-14888B F2D786-FF9784-C09491-A4C09A-D4D9A1 "
    "F2EABC-54736E-194756-080000-FF3B58 AE0C3E-AFCCA8-F5EEC3-C7B299-33211C 000000-8F1414-E50E0E-F3450F-FCAC03 "
    "A88914-91A566-BED084-E9E199-FAEDCA 37193B-E75A7A-F59275-F5C273-AEB395 BAD3C6-F9D9AC-FCA483-F18886-7B7066 "
    "E8D7A9-8EAA94-6B666D-6C3751-52223C F0F0F0-D8D8D8-C0C0A8-604848-484848 F05C54-A17457-5C735E-3D615B-434247 "
    "FF1D44-FBEBAF-74BF9D-56A292-1C8080 FCBF6B-A9AD94-42302E-F6DAAB-DABD7B FF8482-FFB294-F8D8A5-91BE95-635A49 "
    "484848-006465-0F928C-00C9D2-BEEE3B 680A1D-3F1719-FCEF9C-E8B666-BA2339 413249-CCC591-E2B24C-EB783F-FF426A "
    "880606-D53D0C-FF8207-231D1E-FCFCFC C5B89F-FEFFD4-9E2D4A-450B1E-21000F F7FD91-D09E1E-FA7A32-F42A55-261323 "
    "5B1D99-0074B4-00B34C-FFD41F-FC6E3D 079EA6-1E0C42-F0077B-F5BE58-E3E0B3 FCBF6B-E58634-657A38-AFAB50-A9CCB9 "
    "CEE1D8-F6EEE0-FDA664-F04842-83563F E0DA96-BADDA3-94E0B0-A6B5AE-B88BAD 2B2823-8FA691-D4CEAA-F9FADC-CC3917 "
    "C0D88C-F7A472-F07877-FA2A3A-0A5C5A 343635-D90057-E88700-77B8A6-FFE2BA 3E3433-F07F83-B29A78-9EAF83-75A480 "
    "FFBD87-FFD791-F7E8A6-D9E8AE-BFE3C0 C3E6D4-F4F0E5-E0C4AE-E1918E-E15E6E BD2A33-D6AA26-93A31C-408156-30374F "
    "243757-3A5F6F-DAD5B7-C2B79B-665E52 E1C78C-EDA011-DB6516-7A6949-ADAD8E EB445B-F5938B-F0CDAB-F1E7C5-B6D4BB "
    "D0CF75-F8764E-DA2644-90044A-440A2A 185B63-C0261C-BA460D-C59538-404040 40FFDC-00A9D4-1C3166-240047-1C0021 "
    "5E1F28-8A2F2E-AE5543-F7BB75-83764C F1D989-3E3932-0FBAB7-000C0C-E2E3A9 E46D29-BA4C57-4E3A3B-A59571-D0BC87 "
    "EB7F7F-EB9A7F-EBB57F-EBD07F-EBEB7F E2D9DB-F2E5F9-D9E1DF-FF8A84-FE6763 F3D597-B6D89C-92CCB6-F87887-9E6B7C "
    "E0D1ED-F0B9CF-E63C80-C70452-4B004C E84D5B-EAE2CF-B4CCB9-26979F-3B3B3B 13141A-A90448-FB3640-FDA543-17C69B "
    "5A5239-190A12-B3C9C1-CEC7B6-EEE9C7 0D0F36-294380-69D2CD-B9F1D6-F1F6CE E4E6C9-E6DAC6-D6C3B9-C2B48A-B37883 "
    "C9B8A8-F8AF8C-A24D52-5A3044-391D34 58706D-4B5757-7C8A6E-B0B087-E3E3D1 FAEFC2-A4AC9D-A27879-A4626C-F05D77 "
    "E6AC84-AD9978-619177-161618-594C2A 855F30-9EC89A-EABA68-FF5248-F6FFB3 5C4152-B4585D-D97F76-F7D0A9-A1C0AE "
    "BF9F88-E8C8A1-FCE4BE-F6A68D-F96153 A8AB9B-172A38-EC4B5D-F48773-E0C590"
)
WADA_COLOURS = (
    "F9C1CE F8B6BA E0B3B6 D1B0A7 B59392 F58E84 F6917E F48067 F37F94 F27291 D46D7A E2625E DA525D BB7125 C56127 "
    "EB5324 E31F26 DD4027 C55347 AE5224 AB544D CB2F43 CC1236 C53C69 B73F74 B71F57 A94151 A84222 A62C37 AB2439 "
    "A72144 7C4226 793327 82241F 7D133A 802626 642D5E 6D4145 F5ECC2 FFEFAE FBE6A0 EBD3A2 FDD4BD FCC79B EEB480 "
    "FDC57E FDBF68 F3A257 EEA78C D8A37B C5A56E C59F6B C1C494 C2AE93 FFF200 F8ED43 FFDD00 CAB356 D6B43E E2B540 "
    "FCB315 F99D1B F68C50 F37420 F15A30 D96629 C27544 C16B27 C19F2C BC892B B2B73E B09F36 96874D 8B835B 848061 "
    "84875E 837E31 986F2D A36752 6B7140 806E4B 635A3A 71502F 644B1E 762C19 653514 4B3317 B5DECC B4CDC2 B7C2A9 "
    "AFD472 C7D14F 87C540 A6A159 709390 6D7E77 8FA071 719470 648F7B 00B49B 00978D 00908A 489B6E 009465 819238 "
    "1A7444 437742 555832 42533E 253122 BCE4E5 A7D4E4 A5C8D1 97ACC8 96D1AA 78CDD0 62C6BF 0093A5 00939B 099197 "
    "5A82B3 006EB8 007190 005B8D 547076 004F46 1C4286 40456A 064F6E 12354E 1E0E3F 051230 112F2C B5B1D8 C0A9B3 "
    "CA92A8 B984AF BF5892 9A72AA A36AA5 80719E 66629C 6450A1 84565B 70727C 8C4C62 704357 7A4456 713B4C 4F4086 "
    "59256A 501345 4E1D4C FFFFFF B6BFC1 A2B0AD A1A39A 34454C 111314"
)
# one entry per combination of the book, as indices into WADA_COLOURS
WADA_COMBOS = (
    "65-117 61-129 13-39 50-150 106-128 7-131 63-88 66-133 36-140 66-73 41-155 50-119 13-145 9-40 100-133 33-111 "
    "12-99 3-152 85-92 115-135 7-99 54-126 45-138 83-145 18-110 47-82 1-157 84-131 75-113 29-155 17-39 49-92 "
    "13-157 8-154 4-28 68-87 27-150 105-126 22-123 14-70 73-115 59-149 1-139 101-120 42-55 63-158 18-134 24-123 "
    "111-121 41-152 28-121 38-158 61-152 100-112 10-153 134-149 147-157 32-99 8-71 39-129 91-151 54-158 37-117 "
    "139-141 68-115 58-79 120-129 4-54 156-158 13-107 29-49 38-111 82-96 87-119 111-127 39-156 12-128 44-116 "
    "84-119 38-138 47-156 32-152 52-127 42-132 14-122 13-99 1-70 42-121 61-127 8-139 37-67 5-100 71-112 41-125 "
    "32-130 59-76 1-18 84-127 39-117 72-140 2-126 41-67 66-152 28-38 2-97 122-130 56-74 8-27 39-108 31-86 39-90 "
    "7-158 42-86 60-122 40-64 2-142 22-158 59-86 112-129 2-29 31-49-107 22-46-100 5-55-147 35-59-93 3-117-127 "
    "41-59-126 45-98-141 1-116-138 56-69-113 13-28-149 13-65-118 38-47-71 33-71-99 8-138-150 38-106-113 "
    "21-103-150 18-45-98 47-55-116 113-131-154 47-122-157 63-90-129 26-68-113 121-136-156 24-63-158 31-70-130 "
    "69-81-105 9-33-87 58-60-117 58-63-132 42-70-88 38-61-128 18-32-112 8-60-70 22-54-121 15-100-131 58-114-149 "
    "34-58-120 55-66-92 69-115-133 68-82-124 31-44-123 10-96-136 56-87-122 17-60-149 2-9-37 7-40-132 53-111-128 "
    "55-128-145 1-39-156 24-60-150 35-61-88 66-122-150 55-84-87 1-134-147 44-52-142 0-42-115 35-72-133 41-112-119 "
    "17-47-126 45-138-154 28-149-151 13-86-131 144-145-150 9-41-74 4-18-39 32-49-121 123-134-139 96-113-114 "
    "55-109-116 41-65-158 4-59-121 46-86-144 7-40-101 15-42-120 9-39-154 70-111-142 8-141-154 19-56-102 20-80-126 "
    "28-52-97 7-76-114 87-114-157 39-48-107 24-66-112 35-48-149 1-47-66 78-88-158 38-119-122 41-61-113 45-55-107 "
    "62-93-131 29-77-113 48-56-111 41-78-149 46-121-137 15-102-158 35-49-105 123-133-144 15-97-125 25-49-139 "
    "28-154-158 59-61-67 4-49-87 9-124-147 22-125-146 37-46-149 0-112-117 28-39-154 47-109-154 7-87-114 2-32-120 "
    "22-44-131 28-72-127 45-82-111 41-61-134 69-126-143 28-84-113 49-151-156 4-57-88 6-54-117 17-39-50-124 "
    "8-19-105-158 13-41-79-157 4-14-95-122 28-104-129-157 1-27-38-45 13-56-100-126 8-69-133-146 32-53-58-124 "
    "57-64-99-110 30-54-105-157 12-13-68-119 55-62-151-157 1-38-76-135 13-57-115-158 48-63-103-158 16-60-121-139 "
    "35-44-76-122 55-119-123-156 10-48-88-99 30-39-115-156 12-41-71-106 19-44-87-157 1-17-89-117 10-56-93-130 "
    "16-41-96-100 46-61-100-121 4-13-109-110 13-35-139-158 12-38-79-106 25-114-119-132 39-63-87-113 0-34-78-154 "
    "64-73-120-138 18-53-84-147 8-42-90-158 9-24-76-130 46-58-106-125 13-48-53-129 12-107-135-147 39-100-114-122 "
    "12-51-114-136 20-35-97-116 11-56-99-125 4-19-64-87 19-60-118-127 8-57-111-115 61-83-147-158 55-91-127-130 "
    "37-39-107-114 91-99-114-115 39-44-50-53 13-87-94-102 38-46-106-113 46-54-121-130 38-49-82-157 19-61-79-127 "
    "13-55-64-158 23-48-104-122 7-46-87-115 16-41-96-139 46-53-110-122 40-64-109-154 32-46-73-100 44-56-70-87 "
    "55-100-103-110 22-133-139-151 3-21-65-114 47-62-127-128 38-44-76-109 29-46-89-91 19-61-94-123 22-54-105-158 "
    "8-32-126-152 7-38-47-137 33-103-149-150 43-53-55-87 80-108-125-132 13-56-61-106 5-38-104-112 4-38-109-113 "
    "16-27-137-142 45-70-84-158 29-120-139-154 12-40-59-132 38-64-90-92 8-13-53-134 27-62-86-101 46-134-151-157 "
    "52-110-113-119 23-130-138-149 5-21-109-125 19-55-114-121 42-76-90-122 33-61-149-157 8-32-39-108 "
    "37-135-148-158 28-60-125-134 49-65-112-127 64-99-154-158 7-106-109-112 1-46-77-109 19-41-81-128 "
    "45-126-139-158 32-110-116-142 24-87-91-95 93-99-123-136 52-106-109-151"
)
MET_PALETTES = (
    "Archambault:88A0DC-381A61-7C4B73-ED968C-AB3329-E78429-F9D14A "
    "Austria:A40000-16317D-007E2F-FFCD12-B86092-721B3E-00B7A7 "
    "Benedictus:9A133D-B93961-D8527C-F28AAA-F9B4C9-F9E0E8-FFFFFF-EAF3FF-C5DAF6-A1C2ED-6996E3-4060C8-1A318B "
    "Cassatt1:B1615C-D88782-E3ABA7-EDD7D9-C9C9DD-9D9DC7-8282AA-5A5A83 "
    "Cassatt2:2D223C-574571-90719F-B695BC-DEC5DA-C1D1AA-7FA074-466C4B-2C4B27-0E2810 "
    "Cross:C969A1-CE4441-EE8577-EB7926-FFBB44-859B6C-62929A-004F63-122451 "
    "Degas:591D06-96410E-E5A335-556219-418979-2B614E-053C29 "
    "Demuth:591C19-9B332B-B64F32-D39A2D-F7C267-B9B9B8-8B8B99-5D6174-41485F-262D42 "
    "Derain:EFC86E-97C684-6F9969-AAB5D5-808FE1-5C66A8-454A74 Egypt:DD5129-0F7BA2-43B284-FAB255 "
    "Gauguin:B04948-811E18-9E4013-C88A2C-4C6216-1A472A Greek:3C0D03-8D1C06-E67424-ED9B49-F5C34D "
    "Hiroshige:E76254-EF8A47-F7AA58-FFD06F-FFE6B7-AADCE0-72BCD5-528FAD-376795-1E466E "
    "Hokusai1:6D2F20-B75347-DF7E66-E09351-EDC775-94B594-224B5E Hokusai2:ABC9C8-72AEB6-4692B0-2F70A1-134B73-0A3351 "
    "Hokusai3:D8D97A-95C36E-74C8C3-5A97C1-295384-0A2E57 "
    "Homer1:551F00-A62F00-DF7700-F5B642-FFF179-C3F4F6-6AD5E8-32B2DA "
    "Homer2:BF3626-E9851D-F9C53B-AEAC4C-788F33-165D43 "
    "Ingres:041D2C-06314E-18527E-2E77AB-D1B252-A97F2F-7E5522-472C0B "
    "Isfahan1:4E3910-845D29-AE8548-E3C28B-4FB6CA-178F92-175F5D-054544 Isfahan2:D7ACA1-DDC000-79AD41-34B6C6-4063A3 "
    "Java:663171-CF3A36-EA7428-E2998A-0C7156 Johnson:A00E00-D04E00-F6C200-0086A8-132B69 "
    "Juarez:A82203-208CC0-F1AF3A-CF5E4E-637B31-003967 Kandinsky:3B7C70-CE9642-898E9F-3B3A3E "
    "Klimt:DF9ED4-C93F55-EACC62-469D76-3C4B99-924099 Lakota:04A3BD-F0BE3D-931E18-DA7901-247D3F-20235B "
    "Manet:3B2319-80521C-D29C44-EBC174-EDE2CC-7EC5F4-4585B7-225E92-183571-43429B-5E65BE "
    "Monet:4E6D58-749E89-ABCCBE-E3CACF-C399A2-9F6E71-41507B-7D87B2-C2CAE3 "
    "Moreau:421600-792504-BC7524-8DADCA-527BAA-104839-082844 "
    "Morgenstern:98768E-B08BA5-C7A2B6-DFBBC8-FFC680-FFB178-DB8872-A56457 "
    "Nattier:52271C-944839-C08E39-7F793C-565C33-184948-022A2A Navajo:660D20-E59A52-EDCE79-094568-E1C59A "
    "NewKingdom:E1846C-9EB4E0-E6BB9E-9C6849-735852 Nizami:DD7867-B83326-C8570D-EDB144-8CC8BC-7DA7EA-5773C0-1D4497 "
    "OKeeffe1:6B200C-973D21-DA6C42-EE956A-FBC2A9-F6F2EE-BAD6F9-7DB0EA-447FDD-225BB2-133E7E "
    "OKeeffe2:FBE3C2-F2C88F-ECB27D-E69C6B-D37750-B9563F-92351E "
    "Paquin:831818-C62320-F05B43-F78462-FEAC81-F7DEA3-CED1AF-98AB76-748F46-47632A-275024 "
    "Peru1:B5361C-E35E28-1C9D7C-31C7BA-369CC9-3A507F Peru2:65150B-961F1F-C0431F-F19425-C59349-533D14 "
    "Pillement:A9845B-697852-738E8E-44636F-2B4655-0F252F Pissaro:134130-4C825D-8CAE9E-8DC7DC-508CA7-1A5270-0E2A4D "
    "Redon:5B859E-1E395F-75884B-1E5A46-DF8D71-AF4F2F-D48F90-732F30-AB84A5-59385C-D8B847-B38711 "
    "Renoir:17154F-2F357C-6C5D9E-9D9CD5-B0799A-F6B3B0-E48171-BF3729-E69B00-F5BB50-ADA43B-355828 "
    "Signac:FBE183-F4C40F-FE9B00-D8443C-9B3441-DE597C-E87B89-E6A2A6-AA7AA1-9F5691-633372-1F6E9C-2B9B81-92C051 "
    "Tam:FFD353-FFB242-EF8737-DE4F33-BB292C-9F2D55-62205F-341648 Tara:EAB1C6-D35E17-E18A1F-E9B109-829D44 "
    "Thomas:B24422-C44D76-4457A5-13315F-B1A1CC-59386C-447861-7CAF5C "
    "Tiepolo:802417-C06636-CE9344-E8B960-646E3B-2B5851-508EA2-17486F "
    "Troy:421401-6C1D0E-8B3A2B-C27668-7BA0B4-44728C-235070-0A2D46 "
    "Tsimshian:582310-AA361D-82C45F-318F49-0CB4BB-2673A3-473D7D "
    "VanGogh1:2C2D54-434475-6B6CA3-969BC7-87BCBD-89AB7C-6F9954 "
    "VanGogh2:BD3106-D9700E-E9A00E-EEBE04-5B7314-C3D6CE-89A6BB-454B87 "
    "VanGogh3:E7E5CC-C2D6A4-9CC184-669D62-3C7C3D-1F5B25-1E3D14-192813 "
    "Veronese:67322E-99610A-C38F16-6E948C-2C6B67-175449-122C43 Wissing:4B1D0D-7C291E-BA7233-3A4421-2D5380"
)
MOMA_PALETTES = (
    "Abbott:950404-E04B28-C38961-9F5630-388F30-0F542F-007D82-004042 Alkalay1:241D1D-5B2125-8D3431-BF542E-E9A800 "
    "Alkalay2:EBCF2E-B4BF3A-88AB38-5E9432-3B7D31-225F2F-244422-252916 Althoff:FF9898-D9636C-A91E45-691238-251714 "
    "Andri:F56455-15134B-87C785-572F30 "
    "Avedon:FF7200-FF8827-FF9C4C-FFB274-F1CAA8-E3E1DC-C2CEAA-A1BA77-8BAC54-7EA13E-648C16 "
    "Budnitz:86DD45-F6E71C-FDA900-FD5300-57348B Clay:C48329-8B3B36-A2B4B7-514A2E-CF9860-8E4115 "
    "Connors:D92A05-F35D36-FC9073-FFBA1B-60CFA1 "
    "Dali:B4B87F-9C913F-585B33-6EA8AB-397893-31333F-8F5715-BA9A44-CFBB83 "
    "Doughton:155B51-216F63-2D8277-3A9387-45A395-C468B2-AF509C-803777-5D2155-45113F "
    "Ernst:E8E79A-C2D89A-8CBF9A-5FA2A4-477B95-315B88-24396B-191F40 "
    "Exter:FFEC9D-FAC881-F4A464-E87444-D9402A-BF2729-912534-64243E-3D1B28-161212 "
    "Flash:E3C0DB-DB95CB-CD64B5-B83D9F-900C7E-680369-41045A-140E3A Fritsch:0F8D7B-8942BD-1E1A1A-EADD17 "
    "Kippenberger:8B174D-AE2565-C1447E-D06C9B-DA9FB8-D9D2CC-ADBE7C-8BA749-6E8537-4F5F28-343D1F "
    "Klein:FF4D6F-579EA4-DF7713-F9C000-86AD34-5D7298-81B28D-7E1A2F-2D2651-C8350D-BD777A "
    "Koons:D8537D-6DC5B2-EECA76-5D2314-B5282A Levine1:E0D9B2-818053-6B3848-8B3E50-D5BB6C-3F3A4B-474C66-A5806F "
    "Levine2:E3C1CB-AD5A6B-C993A2-365C83-384351-4D8F8B-CDD6AD Liu:9FD7BD-9B5C1C-97C124-3B5F13-DDB25D-5C4A32 "
    "Lupi:61BEA4-B6E7E0-AA3F5D-DAA5AC-98A54F-2E92A2-FFB651-D85A44 Ohchi:582851-40606D-69A257-E3D19C-C4024D "
    "OKeeffe:F3D567-EE9B43-E74B47-B80422-172767-19798B Palermo:1B80AD-EA5B57-9C5555-0C3C5F "
    "Panton:E84A00-BB1D2C-9B0C43-661F66-2C1F62-006289-004759 "
    "Picabia:53362E-744940-9F7064-C99582-E6BCAC-E2D8D6-A5A6AE-858794-666879-515260-3D3D47 "
    "Picasso:D5968C-C2676D-5C363A-995041-45939C-0F6A81 "
    "Rattner:DE8E69-F1BE99-C1BD38-7A9132-4C849A-184363-5D5686-A39FC9 "
    "Sidhu:AF4646-762B35-005187-251C4A-78ADB7-4C9A77-1B7975 Smith:EF7923-75BCA9-7B89BB-E9DE97-2A2E38 "
    "ustwo:D7433B-F06A63-FF8E5E-FFCC3D-95CAA6-008D98 VanGogh:C3A016-C3D878-58A787-8EBACD-246893-163274-0C1F4B "
    "vonHeyl:F96149-FFA479-E7D800-94AEC2-0D0C0B "
    "Warhol:FF0066-328C97-D1AAC2-A5506D-B3E0BF-2A9D3D-EDF181-DB7003-FBA600-F8C1A6-A30000-FF3200-011A51-97D1D9-916C37"
)
WES_PALETTES = (
    "BottleRocket1:A42820-5F5647-9B110E-3F5151-4E2A1E-550307-0C1707 "
    "BottleRocket2:FAD510-CB2314-273046-354823-1E1E1E Rushmore1:E1BD6D-EABE94-0B775E-35274A-F2300F "
    "Royal1:899DA4-C93312-FAEFD1-DC863B Royal2:9A8822-F5CDB4-F8AFA8-FDDDA0-74A089 "
    "Zissou1:3B9AB2-78B7C5-EBCC2A-E1AF00-F21A00 "
    "Zissou1Continuous:3A9AB2-6FB2C1-91BAB6-A5C2A3-BDC881-DCCB4E-E3B710-E79805-EC7A05-EF5703-F11B00 "
    "Darjeeling1:FF0000-00A08A-F2AD00-F98400-5BBCD6 Darjeeling2:ECCBAE-046C9A-D69C4E-ABDDDE-000000 "
    "Chevalier1:446455-FDD262-D3DDDC-C7B19C FantasticFox1:DD8D29-E2D200-46ACC8-E58601-B40F20 "
    "Moonrise1:F3DF6C-CEAB07-D5D5D3-24281A Moonrise2:798E87-C27D38-CCC591-29211F "
    "Moonrise3:85D4E3-F4B5BD-9C964A-CDC08C-FAD77B Cavalcanti1:D8B70A-02401B-A2A475-81A88D-972D15 "
    "GrandBudapest1:F1BB7B-FD6467-5B1A18-D67236 GrandBudapest2:E6A0C4-C6CDF7-D8A499-7294D4 "
    "IsleofDogs1:9986A5-79402E-CCBA72-0F0D0E-D9D0D3-8D8680 IsleofDogs2:EAD3BF-AA9486-B6854D-39312F-1C1718 "
    "FrenchDispatch:90D4CC-BD3027-B0AFA2-7FC0C6-9D9C85 AsteroidCity1:0A9F9D-CEB175-E54E21-6C8645-C18748 "
    "AsteroidCity2:C52E19-AC9765-54D8B1-B67C3B-175149-AF4E24 AsteroidCity3:FBA72A-D3D4D8-CB7A5C-5785C1"
)
GHIBLI_PALETTES = (
    "KikiDark:0E0C0F-1A1A22-590514-06425A-50412A-405D61-695B50 "
    "KikiLight:8E8C8F-9A9AA2-D98594-86C2DA-D0C1AA-C0DDE1-E9DBD0 "
    "KikiMedium:1C1A1F-333544-B50A2A-0E84B4-9E8356-7EBAC2-D1B79E "
    "LaputaDark:090D10-0D1321-1F1935-2F2C49-574A5E-5A6D73-776A3D "
    "LaputaLight:898D90-8D93A1-9F99B5-AFACC9-D7CADE-DAEDF3-F7EABD "
    "LaputaMedium:14191F-1D2645-403369-5C5992-AE93BE-B4DAE5-F0D77B "
    "MarnieDark1:15110E-2F1619-004749-0E3B52-635143-335D6B-73684C "
    "MarnieDark2:0E130D-14231C-17382F-22513D-404D3C-2C5223-66650B "
    "MarnieLight1:95918E-AF9699-80C7C9-8EBBD2-E3D1C3-B3DDEB-F3E8CC "
    "MarnieLight2:8E938D-94A39C-97B8AF-A2D1BD-C0CDBC-ACD2A3-E6E58B "
    "MarnieMedium1:28231D-5E2D30-008E90-1C77A3-C5A387-67B8D6-E9D097 "
    "MarnieMedium2:1D271C-274637-2C715F-44A57C-819A7A-58A449-CEC917 "
    "MononokeDark:030A10-3A160A-1F273E-333831-67271B-724615-756D49 "
    "MononokeLight:838A90-BA968A-9FA7BE-B3B8B1-E7A79B-F2C695-F5EDC9 "
    "MononokeMedium:06141F-742C14-3D4F7D-657060-CD4F38-E48C2A-EAD890 "
    "PonyoDark:262020-2D3740-14454C-742D33-6E3C31-6C581D-746353 "
    "PonyoLight:A6A0A0-ADB7C0-94C5CC-F4ADB3-EEBCB1-ECD89D-F4E3D3 "
    "PonyoMedium:4C413F-5A6F80-278B9A-E75B64-DE7862-D8AF39-E8C4A2 "
    "SpiritedDark:0F1217-1A1C17-411A1B-474048-345C75-61574B-5B6B78 "
    "SpiritedLight:8F9297-9A9C97-C19A9B-C7C0C8-B4DCF5-E1D7CB-DBEBF8 "
    "SpiritedMedium:1F262E-353831-833437-8F8093-67B9E9-C3AF97-B7D9F2 "
    "TotoroDark:05090A-151412-2C1D16-282629-213148-564029-5C5344 "
    "TotoroLight:85898A-959492-AC9D96-A8A6A9-A1B1C8-D6C0A9-DCD3C4 "
    "TotoroMedium:0A1215-2D2A25-583B2B-534C53-446590-AD8152-BBA78C "
    "YesterdayDark:030E12-0B1924-15251A-2A3C50-3E6248-796F18-506777 "
    "YesterdayLight:768185-7E8C97-88988D-9DAFC3-B1D5BB-ECE28B-C3DAEA "
    "YesterdayMedium:061A21-132E41-26432F-4D6D93-6FB382-DCCA2C-92BBD9"
)
DIRECTOR_PALETTES = (
    "Alfred_Hitchcock:1A2332-3D5A6C-8B6914-C41E3A-2E4A38-D4C5A9 "
    "David_Fincher:1A2E2A-3D4F4F-A89C3E-6B7B8A-8B1A1A-C9C0A5 "
    "Denis_Villeneuve:6B6658-2C363F-C89B5A-8FA0A8-4A5240-D9C7A7 "
    "Ridley_Scott:0A0F1A-1A3A5C-C9A84C-8B0000-2F4F4F-D4A574 "
    "Wong_Kar-wai:1A0A1F-C41E3A-006B54-F4A460-4169E1-FFDAB9 "
    "Christopher_Nolan:0C1420-2A4060-6E7580-C9A44C-7A5C3E-060A10 "
    "Terrence_Malick:D4A574-8B6F47-2F4530-E8D5B7-C25A2A-F5E6C8 "
    "Chloé_Zhao:C4AE78-8A7E66-D9C8A0-6B7366-E8DCC4-A68C6B Roger_Deakins:6B7B8C-C49A5C-2A2E33-D9CDB8-4A5568-8B6F47 "
    "Andrei_Tarkovsky:4A5D52-6B7B6E-8B9A8D-C4B8A3-5A5248-2D3A34 "
    "Robert_Bresson:E8E6E0-B8B5AE-8A8780-5C5A55-3A3835-C9C2B2 "
    "Aki_Kaurismaki:4A6B8A-8B9DAF-C4B896-6B7D8E-D4C8A8-2E4A66 "
    "Francis_Ford_Coppola:8B4513-DAA520-2F2F2F-800000-556B2F-1C1C1C "
    "Zhang_Yimou:C41E3A-FFD700-228B22-000000-FFFFFF-8B4513 "
    "Pedro_Almodovar:E30613-FFB347-4169E1-32CD32-FF69B4-8B4513 "
    "Stanley_Kubrick:1A237E-B71C1C-212121-FFD54F-006064-FFFFFF "
    "Ari_Aster:FFB300-8D6E63-33691E-B71C1C-FFF9C4-3E2723 Tim_Burton:4A148C-E65100-1A237E-1B5E20-B71C1C-212121 "
    "Akira_Kurosawa:000000-FFFFFF-808080-C0C0C0-404040-E0E0E0 "
    "Hayao_Miyazaki:4FC3F7-66BB6A-FFCC80-FFAB91-CE93D8-FFF9C4 "
    "Bong_Joon-ho:2E7D32-5D4037-78909C-C62828-FFD54F-263238 Satoshi_Kon:E91E63-00BCD4-FFC107-7B1FA2-455A64-FCE4EC "
    "Wes_Anderson:F48FB1-FFCC80-81C784-64B5F6-BA68C8-FFAB91 "
    "Makoto_Shinkai:4FC3F7-FF8A65-BA68C8-FFF9C4-7986CB-81C784 "
    "Shunji_Iwai:F8BBD0-FFCC80-90CAF9-A5D6A7-FFFFFF-D7CCC8 "
    "Sofia_Coppola:F48FB1-78909C-FFCC80-90CAF9-BA68C8-FFFFFF "
    "Celine_Sciamma:4FC3F7-A5D6A7-FFCC80-F8BBD0-8D6E63-FFFFFF "
    "Yasujiro_Ozu:8D6E63-BCAAA4-78909C-A1887F-FFF9C4-546E7A Edward_Yang:546E7A-455A64-8D6E63-FFD54F-0288D1-BCAAA4 "
    "Abbas_Kiarostami:FFD54F-8D6E63-78909C-A5D6A7-BCAAA4-FFF9C4"
)
TARANTINO_PALETTES = (
    "Reservoir_Dogs:602311-46253B-504D6C-896161-7183AB-DDB7C6-0E0000 "
    "Pulp_Fiction:19172C-E3C0A2-A54F50-A12A32-2F3279-3FB5C9-F9D067 "
    "Kill_Bill_Vol_1:913077-245C59-477CCC-8B8EB1-68690B-D7DA4C-1F3D7B "
    "Kill_Bill_Vol_2:5C5739-FAF0CF-707B5D-DCDDD5-312208 "
    "Jackie_Brown:646A7A-AFC3DC-4F5A5B-AB795F-A99438-B6523B-33201F "
    "Death_Proof:2A0B0C-7E3C2E-A25137-B76F41-977367-395459-B27D77-E0B887 "
    "Inglourious_Basterds:59590F-0D0D0D-8A7A23-374142-A5A95F-696E68 "
    "Django_Unchained:8B8A85-A49D8B-904C04-7791A8-1C0801 "
    "The_Hateful_Eight:050010-191416-342C27-32170A-48221B-765437-9C9582-8C6602-650100 "
    "Once_Upon_a_Time_in_Hollywood:0F253A-253D43-341176-015C89-64828A-CD5873-D4008F-A60400-612620-976202"
)
LYNCH_PALETTES = (
    "Blue_Velvet:2220BD-CF3C3D-523235-C1C6E7-333055 Dune:1A1454-CAAE51-826054-928FA1-840F38 "
    "Lost_Highway:DAE9E9-F2D85D-C0A4AE-3C2826-4F85B8 Mulholland_Drive:3D87B5-000235-997B66-AC3539-545671 "
    "Twin_Peaks:332F2F-E74F4F-009667-74BDB7-F9E9E9 Wild_At_Heart:CD5C90-E5BF5C-771637-A5905F-515767"
)
LALALAND_PALETTES = (
    "City_of_Stars_1:FFF3CB-C1ADDD-9E5393-284267-CBF7F7 City_of_Stars_2:E3B190-91398D-4CA983-00023F "
    "Lighthouse_Cafe:10406B-3971A8-B4FFFF-D25E84-6D9FDA Seb’s:A37A6B-746BBB-B10056-0027AA-00095A "
    "Summer:009A0A-B5EB00-FFE000-C80008-BB5378-9291E2 Epilogue_1:00ADFF-135FA7-000068-642260-BF3F2A-F99403 "
    "California:002299-4585AF-94A200-BAA7C3-FFC100-FF7900-B00A17 "
    "Lovely_Night:7F4A85-D97F91-FAD053-C40704-A5AEE3-6259CB-002E8A "
    "Epilogue_2:001583-590D5D-A02F81-D094B1-3EACC4-827BF5-FFC26C-FF7168 "
    "Traffic:43302B-603A7F-567695-82A5BA-9FE1E4-D4CCBF-FFE594-EA922B-B81D29"
)
STARWARS_PALETTES = (
    "The_Phantom_Menace:D6C078-897320-AE191D-ACBBC2-881C1E-90CFEA-DDDEEE-F9A31D "
    "Attack_of_the_Clones:D6C078-897320-372324-6F3A3F-E7A944-006DB2-A9D9FE-6B6B56 "
    "Revenge_of_the_Sith:D6C078-897320-525252-787878-9E291C-F16B28-B7DDF1-006DB2 "
    "A_New_Hope:D6C078-F1B084-9E5960-0C5BA0-5E9FDD-433011-FCFEFF-C38348 "
    "The_Empire_Strikes_Back:CCB361-E89F6F-72142A-A00F19-90931C-0B1428-A9D9FE-123C90 "
    "Return_of_the_Jedi:CCB361-E89F6F-1E5321-69A85F-459C2C-4A2A00-A00F19-106382 "
    "The_Force_Awakens:CCB361-A10000-D90008-51B6ED-41E19A-B09971-985C18-BBAE95"
)
HORROR_PALETTES = (
    "The_Shining:B2471B-923009-6C150A-55120A-37200E The_Silence_of_the_Lambs:100C0B-371A16-470D01-7F3623-DCB8A2 "
    "The_Exorcist_1:0C0D11-12121C-242843-363C5C-626EA2-7E87C0-C3B2ED "
    "The_Exorcist_2:242843-615EB5-626EA2-C3B2ED-666D61-98A095-B1BA1F-D5DA91 "
    "Suspiria_1:0D0503-2A0A0B-490C13-CF2E4F-CA5D7D-DEC6D4 Suspiria_2:2A0A0B-CF2E4F-2D3573-CA5D7D-DEC6D4-490C13 "
    "The_Neon_Demon_1:181D33-19334E-0C4C65-0A667D-0B899F-13A6C2 The_Neon_Demon_2:0A0509-170B19-3C1019-641616 "
    "Get_Out:16110E-240726-2B0820-431B40-62238D-573895-3A5465 "
    "Excision_1:501C0F-9C3C24-D08158-DCCEB4-67A6B7-57919D-2F605D "
    "Excision_2:D08158-57919D-9C3C24-2F605D-501C0F-67A6B7 "
    "Dawn_of_the_Dead:B2A9AA-0A0509-5B5638-E2DBAD-22260B-AA8B76-4E1D0F-E9E5E2 "
    "The_Texas_Chain_Saw_Massacre:040605-684A42-44272B-521826-793037-A36363-A08888-444B3B-26372D-18222B "
    "Nosferatu:000000-192533-2F455D-486682-485663-908976-747567-645B4C-60424A-F1D690"
)
ASTER_PALETTES = (
    "Hereditary_1:EBAB87-EC9C39-A66329-A64521-592411 Hereditary_2:4A4732-4F6E56-AD994A-8C4545-2B4A55-6D505A "
    "Hereditary_3:122627-416048-F2E963-D9851E-523215 Hereditary_4:8C2920-D76334-364F28-7C9118-B68A63 "
    "Midsommar_1:CB0100-7AB53D-F9CB00-F66A0B-1C47B7-DD0489 Midsommar_2:EFBB29-FF5E2A-D42A1D-9B1F17-401111 "
    "Midsommar_3:766FA6-8594A9-4F686B-AD8A2A-C1BCB2 Midsommar_4:4679A6-BFCDD0-86816B-AA7C6C-36312D "
    "Beau_Is_Afraid_1:0B0560-4C7AAD-D6B575-F27405-A5120F Beau_Is_Afraid_2:BDD3E0-324001-808C23-B8BF7E-D92B04 "
    "Beau_Is_Afraid_3:9B2E35-387148-114C89-CAB851-8B4928 Beau_Is_Afraid_4:F2EB85-625125-D9C0BA-402A2D-0D0D0D "
    "Eddington_1:485249-6E705A-D3C598-D98346-D93720 Eddington_2:779C95-3B5355-A97162-73392C-736D68 "
    "Eddington_3:0477BF-F20505-6A152C-137850-6F4106"
)
LOTR_PALETTES = (
    "The_Shire:D4C089-C1AE7B-A6A65B-839D58-5E8A40-4A7A35-325324 "
    "Mordor:FC262A-C1181E-9A1317-770608-540406-340304-160102 "
    "Rivendell:6ED7D7-38B8CE-3398C3-2975D8-1D4EE2-0736C3-020684 "
    "Minas_Morgul:7DE8B3-56B987-3C9669-467960-445B50-3D3D3D-1E1E1E "
    "Aragorn:ABB4C5-8193B6-5A719C-325494-052E79-041979-010B54 "
    "Samwise:E67EA4-C65B82-B1446C-9F2C56-831A40-630C2C-3C0318 "
    "Legolas:EEEF20-D4D700-BFD200-80B918-55A630-468927-2D5E17 "
    "Gollum:89ADAE-70AFA4-57A39E-2C8686-196572-0A435B-002B39 "
    "Sauron:B18500-B16400-B04D01-C1181E-8A0507-500405-1F0202"
)
PARK_LOTR = (
    "Middle-earth:E0DCCE-AB8D59-6BB49E-89B498-559468-34684F Eye_of_Sauron:FCD882-E8A578-DF7B75-4E2828-180109"
)
PARK_ALIEN = (
    "Alien:000000-81CF47-CAF6A7-ACF570-76D52F-1D6001"
)
NOSTROMO_PALETTES = (
    "Nostromo:E8D8A3-C28C5C-B06C5A-9C7A99-6B8CA4-7A8F71-A8A8A8"
)
MUTHUR_PALETTES = (
    "Mother_(MU-TH-UR_6000):1F281F-4CAF6D-00FF41-B8FFC8-FFB000-FF8C1A-FF3B30"
)
PARK_FILMS = (
    "Dune:220F08-471C09-642F07-A2510F-B67523-DAA849-F3D867-FFEA7F Avatar:0F2347-1C3F6E-2E67A0-5AACCF-EFFC93 "
    "Barbie:A62675-FDF6FA-D74EA2-F5D1E6-EEB4D7-BF2986 "
    "Oppenheimer:FDC232-FD8532-FD4B32-222222-EEB4D7-6B6B6B-000000 "
    "The_Terminator:000000-5A5A5A-FF0000-F69697-D31A38-B11226-800808 "
    "Finding_Nemo:E9F4FB-FE691D-015DC2-FCDD2E-7867A0-BE1D57-798A5A-005478-1B1A3D "
    "Spider-Man:101010-DE0619-E27B78-E55751-601A18-333399"
)
PNW_PALETTES = (
    "Starfish:24492E-015B58-2C6184-59629B-89689D-BA7999-E69B99 "
    "Shuksan:33271E-74677E-AC8EAB-D7B1C5-EBBDC8-F2CEC7-F8E3D1-FEFBE9 Bay:00496F-0F85A0-EDD746-ED8B00-DD4124 "
    "Winter:2D2926-33454E-537380-81A9AD-ECECEC Lake:362904-54450F-45681E-4A9152-64A8A8-85B6CE-CDE5F9-EEF3FF "
    "Sunset:41476B-675478-9E6374-C67B6F-DE9B71-EFBC82-FBDFA2 Shuksan2:5D74A5-B0CBE7-FEF7C7-EBA07E-A8554E "
    "Cascades:2D4030-516823-DEC000-E2E260-677E8E-88A2B9 Sailboat:6E7CB9-7BBCD5-D0E2AF-F5DB99-E89C81-D2848D "
    "Moth:4A3A3B-984136-C26A7A-ECC0A1-F0F0E4 Spring:D8AEDD-BF9BDD-CB74AD-E69E9C-FFC3A3-FBE4C6 "
    "Mushroom:4F412B-865A3C-BA783E-E69C4C-FBCC74-FFFBDA Sunset2:1D457F-61599D-C36377-EB7F54-F2AF4A "
    "Anemone:009474-11C2B5-72E1E1-F1F4EE-EFDDCF-DCBE9B-B0986C"
)
CHROMOTOME_PALETTES = (
    "frozen-rose:29368F-E9697B-1B164D-F7D996 winter-night:122438-DD672E-87C7CA-EBEBEB "
    "saami:EAB700-E64818-2C6393-EECFCA knotberry1:20342A-F74713-686D2C-E9B4A6 "
    "knotberry2:1D3B1A-EB4B11-E5BC00-F29881 tricolor:EC643B-56B7AB-F8CB57-1F1E43 "
    "foxshelter:FF3931-007861-311F27-BAB9A4 hermes:253852-51222F-B53435-ECBB51 "
    "olympia:FF3250-FFB33A-008C36-0085C6-4C4C4C byrnes:C54514-DCA215-23507F butterfly:F40104-F6C0B3-99673A-F0F1F4 "
    "floratopia:BF4A2B-CD902A-4E4973-F5D4BC verena:F1594A-F5B50E-14A160-2969DE-885FA4 "
    "florida_citrus:EA7251-EBF7F0-02ACA5 lemon_citrus:E2D574-F1F4F7-69C5AB yuma_punk:F05E3B-EBDEC4-FFDB00 "
    "yuma_punk2:F2D002-F7F5E1-EC643B moir:A49F4F-D4501E-F7C558-EBBAA6 sprague:EC2F28-F8CD28-1E95BB-FBAAB3-FCEFDF "
    "bloomberg:FF5500-F4C145-144714-2F04FC-E276AF revolucion:ED555D-FFFCC9-41B797-EDA126-7B5770 "
    "sneaker:E8165B-401E38-66C3B4-EE7724-584098 miradors:FF6936-FDDC3F-0075CA-00BB70 "
    "kaffeprat:BCAA8C-D8CDBE-484A42-746B58-9A8C73 jrmy:DF456C-EA6A82-270B32-471E43 "
    "animo:F6C103-F6F6F6-D1CDC7-E7E6E5 book:BE1C24-D1A082-037B68-D8B1A5-1C2738-C95A3F "
    "juxtapoz:20357E-F44242-FFFFFF hurdles:E16503-DC9A0F-DFE2B4-66A7A6 ludo:DF302F-E5A320-0466B3-0F7963 "
    "riff:E24724-C7C7C7-1F3E7C-D29294-010203 san_ramon:4F423A-F6A74B-589286-F8E9E2-2C2825 "
    "one-dress:1767D2-FFFFFF-F9AB00-212121 cc239:E3DD34-78496B-F0527F-A7E0E2 cc234:FFCE49-EDE8DC-FF5736-FF99B4 "
    "cc232:5C5F46-FF7044-FFCE39-66AEAA cc238:553C60-FFB0A0-FF6749-FBE090 cc242:BBD444-FCD744-FA7B53-423C6F "
    "cc245:0D4A4E-FF947B-EAD3A2-5284AB cc273:363D4A-7B8A56-FF9369-F4C172 rag-mysore:EC6C26-613A53-E8AC52-639AA0 "
    "rag-gol:D3693E-803528-F1B156-90A798 rag-belur:F46E26-68485F-3D273A-535D55 "
    "rag-bangalore:EA720E-CA5130-E9C25A-52534F rag-taj:CE565E-8E1752-F8A100-3AC1A6 "
    "rag-virupaksha:F5736A-925951-FEBA4C-9D9B9D retro:69766F-9ED6CB-F7E5CC-9D8F7F-936454-BF5C32-EFAD57 "
    "retro-washedout:878A87-CBDBC8-E8E0D4-B29E91-9F736C-B76254-DFA372 "
    "roygbiv-warm:705F84-687D99-6C843E-FC9A1A-DC383A-AA3A33-9C4257 "
    "roygbiv-toned:817C77-396C68-89E3B7-F59647-D63644-893F49-4D3240 tundra1:40708C-8E998C-5D3F37-ED6954-F2E9E2 "
    "tundra2:5F9E93-3D3638-733632-B66239-B0A1A4-E3DAD2 tundra3:87C3CA-7B7377-B2475D-7D3E3E-EB7F64-D9C67A-F3F2F2 "
    "tundra4:D53939-B6754D-A88D5F-524643-3C5A53-7D8C7C-DAD6CD rohlfs_1R:004996-567BAE-FF4C48-FFBCB3 "
    "rohlfs_1Y:004996-567BAE-FFC000-FFDCA4 rohlfs_1G:004996-567BAE-60BF3C-D2DEB1 "
    "rohlfs_2:4D3D9A-F76975-FFFFFF-EFF0DD rohlfs_3:ABDFDF-FDE500-58BDBC-EFF0DD "
    "rohlfs_4:FDE500-2F2043-F76975-EFF0DD ducci_jb:395E54-E77B4D-050006-E55486 "
    "ducci_a:809498-D3990E-000000-ECDDC5 ducci_b:ECDDC5-79B27B-000000-AC6548 ducci_d:F3CB4D-F2F5E3-20191B-67875C "
    "ducci_e:C37C2B-F6ECCE-000000-386A7A ducci_f:596F7E-EAE6C7-463C21-F4CB4C ducci_g:C75669-000000-11706A "
    "ducci_h:6B5C6E-4A2839-D9574A ducci_i:E9DCAD-143331-FFC000 ducci_j:C47C2B-5F5726-000000-7E8A84 "
    "ducci_o:C15E1F-E4A13A-000000-4D545A ducci_q:4BAE8C-D0C1A0-2D3538 ducci_u:F6D700-F2D692-000000-5D3552 "
    "ducci_v:C65F75-D3990E-000000-597E7A ducci_x:DD614A-F5CEDB-1A1E4F jud_playground:F04924-FCCE09-408AC9 "
    "jud_horizon:F8C3DF-F2E420-28B3D0-648731-EF6A7D jud_mural:CA3122-E5AF16-4A93A2-0E7E39-E2B9BD "
    "jud_cabinet:F0AFB7-F6BC12-1477BB-41BB9B iiso_zeitung:EE8067-F3DF76-00A9C0-F7AB76 "
    "iiso_curcuit:F0865C-F2B07B-6BC4D2-1A3643 iiso_airlines:FE765A-FFB468-4B588F-FAF1E0 "
    "iiso_daily:E76C4A-F0D967-7F8CB6-1DAEB1-EF9640 kov_01:D24C23-7BA6BC-F0C667-EDE2B3-672B35-142A36 "
    "kov_02:E8DCCC-E94641-EEAEAE kov_03:E3937B-D93F1D-090D15-E6CCA7 "
    "kov_04:D03718-292B36-33762F-EAD7C9-CE7028-689D8D kov_05:DE3F1A-DE9232-007158-E6CDAF-869679 "
    "kov_06:A87C2A-BDC9B1-F14616-ECBFAF-017724-0E2733-2B9AE9 "
    "kov_06b:D57846-DFE0CC-DE442F-E7D3C5-5EC227-302F35-63BDB3 kov_07:C91619-FDECD2-F4A000-4C2653 "
    "tsu_arcade:4AAD8B-E15147-F3B551-CEC8B8-D1AF84-544E47 tsu_harutan:75974A-C83E3C-F39140-E4DED2-F8C5A4-434F55 "
    "tsu_akasaka:687F72-CC7D6C-DEC36F-DEC7AF-AD8470-424637 dt01:172A89-F7F7F3 dt02:302956-F3C507 "
    "dt03:000000-A7A7A7 dt04:50978E-F7F0DF dt05:EE5D65-F0E5CB dt06:271F47-E7CEB5 dt07:6A98A5-D24C18 "
    "dt08:5D9D88-EBB43B dt09:052E57-DE8D80 dt10:E5DFCF-151513 dt13:F5F2D3-F5F2D3-FBD6B8 "
    "hilda01:EC5526-F4AC12-9EBBC1-F7F4E2 hilda02:EB5627-EEBB20-4E9EB8-F7F5D0 hilda03:E95145-F8B917-B8BDC1-FFB2A2 "
    "hilda04:E95145-F6BF7A-589DA1-F5D9BC hilda05:FF6555-FFB58F-D8EECF-8C4B47-BF7F93 "
    "hilda06:F75952-FFCE84-74B7B2-F6F6F6-B17D71 spatial01:FF5937-F6F6F4-4169FF spatial02:FF5937-F6F6F4-F6F6F4 "
    "spatial02i:F6F6F4-FF5937-FF5937 spatial03:4169FF-F6F6F4-F6F6F4 spatial03i:F6F6F4-4169FF-4169FF "
    "jung_bird:FC3032-FED530-33C3FB-FF7BAC-FDA929 jung_horse:E72E81-F0BF36-3056A2 "
    "jung_croc:F13274-EED03E-405E7F-19A198 jung_hippo:FF7BAC-FF921E-3EA8F5-7AC943 "
    "jung_wolf:E51C39-F1B844-36C4B7-666666 system.#01:FF4242-FEC101-1841FE-FCBDCC-82E9B5 "
    "system.#02:FF4242-FFD480-1E365D-EDB14C-418DCD system.#03:F73F4A-D3E5EB-002C3E-1AA1B1-EC6675 "
    "system.#04:E31F4F-F0AC3F-18ACAB-26265A-EA7D81-DCD9D0 system.#05:DB4549-D1E1E1-3E6A90-2E3853-A3C9D3 "
    "system.#06:E5475C-95B394-28343B-F7C6A3-EB8078 system.#07:D75C49-F0EFEA-509DA4 "
    "system.#08:F6625A-92B29F-272C3F empusa:C92A28-E69301-1F8793-13652B-E7D8B0-48233B-E3B3AC "
    "delphi:475B62-7A999C-2A1F1D-FBAF3C-DF4A33-F0E0C6-AF592C "
    "mably:13477B-2F1B10-D18529-D72A25-E42184-138898-9D2787-7F311B "
    "nowak:E85B30-EF9E28-C6AC71-E0C191-3F6279-EE854E-180305 "
    "jupiter:C03A53-EDD09E-AAB5AF-023629-EBA735-8E9380-6C4127 "
    "hersche:DF9F00-1F6F50-8E6D7F-DA0607-A4A5A7-D3D1C3-42064F-25393A "
    "cherfi:99CB9F-CFB610-D00701-DBA78D-2E2C1D-BFBEA2-D2CFAF "
    "harvest:313A42-9AAD2E-F0AE3C-DF4822-8EAC9B-CC3D3F-EC8B1C-1B9268 "
    "honey:F14D42-F4FDEC-4FBE5D-265487-F6E916-F9A087-2E99D6 "
    "jungle:ADB100-E5F4E9-F4650F-4D6838-CB9E00-689C7D-E2A1A8-151C2E "
    "skyspider:F4B232-F2DBBD-01799C-E93E48-0B1952-006748-ED817D atlas:5399B1-F4E9D5-DE4037-ED942F-4E9E48-7A6E62 "
    "giftcard:FBF5E9-FF514E-FDBC2E-4561CC-2A303E-6CC283-A71172-238DA5-9BD7CB-231E58-4E0942 "
    "giftcard_sub:FBF5E9-FF514E-FDBC2E-4561CC-2A303E-6CC283-238DA5-9BD7CB "
    "dale_paddle:FF7A5A-765AA6-FEE7BC-515E8C-FFC64A-B460A6-FFFFFF-4781C1 "
    "dale_night:AE5D9D-F1E8BC-EF8FA3-F7C047-58C9ED-F77150 dale_cat:F77656-F7F7F7-EFC545-DFE0E2-3C70BD-66BEE4 "
    "cako1:000000-D55A3A-2A5C8A-7E7D14-DBDAC9 cako2:DBDAC9-D55A3A-2A5C8A-B47B8C-7E7D14 "
    "cako2_sub1:DBDAC9-D55A3A-2A5C8A cako2_sub2:DBDAC9-D55A3A-7E7D14 mayo1:EA510E-FFD203-0255A3-039177-111111 "
    "mayo2:EA663F-F9CC27-84AFD7-7CA994-F1BBC9-242424 mayo3:EA5B19-F8C9B9-137661-2A2A2A "
    "exposito:8BC9C3-FFAE43-EA432C-228345-D1D7D3-524E9C-9DC35E-F0A1A1 exposito_sub1:8BC9C3-FFAE43-EA432C-524E9C "
    "exposito_sub2:8BC9C3-FFAE43-EA432C-524E9C-F0A1A1-228345 exposito_sub3:FFAE43-EA432C-524E9C-F0A1A1 "
    "candy-wrap:F19797-F9B73E-EE5151-FB671F-6BBE3A-0C75B7-0B9E4E-763F68 slicks:E1DECD-D95336-E6AC1D "
    "circus:3EB79E-F4A910-F37377-207986-F26003-AFCE95 spotlight:F34312-00A49E-EF888F-F5B408-412432 "
    "five-stars:F5E8C7-D9DCAD-CF3933-F3F4F4-74330D-8BB896-EBA824-F05C03 full-moon:F7E8BE-AA879F-F6634E "
    "sunday-stroll:D44C4C-E47781-F5D274-F7E8BE-ACBE55-6FB97A-5BA150-037750-003E5E-595373-73659E-AC879F "
    "vegetable-soup:EC6A22-F7E9C5-399A3F-9AC764-FFF7E0-FFCD6B-634754-98C195-708658 risograph:F56F64-F9CB1F-F0EACE "
    "tote-bag:F5F5F5-FFC6CF-FD5105-4124B0 slicks:FFBDD0-FF4328-E88526-21B929-2193C9-FFFCEA-FFCC21"
)
TREND_MAX_AGE = 24 * 3600          # seconds before a live source is read again
TREND_MAX_BYTES = 4 * 1024 * 1024  # refuse absurdly large answers


def trend_item(name, colors, by=""):
    """Clean one palette. Returns None unless it holds 2 to 16 valid colours."""
    if not isinstance(colors, (list, tuple)):
        return None
    cols = [norm_hex(c) if isinstance(c, str) else None for c in colors]
    if not 2 <= len(cols) <= 16 or None in cols:
        return None
    name, by = (" ".join(x.split())[:80] if isinstance(x, str) else "" for x in (name, by))
    return {"name": name or "Untitled", "colors": cols, "by": by}


PALETTE_FILES = "Palettes (*.json *.gpl *.ase *.txt *.hex *.csv *.pal *.css);;All Files (*)"
_NUM = r"(\d{1,3}(?:\.\d+)?)"


def _json_colour(x):
    """A colour written as 'AABBCC', [r, g, b] or {"hex": ...}. Returns '#AABBCC' or None."""
    if isinstance(x, str):
        v = x.strip()
        return norm_hex(v[:7] if re.fullmatch(r"#[0-9A-Fa-f]{8}", v) else v)
    if isinstance(x, dict):
        for k in ("hex", "color", "colour", "value", "rgb"):
            if k in x:
                return _json_colour(x[k])
        return _json_colour([x[k] for k in "rgb"]) if all(k in x for k in "rgb") else None
    if isinstance(x, list) and len(x) in (3, 4) and all(type(v) in (int, float) for v in x):
        unit = any(type(v) is float for v in x[:3]) and max(x[:3]) <= 1
        return rgb_to_hex(*(clamp(v / (1 if unit else 255), 0, 1) for v in x[:3])).upper()
    return None


def _json_palettes(x, name="", depth=0):
    """Every list of colours inside a JSON document, whatever its layout."""
    if depth > 6 or not isinstance(x, (list, dict)):
        return []
    items = x if isinstance(x, list) else list(x.values())
    cols = [_json_colour(v) for v in items]
    if len(cols) > 1 and None not in cols:
        return [(name, cols)]
    if isinstance(x, list):
        return [p for v in items for p in _json_palettes(v, name, depth + 1)]
    own = next((x[k] for k in ("name", "title", "palette_name") if isinstance(x.get(k), str)), "")
    cols = [(k, _json_colour(v)) for k, v in x.items() if isinstance(v, str) and v.strip().startswith("#")]
    out = [(own or name, [c for _, c in cols])] if len(cols) > 1 and all(c for _, c in cols) else []
    for k, v in x.items():
        out += _json_palettes(v, own or (name if k in ("colors", "colours", "palettes", "swatches") else str(k)), depth + 1)
    return out


def _ase_palettes(raw):
    """Adobe Swatch Exchange: groups of RGB, grey or CMYK swatches (Lab is skipped)."""
    out, pos, cur = [], 12, ("", [])
    for _ in range(struct.unpack(">I", raw[8:12])[0]):
        kind, size = struct.unpack(">HI", raw[pos:pos + 6])
        body, pos = raw[pos + 6:pos + 6 + size], pos + 6 + size
        if kind not in (0x0001, 0xC001):
            continue
        n = 2 + 2 * struct.unpack(">H", body[:2])[0]
        if kind == 0xC001:
            out.append(cur)
            cur = (body[2:n].decode("utf-16be", "replace").rstrip("\0"), [])
            continue
        model, body = body[n:n + 4], body[n + 4:]
        if model == b"RGB ":
            rgb = struct.unpack(">3f", body[:12])
        elif model == b"CMYK":
            c, m, y, k = struct.unpack(">4f", body[:16])
            rgb = [(1 - v) * (1 - k) for v in (c, m, y)]
        elif model.upper() == b"GRAY":
            rgb = struct.unpack(">f", body[:4]) * 3
        else:
            continue
        cur[1].append(rgb_to_hex(*(clamp(v, 0, 1) for v in rgb)).upper())
    return out + [cur]


def read_palettes(raw, name=""):
    """Palettes found in a file or in pasted text: JSON, GIMP .gpl, Adobe .ase, JASC .pal, CSS, CSV or plain hex codes.

    Returns [(name, ['#AABBCC', ...]), ...], without repeated colours.
    """
    if raw[:4] == b"ASEF":
        found = _ase_palettes(raw)
    else:
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", "replace")
        found = None
        try:
            found = _json_palettes(json.loads(text))
        except ValueError:
            pass
        if not found:
            m = re.search(r"(?mi)^Name:\s*(.+)$", text) if text.startswith("GIMP Palette") else None
            triples = [re.match(rf"\s*{_NUM}[\s,;]+{_NUM}[\s,;]+{_NUM}(?![\d.])", ln) for ln in text.splitlines()]
            triples = [t.groups() for t in triples if t]
            if not m and not text.startswith(("GIMP Palette", "JASC-PAL")):
                hexes = re.findall(r"#([0-9A-Fa-f]{6})(?:[0-9A-Fa-f]{2})?(?![0-9A-Za-z])|#([0-9A-Fa-f]{3})(?![0-9A-Za-z])", text)
                hexes = [a or b for a, b in hexes] or [
                    x[-6:] for x in re.findall(r"(?<![0-9A-Za-z])(?:0x|FF)?[0-9A-Fa-f]{6}(?![0-9A-Za-z])", text)]
                triples = triples if not hexes else []
                triples = triples or ([] if hexes else re.findall(rf"rgba?\(\s*{_NUM}[\s,]+{_NUM}[\s,]+{_NUM}", text))
                found = [("", [norm_hex(h) for h in hexes])]
            if triples:
                found = [(m.group(1).strip() if m else "",
                          [rgb_to_hex(*(clamp(float(v) / 255, 0, 1) for v in t)).upper() for t in triples])]
    return [(" ".join(n.split())[:80] or name, list(dict.fromkeys(c))) for n, c in found or [] if c]


def _community_builtin():
    return [trend_item(f"Favourite {i}", p.split("-"), "COLOURlovers") for i, p in enumerate(COMMUNITY_TOP.split(), 1)]


def _wada_builtin():
    cols = WADA_COLOURS.split()
    return [trend_item(f"Combination {i}", [cols[int(k)] for k in c.split("-")], "Sanzo Wada")
            for i, c in enumerate(WADA_COMBOS.split(), 1)]


def _named_builtin(text, by):
    """Read 'VanGogh1:HEX-HEX ...' and show it as 'Van Gogh 1'."""
    out = []
    for word in text.split():
        name, cols = word.rsplit(":", 1)
        name = re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", re.sub(r"[_-]+", " ", name))
        out.append(trend_item(name[0].upper() + name[1:], cols.split("-"), by))
    return out


def _cinema_builtin(text, by):
    """Read 'Kill_Bill_Vol_1:HEX-HEX ...': the names are already written as they should be shown."""
    return [trend_item(n.replace("_", " "), c.split("-"), by) for n, c in (w.split(":") for w in text.split())]


def _parse_lospec(data):
    out = []
    for p in data["palettes"]:
        user = p.get("user")
        cols = p.get("colors")
        if isinstance(cols, str):
            cols = cols.split(",")
        out.append(trend_item(p.get("title"), cols, user.get("name") if isinstance(user, dict) else ""))
    return out


_LO = ("https://lospec.com/palette-list/load?colorNumberFilterType=max&colorNumber=12&page={}"
       "&tag=&sortingType=newest")
# id -> (group, menu name, urls, built-in list, parser). Live sources have no built-in list;
# "all" is filled by the window from the built-in ones.
TREND_SOURCES = {
    "all": ("All", "Every built-in palette", [], None, None),
    "mine": ("Yours", "My palettes", [], None, None),
    "lospec": ("Live", "Lospec · newest", [_LO.format(i) for i in range(5)], None, _parse_lospec),
    "met": ("Art", "Metropolitan Museum", [], lambda: _named_builtin(MET_PALETTES, "MetBrewer"), None),
    "moma": ("Art", "Museum of Modern Art", [], lambda: _named_builtin(MOMA_PALETTES, "MoMAColors"), None),
    "wes": ("Cinema", "Wes Anderson films", [], lambda: _named_builtin(WES_PALETTES, "wesanderson"), None),
    "ghibli": ("Cinema", "Studio Ghibli films", [], lambda: _named_builtin(GHIBLI_PALETTES, "ghibli"), None),
    "directors": ("Cinema", "Film directors", [], lambda: _cinema_builtin(DIRECTOR_PALETTES, "GladCut"), None),
    "lotr": ("Cinema", "The Lord of the Rings", [],
             lambda: _cinema_builtin(LOTR_PALETTES, "lotr") + _cinema_builtin(PARK_LOTR, "ThemePark"), None),
    "alien": ("Cinema", "Alien", [],
              lambda: _cinema_builtin(PARK_ALIEN, "ThemePark") + _cinema_builtin(NOSTROMO_PALETTES, "Garrett Vorbeck") +
              _cinema_builtin(MUTHUR_PALETTES, "Alex Baidan"), None),
    "tarantino": ("Cinema", "Quentin Tarantino films", [], lambda: _cinema_builtin(TARANTINO_PALETTES, "tarantino"), None),
    "lynch": ("Cinema", "David Lynch films", [], lambda: _cinema_builtin(LYNCH_PALETTES, "Lynch"), None),
    "aster": ("Cinema", "Ari Aster films", [], lambda: _cinema_builtin(ASTER_PALETTES, "ariaster"), None),
    "lalaland": ("Cinema", "La La Land", [], lambda: _cinema_builtin(LALALAND_PALETTES, "lalaland"), None),
    "starwars": ("Cinema", "Star Wars films", [], lambda: _cinema_builtin(STARWARS_PALETTES, "spaceMovie"), None),
    "horror": ("Cinema", "Horror films", [], lambda: _cinema_builtin(HORROR_PALETTES, "bloodyR"), None),
    "films": ("Cinema", "More films", [], lambda: _cinema_builtin(PARK_FILMS, "ThemePark"), None),
    "chromotome": ("Design & nature", "Graphic design & illustration", [],
                   lambda: _named_builtin(CHROMOTOME_PALETTES, "chromotome"), None),
    "wada": ("Design & nature", "Sanzo Wada · 1930s Japan", [], _wada_builtin, None),
    "pnw": ("Design & nature", "Pacific Northwest landscapes", [],
            lambda: _named_builtin(PNW_PALETTES, "PNWColors"), None),
    "community": ("Design & nature", "COLOURlovers favourites", [], _community_builtin, None),
}


def _http_get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; palette-viewer)",
                                               "Accept": accept})

    def read(ctx=None):
        with urllib.request.urlopen(req, timeout=12, context=ctx) as r:
            raw = r.read(TREND_MAX_BYTES + 1)
        if len(raw) > TREND_MAX_BYTES:
            raise ValueError("answer too large")
        return raw
    try:
        return read()
    except urllib.error.URLError as e:
        # Python bundled with PyMOL / ChimeraX sometimes ships without root certificates
        if not isinstance(e.reason, ssl.SSLCertVerificationError):
            raise
        try:
            import certifi
        except ImportError:
            raise e
        return read(ssl.create_default_context(cafile=certifi.where()))


def _http_json(url):
    return json.loads(_http_get(url).decode("utf-8", "replace"))


def trend_fetch(src):
    """Read a live source. Raises when nothing usable comes back."""
    _, _, urls, _, parse = TREND_SOURCES[src]
    out, seen = [], set()
    for url in urls:
        try:
            items = parse(_http_json(url))
        except Exception:
            if out:
                break  # keep the pages already read
            raise
        for it in items:
            key = tuple(it["colors"]) if it else None
            if key and key not in seen:
                seen.add(key)
                out.append(it)
    if not out:
        raise ValueError("no palettes in the answer")
    return out


def _trend_cache_path(src):
    return os.path.join(os.path.expanduser("~"), ".molnympheas-beta", f"trends_{src}.json")


def trend_cache_read(src):
    """Returns (palettes, age in seconds), or ([], None) without a usable cache."""
    path = _trend_cache_path(src)
    try:
        with open(path, encoding="utf-8") as f:
            items = [trend_item(p["name"], p["colors"], p["by"]) for p in json.load(f)]
        return [i for i in items if i], max(0.0, time.time() - os.path.getmtime(path))
    except Exception:
        return [], None


def trend_cache_write(src, items):
    path = _trend_cache_path(src)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump([{k: i[k] for k in ("name", "colors", "by")} for i in items], f)
        os.replace(path + ".tmp", path)
    except OSError as e:
        print(f"MolNympheas Warning: could not cache palettes. {e}")


MINE_MAX = 30  # colours in one saved palette, as many as the other tabs allow


# A session file is a zip: molnympheas.json (the window and the materials), scene.pse or scene.cxs, and the textures in use
SESSION_FILES = "MolNympheas sessions (*.molnym)"
SESSION_SCENE = {"pymol": "scene.pse", "chimerax": "scene.cxs"}
SESSION_MAX = 4 * 1024 ** 3


def session_write(path, state, scene=None, textures=None):
    """Written next to the old file first: a failure never costs the previous session."""
    part = f"{path}.part"
    try:
        with zipfile.ZipFile(part, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
            z.writestr("molnympheas.json", json.dumps(state, indent=1))
            if scene is not None:
                z.writestr(SESSION_SCENE[state["program"]], scene)
            for name, files in (textures or {}).items():
                for role, data in files.items():
                    z.writestr(f"textures/{name}/{role}.png", data, zipfile.ZIP_STORED)
        os.replace(part, path)
    finally:
        if os.path.exists(part):
            os.remove(part)


def session_read(path):
    """The state, the scene if it is for this program, and the textures. Nothing is written to disk."""
    try:
        with zipfile.ZipFile(path) as z:
            if sum(i.file_size for i in z.infolist()) > SESSION_MAX:
                raise ValueError("the file is too large")
            state, textures = json.loads(z.read("molnympheas.json")), {}
            if not isinstance(state, dict) or not isinstance(state.get("window"), dict):
                raise ValueError("the file is damaged")
            for n in z.namelist():
                m = re.fullmatch(r"textures/([^/]+)/(\w+)\.png", n)
                if m:
                    textures.setdefault(m.group(1), {})[m.group(2)] = z.read(n)
            own = SESSION_SCENE.get(ENV)
            return state, z.read(own) if own in z.namelist() else None, textures
    except (zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("this is not a MolNympheas session")


def mine_path():
    return os.path.join(os.path.expanduser("~"), ".molnympheas-beta", "my_palettes.json")


def mine_item(name, colors, by=""):
    cols = [norm_hex(c) if isinstance(c, str) else None for c in colors]
    if not 1 <= len(cols) <= MINE_MAX or None in cols:
        raise ValueError(f"a palette holds 1 to {MINE_MAX} hex colours")
    return {"name": " ".join(str(name).split())[:80] or "Untitled", "colors": cols, "by": " ".join(str(by).split())[:80]}


def mine_read():
    """The user's own palettes. Raises ValueError when the file is there but cannot be understood."""
    try:
        with open(mine_path(), encoding="utf-8") as f:
            return [mine_item(p["name"], p["colors"], p.get("by", "")) for p in json.load(f)["palettes"]]
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{mine_path()} cannot be read ({type(e).__name__}: {e})")


def mine_change(change):
    """Apply change(list) to the saved palettes and return the new list.

    The file is read again first, because PyMOL and ChimeraX share it. A file that cannot be read is
    never overwritten: mine_read raises before anything is written.
    """
    items = mine_read()
    change(items)
    path = mine_path()
    tmp = f"{path}.{os.getpid()}.tmp"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"palettes": [{k: i[k] for k in ("name", "colors", "by")} for i in items]}, f,
                      indent=1, ensure_ascii=False)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return items


def mine_add(items, new):
    """Add a palette at the top; a name already taken gets a number. False when it is already there."""
    if any(i["name"] == new["name"] and i["colors"] == new["colors"] for i in items):
        return False
    names, base, k = {i["name"] for i in items}, new["name"], 2
    while new["name"] in names:
        new["name"] = f"{base} {k}"
        k += 1
    items.insert(0, new)
    return True


def _same_palette(a, b):
    return a["name"] == b["name"] and a["colors"] == b["colors"]


def _mood_stats(item):
    """Mean lightness, mean chroma and warm share (-1 cool .. 1 warm), computed once."""
    if "stats" not in item:
        lch = [hex_to_oklch(c) for c in item["colors"]]
        tot = sum(C for _, C, _ in lch)
        warm = sum(C * math.cos(math.radians(h - 55)) for _, C, h in lch) / tot if tot > 1e-6 else 0.0
        item["stats"] = (sum(x[0] for x in lch) / len(lch), tot / len(lch), warm)
    return item["stats"]


def _mood_clear(item):
    if "clear" not in item:
        pal = item["colors"]
        # same limit as the "clear" verdict of the status bar
        item["clear"] = min(min_pair(pal)[0], min_pair([simulate_cvd(h, "deutan") for h in pal])[0]) >= 10
    return item["clear"]


MOODS = [
    ("any", "Any mood", lambda i: True),
    ("pastel", "Pastel", lambda i: _mood_stats(i)[0] >= 0.78 and _mood_stats(i)[1] >= 0.03),
    ("vivid", "Vivid", lambda i: _mood_stats(i)[1] >= 0.13),
    ("muted", "Muted", lambda i: _mood_stats(i)[1] < 0.07),
    ("dark", "Dark", lambda i: _mood_stats(i)[0] < 0.52),
    ("warm", "Warm", lambda i: _mood_stats(i)[2] >= 0.5),
    ("cool", "Cool", lambda i: _mood_stats(i)[2] <= -0.35),
    ("clear", "Colour-blind clear", _mood_clear),
]
MOOD = {m[0]: m[2] for m in MOODS}


def trend_colors(colors, n):
    """First n colours; past the end, lighter then darker versions of the palette's own colours."""
    out = list(colors[:n])
    k = 0
    while len(out) < n:
        L, C, h = hex_to_oklch(colors[k % len(colors)])
        turn = k // len(colors)
        d = 0.13 * (turn // 2 + 1) * (1 if turn % 2 == 0 else -1)
        if not 0.12 <= L + d <= 0.97:
            d = -d
        out.append(oklch_to_hex(clamp(L + d, 0.12, 0.97), C * 0.9, h))
        k += 1
    return out


# ==========================================
# UPDATES (GitHub releases)
# ==========================================
RELEASES_API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
ASSET_NAME = "MolNympheas.py"
APP_MARK = "MolNympheas: A Smart Color Palette Picker"
IN_BUNDLE = True  # test version: never looks for updates and never replaces itself


def version_tuple(text):
    """'V6.2.0' -> (6, 2). Trailing zeros are dropped so that 6.2 equals 6.2.0."""
    m = re.search(r"\d+(?:\.\d+)*", text or "")
    parts = [int(x) for x in m.group().split(".")] if m else []
    while parts and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def latest_release():
    """The newest published release that carries the script, or None."""
    data = json.loads(_http_get(RELEASES_API, "application/vnd.github+json").decode("utf-8"))
    for a in data.get("assets") or []:
        url = a.get("browser_download_url") or ""
        if a.get("name") == ASSET_NAME and url.startswith(f"https://github.com/{REPO}/releases/download/"):
            return {"version": str(data.get("tag_name") or "").lstrip("vV"), "url": url,
                    "sha256": str(a.get("digest") or "").replace("sha256:", ""), "notes": str(data.get("body") or "")}
    return None


def _script_version(text):
    """Version of a MolNympheas source text, or None when it is something else."""
    m = re.search(r'^APP_VERSION = "([\d.]+)"', text, re.M)
    return m.group(1) if m and APP_MARK in text[:4000] else None


def own_file():
    """The file an update may replace, or None.

    After PyMOL's `run`, __file__ is PyMOL's own __init__.py and the script is in __script__. So the
    content is checked too: only a copy of this very version is ever replaced, never a git checkout.
    """
    if IN_BUNDLE:
        return None
    g = globals()
    for path in (g.get("__script__"), g.get("__file__")):
        try:
            path = os.path.abspath(path)
            with open(path, encoding="utf-8") as f:
                if _script_version(f.read()) != APP_VERSION:
                    continue
            folder = os.path.dirname(path)
            if os.access(path, os.W_OK) and os.access(folder, os.W_OK) and \
                    not os.path.exists(os.path.join(folder, ".git")):
                return path
        except (TypeError, OSError, UnicodeDecodeError):
            continue
    return None


def install_release(rel, path):
    """Download, verify, keep the old file as .bak, then swap in one step."""
    raw = _http_get(rel["url"], "application/octet-stream")
    if rel["sha256"] and hashlib.sha256(raw).hexdigest() != rel["sha256"]:
        raise ValueError("the download is damaged (wrong checksum)")
    text = raw.decode("utf-8")
    if version_tuple(_script_version(text)) != version_tuple(rel["version"]):
        raise ValueError("the download is not the announced version")
    compile(text, ASSET_NAME, "exec")
    tmp = path + ".tmp"
    try:
        with open(tmp, "wb") as f:
            f.write(raw)
        shutil.copy2(path, path + ".bak")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def _prefs_path():
    return os.path.join(os.path.expanduser("~"), ".molnympheas-beta", "settings.json")


def prefs_read():
    try:
        with open(_prefs_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def prefs_write(**changes):
    data = dict(prefs_read(), **changes)
    try:
        os.makedirs(os.path.dirname(_prefs_path()), exist_ok=True)
        with open(_prefs_path(), "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError as e:
        print(f"MolNympheas Warning: could not save the settings. {e}")


# ==========================================
# PAINT HELPERS & ICONS
# ==========================================
ICONS = {
    "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "more": '<circle cx="5" cy="12" r="1.6" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.6" fill="currentColor" stroke="none"/><circle cx="19" cy="12" r="1.6" fill="currentColor" stroke="none"/>',
    "edit": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    "redo": '<path d="m15 14 5-5-5-5"/><path d="M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    "download": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    "upload": '<path d="M12 15V3"/><path d="m7 8 5-5 5 5"/><path d="M5 21h14"/>',
    "refresh": '<path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/>',
    "swap": '<path d="M7 4 3 8l4 4"/><path d="M3 8h18"/><path d="m17 20 4-4-4-4"/><path d="M21 16H3"/>',
    "shuffle": '<path d="M16 3h5v5"/><path d="M4 20 21 3"/><path d="M21 16v5h-5"/><path d="m15 15 6 6"/><path d="m4 4 5 5"/>',
    "paste": '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "minus": '<path d="M5 12h14"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "help": '<circle cx="12" cy="12" r="9.5"/><path d="M9.3 9.2a2.8 2.8 0 0 1 5.4 1c0 1.9-2.7 2.6-2.7 2.6"/><path d="M12 17h.01"/>',
    "share": '<path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="M12 15V3"/><path d="m8 7 4-4 4 4"/>',
    "save": '<path d="M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/><path d="M7 3v5h8V3"/><path d="M7 21v-7h10v7"/>',
    "folder": '<path d="M3 18V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    "left": '<path d="m15 6-6 6 6 6"/>',
    "right": '<path d="m9 6 6 6-6 6"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "heart": '<path d="M12 20S3.5 15 3.5 8.9A4.6 4.6 0 0 1 12 6.4a4.6 4.6 0 0 1 8.5 2.5C20.5 15 12 20 12 20Z"/>',
}
GLYPHS = {"copy": "⧉", "check": "✓", "more": "⋯", "edit": "✎", "undo": "↶", "redo": "↷", "eye": "◉",
          "download": "⤓", "upload": "⤒", "refresh": "⟳", "swap": "⇄", "shuffle": "⤨", "paste": "⎘",
          "plus": "+", "minus": "−", "chev": "▾", "help": "?", "share": "↗", "left": "‹", "right": "›", "x": "✕", "heart": "♡",
          "save": "▣", "folder": "▤"}
_ICON_CACHE = {}


def _dpr():
    app = QtWidgets.QApplication.instance()
    try:
        return max(1.0, float(app.devicePixelRatio()))
    except Exception:
        return 2.0


def _new_pixmap(w, h):
    d = _dpr()
    pm = QtGui.QPixmap(int(math.ceil(w * d)), int(math.ceil(h * d)))
    pm.setDevicePixelRatio(d)
    pm.fill(Transparent)
    return pm


def icon_pixmap(name, color=INK, size=16):
    key = (name, color, size)
    if key in _ICON_CACHE:
        return _ICON_CACHE[key]
    pm = _new_pixmap(size, size)
    p = QtGui.QPainter(pm)
    p.setRenderHint(Antialias)
    if QtSvg is not None:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2" '
               'stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (color, ICONS[name].replace("currentColor", color))
        QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8"))).render(p, QRectF(0, 0, size, size))
    else:
        f = p.font()
        f.setPixelSize(int(size * 0.9))
        p.setFont(f)
        p.setPen(QtGui.QColor(color))
        p.drawText(QRectF(0, 0, size, size), AlignCenter, GLYPHS.get(name, "?"))
    p.end()
    _ICON_CACHE[key] = pm
    return pm


def make_icon(name, size=16):
    ic = QtGui.QIcon()
    ic.addPixmap(icon_pixmap(name, MUTED, size), IconNormal)
    ic.addPixmap(icon_pixmap(name, INK, size), IconActive)
    ic.addPixmap(icon_pixmap(name, LINE, size), IconDisabled)
    return ic


def gradient_pixmap(colors, w, h, hard=False, radius=3):
    pm = _new_pixmap(w, h)
    p = QtGui.QPainter(pm)
    p.setRenderHint(Antialias)
    path = QtGui.QPainterPath()
    path.addRoundedRect(QRectF(0, 0, w, h), radius, radius)
    p.setClipPath(path)
    if hard or len(colors) == 1:
        seg = w / float(len(colors))
        for i, c in enumerate(colors):
            p.fillRect(QRectF(i * seg, 0, seg + 0.6, h), QtGui.QColor(c))
    else:
        g = QtGui.QLinearGradient(0, 0, w, 0)
        for i, c in enumerate(colors):
            g.setColorAt(i / (len(colors) - 1), QtGui.QColor(c))
        p.fillRect(QRectF(0, 0, w, h), QtGui.QBrush(g))
    p.setClipping(False)
    p.setPen(QtGui.QPen(QtGui.QColor(31, 27, 45, 22), 1))
    p.setBrush(NoBrush)
    p.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), radius, radius)
    p.end()
    return pm


def dots_pixmap(colors, d=12, gap=2, round_=False):
    w = len(colors) * d + max(0, len(colors) - 1) * gap
    pm = _new_pixmap(max(w, 1), d)
    p = QtGui.QPainter(pm)
    p.setRenderHint(Antialias)
    p.setPen(NoPen)
    for i, c in enumerate(colors):
        p.setBrush(QtGui.QColor(c))
        r = QRectF(i * (d + gap), 0, d, d)
        if round_:
            p.drawEllipse(r)
        else:
            p.drawRoundedRect(r, 3, 3)
    p.end()
    return pm


def ui_font(px, weight=None, base=None):
    f = QtGui.QFont(base) if base is not None else QtWidgets.QApplication.font()
    f.setPixelSize(px)
    if weight is not None:
        f.setWeight(weight)
    return f


def mono_font(px, bold=False):
    f = QtGui.QFontDatabase.systemFont(FixedFont)
    f.setPixelSize(px)
    f.setBold(bold)
    return f


def mk_label(text, cls=None, wrap=False):
    lab = QtWidgets.QLabel(text)
    if cls:
        lab.setProperty("cls", cls)
    if cls == "lbl":
        f = ui_font(10, WDemi)
        f.setLetterSpacing(AbsSpacing, 0.8)
        lab.setFont(f)
        lab.setText(text.upper())
    lab.setWordWrap(wrap)
    return lab


def mk_ib(icon, tip, checkable=False, size=16):
    b = QtWidgets.QToolButton()
    b.setProperty("cls", "ib")
    b.setIcon(make_icon(icon, size))
    b.setIconSize(QSize(size, size))
    b.setToolTip(tip)
    b.setCheckable(checkable)
    b.setCursor(PointingHand)
    b.setAutoRaise(True)
    return b


def mk_btn(text, cls="btn", icon=None):
    b = QtWidgets.QPushButton(text)
    b.setProperty("cls", cls)
    b.setCursor(PointingHand)
    if icon:
        b.setIcon(make_icon(icon, 15))
        b.setIconSize(QSize(15, 15))
    return b


def mk_frame(cls):
    f = QtWidgets.QFrame()
    f.setProperty("cls", cls)
    return f


def hbox(*items, margins=(0, 0, 0, 0), spacing=8):
    lay = QtWidgets.QHBoxLayout()
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    for it in items:
        if it is None:
            lay.addStretch(1)
        elif isinstance(it, int):
            lay.addSpacing(it)
        elif isinstance(it, QtWidgets.QLayout):
            lay.addLayout(it)
        else:
            lay.addWidget(it)
    return lay


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ==========================================
# FLOW LAYOUT (wrapping rows)
# ==========================================
class FlowLayout(QtWidgets.QLayout):
    def __init__(self, parent=None, hspace=8, vspace=10):
        super().__init__(parent)
        self._items, self._h, self._v = [], hspace, vspace
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._do(QtCore.QRect(0, 0, w, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        s = QSize()
        for it in self._items:
            s = s.expandedTo(it.minimumSize())
        return s

    def clear(self):
        while self._items:
            it = self._items.pop()
            w = it.widget()
            if w is not None:
                w.hide()
                w.deleteLater()

    def _do(self, rect, test):
        x, y, line_h = rect.x(), rect.y(), 0
        for it in self._items:
            hint = it.sizeHint()
            nx = x + hint.width() + self._h
            if nx - self._h > rect.right() + 1 and line_h > 0:
                x, y = rect.x(), y + line_h + self._v
                nx, line_h = x + hint.width() + self._h, 0
            if not test:
                it.setGeometry(QtCore.QRect(QPoint(x, y), hint))
            x, line_h = nx, max(line_h, hint.height())
        return y + line_h - rect.y()


# ==========================================
# SMALL CUSTOM WIDGETS
# ==========================================
def chimerax_session():
    """The ChimeraX session: injected into this script's globals by `open script.py`."""
    ses = globals().get("session")
    if ses is None:
        try:
            import chimerax
            ses = getattr(chimerax, "app_session", None)
        except Exception:
            ses = None
    return ses


def arrow_qss():
    """A stylesheet-styled QComboBox loses its native arrow, so draw one from a file."""
    import os
    import tempfile
    path = os.path.join(tempfile.gettempdir(), "molnympheas_chevron.png")
    try:
        icon_pixmap("chev", MUTED, 14).save(path, "PNG")
    except Exception:
        return ""
    path = path.replace("\\", "/")
    return ('QComboBox[cls="fld"]::down-arrow { image: url("%s"); width:14px; height:14px; }\n'
            'QComboBox[cls="fld"]::down-arrow:on { top:1px; }\n') % path


class TargetCombo(QtWidgets.QComboBox):
    """Editable combo that re-reads the session's objects every time its list opens."""

    def __init__(self, on_open):
        super().__init__()
        self._on_open = on_open

    def showPopup(self):
        try:
            self._on_open()
        except Exception as e:
            print(f"MolNympheas Warning: could not refresh targets. {e}")
        super().showPopup()


class FitBody(QtWidgets.QWidget):
    """Scroll-area content that keeps the height its wrapping rows need (QScrollArea ignores heightForWidth)."""

    def fit(self):
        lay = self.layout()
        if lay is None:
            return
        h = lay.heightForWidth(self.width()) if lay.hasHeightForWidth() else lay.minimumSize().height()
        if h > 0 and h != self.minimumHeight():
            self.setMinimumHeight(h)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()


class Ribbon(QtWidgets.QWidget):
    """Thin band across the top of the window showing the current palette."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(5)
        self.colors = []

    def set_colors(self, c):
        self.colors = list(c)
        self.update()

    def paintEvent(self, _):
        if not self.colors:
            return
        p = QtGui.QPainter(self)
        w = self.width() / float(len(self.colors))
        for i, c in enumerate(self.colors):
            p.fillRect(QRectF(i * w, 0, w + 1, self.height()), QtGui.QColor(c))
        p.end()


class Logo(QtWidgets.QWidget):
    """Six-petal water lily painted in the current palette."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(22, 22)
        self.colors = ["#D63F79"]

    def set_colors(self, c):
        self.colors = list(c) or ["#D63F79"]
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        p.translate(11, 11)
        p.setPen(NoPen)
        for i in range(6):
            p.save()
            p.rotate(i * 60)
            col = QtGui.QColor(self.colors[i % len(self.colors)])
            col.setAlphaF(0.92)
            p.setBrush(col)
            p.drawEllipse(QRectF(-3.3, -11.2, 6.6, 12))
            p.restore()
        p.setBrush(QtGui.QColor(self.colors[len(self.colors) // 2]))
        p.setPen(QtGui.QPen(QtGui.QColor(WIN), 1.2))
        p.drawEllipse(QPointF(0, 0), 2.6, 2.6)
        p.end()


class HexEdit(QtWidgets.QLineEdit):
    cancelled = Signal()

    def keyPressEvent(self, e):
        if e.key() == K("Key_Escape"):
            self.cancelled.emit()
            return
        super().keyPressEvent(e)


class RangeSlider(QtWidgets.QWidget):
    """Two-handle slider drawn over the colormap gradient."""
    changed = Signal(float, float, bool)  # a, b, final

    def __init__(self):
        super().__init__()
        self.setFixedHeight(22)
        self.setMinimumWidth(160)
        self.a, self.b = 0.0, 1.0
        self.colors = ["#000000", "#FFFFFF"]
        self.hard = False
        self._drag = None
        self.setCursor(PointingHand)

    def set_values(self, a, b):
        self.a, self.b = a, b
        self.update()

    def set_colors(self, colors, hard):
        self.colors, self.hard = colors, hard
        self.update()

    def _x(self, t):
        return 7 + t * (self.width() - 14)

    def _t(self, x):
        return clamp((x - 7) / float(max(1, self.width() - 14)), 0, 1)

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        if not self.isEnabled():
            p.setOpacity(0.35)
        tw = self.width() - 14
        p.drawPixmap(QPoint(7, 7), gradient_pixmap(self.colors, tw, 8, self.hard, 4))
        shade = QtGui.QColor(WIN)
        shade.setAlphaF(0.72)
        p.setPen(NoPen)
        p.setBrush(shade)
        p.drawRect(QRectF(7, 7, self._x(self.a) - 7, 8))
        p.drawRect(QRectF(self._x(self.b), 7, self.width() - 7 - self._x(self.b), 8))
        for t in (self.a, self.b):
            p.setBrush(QtGui.QColor(WIN))
            p.setPen(QtGui.QPen(QtGui.QColor(INK), 2))
            p.drawEllipse(QPointF(self._x(t), 11), 6, 6)
        p.end()

    def mousePressEvent(self, e):
        x = _pos(e).x()
        self._drag = "a" if abs(x - self._x(self.a)) <= abs(x - self._x(self.b)) else "b"
        self.mouseMoveEvent(e)

    def mouseMoveEvent(self, e):
        if not self._drag:
            return
        t = self._t(_pos(e).x())
        if self._drag == "a":
            self.a = min(t, self.b - 0.05)
        else:
            self.b = max(t, self.a + 0.05)
        self.a, self.b = clamp(self.a, 0, 1), clamp(self.b, 0, 1)
        self.update()
        self.changed.emit(self.a, self.b, False)

    def mouseReleaseEvent(self, e):
        if self._drag:
            self._drag = None
            self.changed.emit(self.a, self.b, True)


class HueWheel(QtWidgets.QWidget):
    """Hue ring with the palette's colours as dots. Drag to turn the seed."""
    dragged = Signal(float)
    released = Signal()

    def __init__(self):
        super().__init__()
        self.setFixedSize(128, 128)
        self.setCursor(OpenHand)
        self.pts, self.engine, self.seed_h, self.seed_hex = [], "oklch", 0.0, "#D63F79"
        self._ring = {}
        self._drag = False

    def set_data(self, pts, engine, seed_hex):
        self.pts, self.engine, self.seed_hex = pts, engine, seed_hex
        self.seed_h = ENGINES[engine]["base"](seed_hex)[2]
        self.update()

    def _ring_pm(self):
        if self.engine in self._ring:
            return self._ring[self.engine]
        W = self.width()
        c, R, T = W / 2.0, W / 2.0 - 2, 11
        pm = _new_pixmap(W, W)
        p = QtGui.QPainter(pm)
        p.setRenderHint(Antialias)
        g = QtGui.QConicalGradient(c, c, 90)
        for k in range(73):
            t = k / 72.0
            hue = wrap360((1 - t) * 360)
            col = oklch_to_hex(0.78, 0.13, hue) if self.engine == "oklch" else hsv_to_hex(hue, 0.7, 0.98)
            g.setColorAt(t, QtGui.QColor(col))
        ring = QtGui.QPainterPath()
        ring.addEllipse(QPointF(c, c), R, R)
        inner = QtGui.QPainterPath()
        inner.addEllipse(QPointF(c, c), R - T, R - T)
        p.fillPath(ring.subtracted(inner), QtGui.QBrush(g))
        p.setPen(NoPen)
        p.setBrush(QtGui.QColor(SURFACE))
        p.drawEllipse(QPointF(c, c), R - T - 1, R - T - 1)
        p.end()
        self._ring[self.engine] = pm
        return pm

    def _pos(self, h, r):
        c = self.width() / 2.0
        a = math.radians(h - 90)
        return QPointF(c + r * math.cos(a), c + r * math.sin(a))

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        p.drawPixmap(0, 0, self._ring_pm())
        c, R, T = self.width() / 2.0, self.width() / 2.0 - 2, 11
        inner = R - T - 9
        cmax = ENGINES[self.engine]["cmax"]
        p.setPen(QtGui.QPen(QtGui.QColor(LINE), 1.2))
        pos = [self._pos(pt["h"], inner * (0.2 + 0.8 * min(1, pt["C"] / cmax))) for pt in self.pts]
        for q in pos:
            p.drawLine(QPointF(c, c), q)
        for q, pt in zip(pos, self.pts):
            p.setPen(QtGui.QPen(QtGui.QColor(WIN), 2))
            p.setBrush(QtGui.QColor(pt["hex"]))
            p.drawEllipse(q, 5.5, 5.5)
        s = self._pos(self.seed_h, R - T / 2.0)
        p.setPen(QtGui.QPen(QtGui.QColor(WIN), 2.5))
        p.setBrush(QtGui.QColor(self.seed_hex))
        p.drawEllipse(s, 8, 8)
        p.setPen(QtGui.QPen(QtGui.QColor(INK), 1.5))
        p.setBrush(NoBrush)
        p.drawEllipse(s, 9.5, 9.5)
        p.end()

    def _hue(self, e):
        q = _pos(e)
        c = self.width() / 2.0
        return wrap360(math.degrees(math.atan2(q.y() - c, q.x() - c)) + 90)

    def mousePressEvent(self, e):
        self._drag = True
        self.setCursor(ClosedHand)
        self.dragged.emit(self._hue(e))

    def mouseMoveEvent(self, e):
        if self._drag:
            self.dragged.emit(self._hue(e))

    def mouseReleaseEvent(self, e):
        if self._drag:
            self._drag = False
            self.setCursor(OpenHand)
            self.released.emit()


# ==========================================
# PICKER (grouped, searchable list with previews)
# ==========================================
class PickerDelegate(QtWidgets.QStyledItemDelegate):
    def sizeHint(self, opt, idx):
        d = idx.data(UserRole) or {}
        if d.get("header"):
            return QSize(100, 26)
        return QSize(100, 40 if d.get("desc") else 28)

    def paint(self, p, opt, idx):
        d = idx.data(UserRole) or {}
        r = QRectF(opt.rect)
        p.save()
        p.setRenderHint(Antialias)
        if d.get("header"):
            f = ui_font(10, WDemi)
            f.setLetterSpacing(AbsSpacing, 0.8)
            p.setFont(f)
            p.setPen(QtGui.QColor(MUTED))
            p.drawText(r.adjusted(8, 0, -8, -4), AlignLeft | AlignBottom, d["name"].upper())
            p.restore()
            return
        if opt.state & StateSelected or opt.state & StateHover:
            p.setPen(NoPen)
            p.setBrush(QtGui.QColor(SURFACE))
            p.drawRoundedRect(r.adjusted(2, 1, -2, -1), 7, 7)
        x, right = r.left() + 10, r.right() - 8
        if d.get("pix") is not None:
            pm = d["pix"]
            pw = pm.width() / pm.devicePixelRatio()
            ph = pm.height() / pm.devicePixelRatio()
            p.drawPixmap(QPointF(x, r.center().y() - ph / 2), pm)
            x += pw + 10
        if d.get("dots") is not None:
            pm = d["dots"]
            pw = pm.width() / pm.devicePixelRatio()
            right -= pw
            p.drawPixmap(QPointF(right, r.center().y() - 6), pm)
            right -= 10
        for badge in reversed(d.get("badges", [])):
            f = ui_font(9, WDemi)
            p.setFont(f)
            bw = QtGui.QFontMetrics(f).horizontalAdvance(badge.upper()) + 10
            br = QRectF(right - bw, r.center().y() - 8, bw, 16)
            p.setPen(NoPen)
            p.setBrush(QtGui.QColor(ACCENT_SOFT))
            p.drawRoundedRect(br, 4, 4)
            p.setPen(QtGui.QColor(ACCENT))
            p.drawText(br, AlignCenter, badge.upper())
            right -= bw + 6
        cur = d.get("current")
        f = ui_font(13, WDemi if cur else WMedium)
        p.setFont(f)
        p.setPen(QtGui.QColor(ACCENT if cur else INK))
        tw = int(right - x)
        if d.get("desc"):
            p.drawText(QRectF(x, r.top() + 4, tw, 17), AlignLeft | AlignVCenter,
                       QtGui.QFontMetrics(f).elidedText(d["name"], ElideRight, tw))
            f2 = ui_font(11)
            p.setFont(f2)
            p.setPen(QtGui.QColor(MUTED))
            p.drawText(QRectF(x, r.top() + 20, tw, 16), AlignLeft | AlignVCenter,
                       QtGui.QFontMetrics(f2).elidedText(d["desc"], ElideRight, tw))
        else:
            p.drawText(QRectF(x, r.top(), tw, r.height()), AlignLeft | AlignVCenter,
                       QtGui.QFontMetrics(f).elidedText(d["name"], ElideRight, tw))
        p.restore()


class SearchEdit(QtWidgets.QLineEdit):
    nav = Signal(str)

    def keyPressEvent(self, e):
        k = e.key()
        if k in (K("Key_Down"), K("Key_Up")):
            self.nav.emit("down" if k == K("Key_Down") else "up")
        elif k in (K("Key_Return"), K("Key_Enter")):
            self.nav.emit("enter")
        elif k == K("Key_Escape"):
            self.nav.emit("esc")
        else:
            super().keyPressEvent(e)


class PickerPopup(QtWidgets.QFrame):
    chosen = Signal(str)

    def __init__(self, parent, entries_fn, search=None, width=400):
        super().__init__(parent, PopupFlag)
        self.setProperty("cls", "popup")
        self.entries_fn = entries_fn
        self.setFixedSize(width, 380)
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(4)
        self.search = None
        if search:
            self.search = SearchEdit()
            self.search.setProperty("cls", "search")
            self.search.setPlaceholderText(search)
            self.search.textChanged.connect(self.rebuild)
            self.search.nav.connect(self._nav)
            lay.addWidget(self.search)
        self.list = QtWidgets.QListWidget()
        self.list.setItemDelegate(PickerDelegate(self.list))
        self.list.setMouseTracking(True)
        self.list.setVerticalScrollMode(ScrollPerPixel)
        self.list.setHorizontalScrollBarPolicy(ScrollOff)
        self.list.itemClicked.connect(self._clicked)
        self.list.itemActivated.connect(self._clicked)
        lay.addWidget(self.list)
        self.empty = mk_label("", "hint", wrap=True)
        self.empty.hide()
        lay.addWidget(self.empty)

    def open_below(self, widget):
        if self.search:
            self.search.blockSignals(True)
            self.search.clear()
            self.search.blockSignals(False)
        self.rebuild()
        g = widget.mapToGlobal(QPoint(0, widget.height() + 4))
        scr = QtWidgets.QApplication.screenAt(g) if hasattr(QtWidgets.QApplication, "screenAt") else None
        if scr is not None:
            av = scr.availableGeometry()
            x = min(g.x(), av.right() - self.width() - 8)
            y = g.y() if g.y() + self.height() < av.bottom() else widget.mapToGlobal(QPoint(0, 0)).y() - self.height() - 4
            g = QPoint(max(av.left() + 8, x), max(av.top() + 8, y))
        self.move(g)
        self.show()
        (self.search or self.list).setFocus()

    def rebuild(self):
        q = self.search.text().strip().lower() if self.search else ""
        self.list.clear()
        cur_row, group = -1, None
        for d in self.entries_fn():
            if q and q not in (d["name"] + " " + d["group"] + " " + " ".join(d.get("badges", []))).lower():
                continue
            if d["group"] != group:
                group = d["group"]
                h = QtWidgets.QListWidgetItem()
                h.setData(UserRole, {"header": True, "name": group})
                h.setFlags(NoItemFlags)
                self.list.addItem(h)
            it = QtWidgets.QListWidgetItem()
            it.setData(UserRole, d)
            self.list.addItem(it)
            if d.get("current"):
                cur_row = self.list.count() - 1
        has = self.list.count() > 0
        self.list.setVisible(has)
        self.empty.setVisible(not has)
        self.empty.setText(f"Nothing matches “{esc(q)}”. Try a family such as “diverging”.")
        if cur_row < 0:
            cur_row = self._step(-1, 1)
        if cur_row >= 0:
            self.list.setCurrentRow(cur_row)
            self.list.scrollToItem(self.list.item(cur_row))

    def _selectable(self, row):
        it = self.list.item(row)
        return it is not None and not (it.data(UserRole) or {}).get("header")

    def _step(self, row, d):
        r = row + d
        while 0 <= r < self.list.count():
            if self._selectable(r):
                return r
            r += d
        return row if self._selectable(row) else -1

    def _nav(self, what):
        if what == "esc":
            self.close()
        elif what == "enter":
            it = self.list.currentItem()
            if it is not None:
                self._clicked(it)
        else:
            r = self._step(self.list.currentRow(), 1 if what == "down" else -1)
            if r >= 0:
                self.list.setCurrentRow(r)

    def _clicked(self, it):
        d = it.data(UserRole) or {}
        if d.get("header"):
            return
        self.close()
        self.chosen.emit(d["id"])


class PickerButton(QtWidgets.QPushButton):
    """Flat button that shows the current choice with its preview."""

    def __init__(self):
        super().__init__()
        self.setCursor(PointingHand)
        self.setFixedHeight(34)
        self.setMinimumWidth(180)
        self.setSizePolicy(SPExpanding, SPFixed)
        self.pix, self.prefix, self.name, self.suffix, self.badges = None, "", "", "", []

    def set_content(self, name, pix=None, prefix="", suffix="", badges=()):
        self.name, self.pix, self.prefix, self.suffix, self.badges = name, pix, prefix, suffix, list(badges)
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setBrush(QtGui.QColor(SURFACE))
        p.setPen(QtGui.QPen(QtGui.QColor(ACCENT if self.hasFocus() else (LINE if self.underMouse() else SURFACE)), 1))
        p.drawRoundedRect(r, 8, 8)
        x = 10.0
        if self.pix is not None:
            pw = self.pix.width() / self.pix.devicePixelRatio()
            ph = self.pix.height() / self.pix.devicePixelRatio()
            p.drawPixmap(QPointF(x, (self.height() - ph) / 2), self.pix)
            x += pw + 10
        if self.prefix:
            f = ui_font(10, WDemi)
            f.setLetterSpacing(AbsSpacing, 0.8)
            p.setFont(f)
            p.setPen(QtGui.QColor(MUTED))
            t = self.prefix.upper()
            p.drawText(QRectF(x, 0, 200, self.height()), AlignLeft | AlignVCenter, t)
            x += QtGui.QFontMetrics(f).horizontalAdvance(t) + 2 + 10
        right = self.width() - 30.0
        f = ui_font(13, WMedium)
        p.setFont(f)
        p.setPen(QtGui.QColor(INK))
        text = self.name + (("  " + self.suffix) if self.suffix else "")
        bw_total = 0
        fb = ui_font(9, WDemi)
        for b in self.badges:
            bw_total += QtGui.QFontMetrics(fb).horizontalAdvance(b.upper()) + 16
        tw = int(right - x - bw_total)
        el = QtGui.QFontMetrics(f).elidedText(text, ElideRight, max(20, tw))
        p.drawText(QRectF(x, 0, tw, self.height()), AlignLeft | AlignVCenter, el)
        x += QtGui.QFontMetrics(f).horizontalAdvance(el) + 8
        for b in self.badges:
            p.setFont(fb)
            bw = QtGui.QFontMetrics(fb).horizontalAdvance(b.upper()) + 10
            br = QRectF(x, self.height() / 2 - 8, bw, 16)
            p.setPen(NoPen)
            p.setBrush(QtGui.QColor(ACCENT_SOFT))
            p.drawRoundedRect(br, 4, 4)
            p.setPen(QtGui.QColor(ACCENT))
            p.drawText(br, AlignCenter, b.upper())
            x += bw + 6
        p.drawPixmap(QPointF(self.width() - 24, (self.height() - 14) / 2), icon_pixmap("chev", MUTED, 14))
        p.end()

    def enterEvent(self, e):
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.update()
        super().leaveEvent(e)


# ==========================================
# COLOUR TILE
# ==========================================
class ColorTile(QtWidgets.QWidget):
    TW, SW, SH = 72, 64, 56

    def __init__(self, owner, index, hexv, editable, label="", label_tip=""):
        super().__init__()
        self.owner, self.i, self.hex, self.editable = owner, index, hexv, editable
        self.label, self.label_tip = label, label_tip
        self.setFixedSize(self.TW, 100)
        self.setMouseTracking(True)
        self.setFocusPolicy(StrongFocus)
        self.setCursor(PointingHand)
        self.hover, self.hot, self.menu_open, self.copied = False, None, False, False
        self.act_names = ["copy", "edit", "more"] if editable else ["copy", "more"]
        self._click = QtCore.QTimer(self)
        self._click.setSingleShot(True)
        self._click.setInterval(QtWidgets.QApplication.doubleClickInterval())
        self._click.timeout.connect(lambda: self.owner.apply_color(self.hex, self.i))
        self._copied_t = QtCore.QTimer(self)
        self._copied_t.setSingleShot(True)
        self._copied_t.timeout.connect(self._uncopy)
        self.editor = None
        self.setAccessibleName(f"{hexv}. Enter applies, C copies.")
        self.setToolTip(f"{hexv} · click to apply")

    def _active(self):
        return self.hover or self.hasFocus() or self.menu_open

    def swatch_rect(self):
        lift = -2 if self._active() else 0
        return QRectF((self.TW - self.SW) / 2.0, 6 + lift, self.SW, self.SH)

    def action_rects(self):
        sw = self.swatch_rect()
        bar = QRectF(sw.left() + 4, sw.bottom() - 26, sw.width() - 8, 22)
        k = len(self.act_names)
        out = {}
        for j, a in enumerate(self.act_names):
            x = bar.left() + 2 + j * (bar.width() - 4 - 18) / float(k - 1)
            out[a] = QRectF(x, bar.top() + 2, 18, 18)
        return bar, out

    def _act_at(self, pt):
        if not self._active():
            return None
        _, rects = self.action_rects()
        for a, r in rects.items():
            if r.adjusted(-1, -2, 1, 2).contains(QPointF(pt)):
                return a
        return None

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        p.setRenderHint(SmoothPix)
        sw = self.swatch_rect()
        active = self._active()
        if active:
            shadow = QtGui.QColor(31, 27, 45, 40)
            p.setPen(NoPen)
            p.setBrush(shadow)
            p.drawRoundedRect(sw.adjusted(3, 6, -3, 4), 10, 10)
            p.setBrush(NoBrush)
            p.setPen(QtGui.QPen(QtGui.QColor(ACCENT), 2))
            p.drawRoundedRect(sw.adjusted(-3, -3, 3, 3), 12, 12)
        p.setBrush(QtGui.QColor(self.hex))
        p.setPen(QtGui.QPen(QtGui.QColor(31, 27, 45, 22), 1))
        p.drawRoundedRect(sw.adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)
        if active:
            bar, rects = self.action_rects()
            p.setPen(NoPen)
            p.setBrush(QtGui.QColor(255, 255, 255, 225))
            p.drawRoundedRect(bar, 7, 7)
            for a, r in rects.items():
                if a == self.hot:
                    p.setBrush(QtGui.QColor(31, 27, 45, 30))
                    p.drawRoundedRect(r, 5, 5)
                name = "check" if (a == "copy" and self.copied) else a
                p.drawPixmap(QPointF(r.left() + 2.5, r.top() + 2.5), icon_pixmap(name, INK, 13))
        if self.editor is None:
            p.setFont(mono_font(11))
            p.setPen(QtGui.QColor(INK if active else MUTED))
            p.drawText(QRectF(0, 66, self.TW, 15), AlignCenter, self.hex[1:])
        if self.label:
            f = ui_font(10, WDemi)
            p.setFont(f)
            p.setPen(QtGui.QColor(ACCENT))
            p.drawText(QRectF(0, 81, self.TW, 15), AlignCenter,
                       QtGui.QFontMetrics(f).elidedText(self.label, ElideRight, self.TW))
        p.end()

    # --- interaction
    def enterEvent(self, e):
        self.hover = True
        self.owner.hint_tile(self.i)
        self.update()

    def leaveEvent(self, e):
        self.hover, self.hot = False, None
        self.owner.hint()
        self.update()

    def focusInEvent(self, e):
        self.owner.hint_tile(self.i)
        self.update()

    def focusOutEvent(self, e):
        self.update()

    def mouseMoveEvent(self, e):
        a = self._act_at(_pos(e))
        if a != self.hot:
            self.hot = a
            tips = {"copy": f"Copy {self.hex}", "edit": "Edit hex", "more": "More actions"}
            self.setToolTip(tips.get(a, f"{self.hex} · click to apply" + (f" · on {self.label_tip}" if self.label_tip else "")))
            self.update()

    def mousePressEvent(self, e):
        if e.button() == LeftButton:
            self.setFocus()

    def mouseReleaseEvent(self, e):
        if e.button() != LeftButton:
            return
        pt = _pos(e)
        a = self._act_at(pt)
        if a:
            self._click.stop()
            self.do_action(a)
        elif self.swatch_rect().contains(QPointF(pt)):
            self._click.start()

    def mouseDoubleClickEvent(self, e):
        if self._act_at(_pos(e)):
            return
        self._click.stop()
        self.owner.tile_double(self.i)

    def contextMenuEvent(self, e):
        self._click.stop()
        self.owner.tile_menu(self.i, e.globalPos())

    def keyPressEvent(self, e):
        k = e.key()
        if k in (K("Key_Return"), K("Key_Enter")):
            self.owner.apply_color(self.hex, self.i)
        elif k == K("Key_C") and not (e.modifiers() & (CtrlMod | MetaMod)):
            self.do_action("copy")
        elif k in (K("Key_Delete"), K("Key_Backspace")) and self.editable:
            self.owner.remove_color(self.i)
        elif k == K("Key_Menu") or (k == K("Key_F10") and e.modifiers() & ShiftMod):
            self.owner.tile_menu(self.i, self.mapToGlobal(QPoint(0, self.height())))
        elif k in (K("Key_Right"), K("Key_Left")):
            self.owner.focus_tile(self.i + (1 if k == K("Key_Right") else -1))
        else:
            super().keyPressEvent(e)

    def do_action(self, a):
        if a == "copy":
            self.owner.copy_text(self.hex)
            self.copied = True
            self._copied_t.start(1200)
            self.update()
        elif a == "edit":
            self.start_edit()
        elif a == "more":
            sw = self.swatch_rect()
            self.owner.tile_menu(self.i, self.mapToGlobal(QPoint(int(sw.left()), int(sw.bottom()) + 4)))

    def _uncopy(self):
        self.copied = False
        self.update()

    def start_edit(self):
        if self.editor is not None:
            return
        ed = HexEdit(self)
        ed.setProperty("cls", "tileedit")
        ed.setFont(mono_font(11))
        ed.setAlignment(AlignCenter)
        ed.setMaxLength(8)
        ed.setText(self.hex)
        ed.setGeometry(0, 65, self.TW, 18)
        self.editor = ed
        self._done = False
        ed.returnPressed.connect(lambda: self._finish(True))
        ed.editingFinished.connect(lambda: self._finish(True))
        ed.cancelled.connect(lambda: self._finish(False))
        ed.show()
        ed.setFocus()
        ed.selectAll()
        self.update()

    def _finish(self, ok):
        if self._done:
            return
        self._done = True
        text = self.editor.text() if self.editor else ""
        self.owner.commit_tile_edit(self.i, text if ok else None)


class AddTile(QtWidgets.QWidget):
    clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setFixedSize(ColorTile.TW, 100)
        self.setCursor(PointingHand)
        self.setToolTip("Add a colour")
        self.hover = False

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def mouseReleaseEvent(self, e):
        if e.button() == LeftButton:
            self.clicked.emit()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        r = QRectF(4, 6, 64, 56)
        col = QtGui.QColor(ACCENT if self.hover else LINE)
        pen = QtGui.QPen(col, 1.5)
        p.setPen(pen)
        p.setBrush(NoBrush)
        p.drawRoundedRect(r.adjusted(0.75, 0.75, -0.75, -0.75), 10, 10)
        p.drawPixmap(QPointF(r.center().x() - 9, r.center().y() - 9), icon_pixmap("plus", ACCENT if self.hover else MUTED, 18))
        p.end()


# ==========================================
# COLOUR-VISION POPUP
# ==========================================
class Strip(QtWidgets.QWidget):
    def __init__(self, colors, clashes):
        super().__init__()
        self.colors, self.clashes = colors, clashes
        self.setFixedHeight(20)
        self.setMinimumWidth(200)

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        path = QtGui.QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 5, 5)
        p.setClipPath(path)
        w = self.width() / float(max(1, len(self.colors)))
        for i, c in enumerate(self.colors):
            p.fillRect(QRectF(i * w, 0, w + 1, self.height()), QtGui.QColor(c))
            if i in self.clashes:
                p.setPen(QtGui.QPen(QtGui.QColor("#000000"), 1.5))
                p.setBrush(QtGui.QColor("#FFFFFF"))
                p.drawEllipse(QPointF(i * w + w / 2, self.height() / 2.0), 3, 3)
        p.end()


class CvdPopup(QtWidgets.QFrame):
    def __init__(self, parent, pal):
        super().__init__(parent, PopupFlag)
        self.setProperty("cls", "popup")
        self.setFixedWidth(400)
        g = QtWidgets.QGridLayout(self)
        g.setContentsMargins(12, 10, 12, 12)
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(6)
        g.addWidget(mk_label("Colour-vision check", "lbl"), 0, 0, 1, 2)
        note = mk_label("● too close to tell apart", "cap")
        note.setAlignment(AlignRight | AlignVCenter)
        g.addWidget(note, 0, 1, 1, 2)
        rows = [("normal", "Normal"), ("deutan", "Deutan"), ("protan", "Protan"), ("tritan", "Tritan")]
        for r, (k, name) in enumerate(rows, start=1):
            sim = [simulate_cvd(h, k) for h in pal]
            m, _ = min_pair(sim)
            bad = set()
            for i in range(len(sim)):
                for j in range(i + 1, len(sim)):
                    if delta_e(sim[i], sim[j]) < 6:
                        bad.update((i, j))
            col = BAD if m < 6 else (WARN if m < 10 else OK)
            g.addWidget(QtWidgets.QLabel(name), r, 0)
            g.addWidget(Strip(sim, bad), r, 1)
            de = QtWidgets.QLabel(f"ΔE {m:.0f}" if m != float("inf") else "ΔE –")
            de.setFont(mono_font(11, True))
            de.setStyleSheet(f"color:{col};")
            de.setAlignment(AlignRight | AlignVCenter)
            g.addWidget(de, r, 2)
        g.setColumnStretch(1, 1)


# ==========================================
# PYMERAX ENGINE (PyMOL Only)
# ==========================================
def _pmx_set_bg():
    cmd.set_color("pymerax_bg", [0.84, 0.84, 0.84])
    cmd.bg_color("pymerax_bg")


def _pmx_base():
    for k, v in {"orthoscopic": 1, "antialias": 2, "ray_trace_mode": 0, "ray_trace_gain": 0.12, "ray_trace_fog": 0,
                 "ray_opaque_background": 0, "depth_cue": 0, "hash_max": 300}.items():
        cmd.set(k, v)


def _pmx_lights():
    for k, v in {"ambient": 0.40, "direct": 0.40, "reflect": 0.20, "specular": 0.08, "shininess": 8,
                 "spec_direct": 0, "light_count": 8}.items():
        cmd.set(k, v)
    cmd.set("light", (-0.4, -0.3, -1.0))
    cmd.set("light2", (-0.8, -0.2, 0.2))
    cmd.set("light3", (0.6, -0.7, -0.1))


def _pmx_ao(mode, scale, smooth):
    try:
        cmd.set("ambient_occlusion_mode", mode)
        cmd.set("ambient_occlusion_scale", scale)
        cmd.set("ambient_occlusion_smooth", smooth)
    except Exception:
        pass


def _pmx_cartoon():
    cmd.hide("everything")
    cmd.show("cartoon")
    for k, v in {"cartoon_fancy_helices": 1, "cartoon_oval_length": 1.2, "cartoon_oval_width": 1.1,
                 "cartoon_sampling": 20, "cartoon_smooth_loops": 1, "cartoon_flat_sheets": 0,
                 "cartoon_highlight_color": -1}.items():
        cmd.set(k, v)
    _pmx_ao(1, 10, 8)


def _pmx_surface():
    cmd.hide("everything")
    for k, v in {"surface_quality": 1, "surface_smooth_edges": 1, "surface_solvent": 0, "transparency": 0,
                 "transparency_mode": 2, "two_sided_lighting": 1, "ambient": 0.46, "direct": 0.30, "reflect": 0.34,
                 "specular": 0.02, "shininess": 2, "ray_shadows": 1, "ray_shadow_decay_factor": 0.08,
                 "ray_shadow_decay_range": 4.5}.items():
        cmd.set(k, v)
    cmd.set("light", (-0.3, -0.2, -1.0))
    cmd.set("light2", (-1.0, 0.0, 0.4))
    cmd.set("light3", (0.8, -0.5, 0.2))
    _pmx_ao(2, 14, 14)
    cmd.show("surface", "polymer")


def _pmx_ligand():
    cmd.hide("everything")
    cmd.show("cartoon")
    cmd.show("sticks", "organic")
    cmd.set("cartoon_transparency", 0.6)
    try:
        cmd.zoom("organic", buffer=4.0, animate=-1)
    except Exception:
        pass
    for k, v in {"stick_radius": 0.18, "stick_ball": 1, "stick_ball_ratio": 1.5, "valence": 1,
                 "specular": 0.20, "shininess": 18}.items():
        cmd.set(k, v)


def pymerax_apply(mode="cartoon"):
    if ENV != "pymol":
        print("MolNympheas: PyMeraX features are only active inside PyMOL.")
        return False
    cmd.reinitialize("settings")
    mode = mode.lower().strip()
    _pmx_set_bg()
    _pmx_base()
    _pmx_lights()
    if mode == "cartoon":
        _pmx_cartoon()
    elif mode == "surface":
        _pmx_surface()
    elif mode == "publication":
        _pmx_cartoon()
        cmd.bg_color("white")
        cmd.set("ray_trace_mode", 1)
        cmd.set("ray_trace_color", "black")
        cmd.set("ray_trace_gain", 0.08)
        cmd.set("ambient", 0.55)
        cmd.set("direct", 0.25)
    elif mode == "ligand":
        _pmx_cartoon()
        _pmx_ligand()
    print(f"MolNympheas: PyMeraX [{mode.upper()}] mode applied!")
    return True


# ==========================================
# TREND GRID (one page of palette cards)
# ==========================================
class TrendGrid(QtWidgets.QWidget):
    chosen = Signal(int)
    turned = Signal(int)
    menu = Signal(int, QPoint)
    COLS, ROWS, CARD_H, GAP = 4, 3, 54, 8

    def __init__(self):
        super().__init__()
        self.items, self.current, self.hover, self.focus_i = [], None, -1, 0
        self.message = ""
        self.setFixedHeight(self.ROWS * self.CARD_H + (self.ROWS - 1) * self.GAP)
        self.setMouseTracking(True)
        self.setFocusPolicy(StrongFocus)

    def set_items(self, items, current, message=""):
        self.items, self.current, self.message = list(items), current, message
        self.hover = -1
        self.focus_i = next((i for i, it in enumerate(self.items) if it is current), 0)
        self.update()

    def card_rect(self, i):
        w = (self.width() - (self.COLS - 1) * self.GAP) / float(self.COLS)
        return QRectF((i % self.COLS) * (w + self.GAP), (i // self.COLS) * (self.CARD_H + self.GAP), w, self.CARD_H)

    def index_at(self, pt):
        return next((i for i in range(len(self.items)) if self.card_rect(i).contains(QPointF(pt))), -1)

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        if not self.items:
            p.setFont(ui_font(12))
            p.setPen(QtGui.QColor(MUTED))
            p.drawText(QRectF(self.rect()), AlignCenter, self.message)
        f = ui_font(11, WMedium)
        for i, it in enumerate(self.items):
            r = self.card_rect(i)
            cur = it is self.current
            p.setPen(QtGui.QPen(QtGui.QColor(ACCENT), 1.4) if cur or (self.hasFocus() and i == self.focus_i) else NoPen)
            p.setBrush(QtGui.QColor(ACCENT_SOFT if cur else (LINE if i == self.hover else SURFACE)))
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 9, 9)
            band = QRectF(r.left() + 7, r.top() + 7, r.width() - 14, 22)
            p.drawPixmap(band.topLeft(), gradient_pixmap(it["colors"], int(band.width()), 22, True, 5))
            p.setFont(f)
            p.setPen(QtGui.QColor(ACCENT if cur else INK))
            p.drawText(QRectF(band.left() + 1, band.bottom() + 2, band.width() - 2, 18), AlignLeft | AlignVCenter,
                       QtGui.QFontMetrics(f).elidedText(it["name"], ElideRight, int(band.width()) - 2))
        p.end()

    def mouseMoveEvent(self, e):
        i = self.index_at(_pos(e))
        if i != self.hover:
            self.hover = i
            self.setCursor(PointingHand if i >= 0 else _e(Qt, "CursorShape", "ArrowCursor"))
            it = self.items[i] if i >= 0 else None
            # names come from the web: escape them, tooltips render HTML
            self.setToolTip("" if it is None else f"<b>{esc(it['name'])}</b>" +
                            (f"<br>by {esc(it['by'])}" if it["by"] else "") + f"<br>{len(it['colors'])} colours")
            self.update()

    def leaveEvent(self, e):
        self.hover = -1
        self.update()
        super().leaveEvent(e)

    def mouseReleaseEvent(self, e):
        i = self.index_at(_pos(e))
        if i >= 0 and e.button() == LeftButton:
            self.focus_i = i
            self.chosen.emit(i)

    def contextMenuEvent(self, e):
        i = self.index_at(e.pos())
        if i >= 0:
            self.menu.emit(i, e.globalPos())

    def focusInEvent(self, e):
        self.update()
        super().focusInEvent(e)

    def focusOutEvent(self, e):
        self.update()
        super().focusOutEvent(e)

    def keyPressEvent(self, e):
        k = e.key()
        step = {K("Key_Left"): -1, K("Key_Right"): 1, K("Key_Up"): -self.COLS, K("Key_Down"): self.COLS}.get(k)
        if step and self.items:
            self.focus_i = int(clamp(self.focus_i + step, 0, len(self.items) - 1))
            self.update()
        elif k in (K("Key_PageDown"), K("Key_PageUp")):
            self.turned.emit(1 if k == K("Key_PageDown") else -1)
        elif k in (K("Key_Return"), K("Key_Enter"), K("Key_Space")) and self.focus_i < len(self.items):
            self.chosen.emit(self.focus_i)
        else:
            super().keyPressEvent(e)


# ==========================================
# SHARE CARD (one picture: structure + palette)
# ==========================================
SHARE_SIZES = [("square", "Square · 1080 × 1080", 1080, 1080), ("wide", "Wide · 1600 × 900", 1600, 900)]
SHARE_BACKS = [("scene", "As in the scene"), ("white", "White"), ("dark", "Dark")]


# ==========================================
# MATERIALS: relief and pattern computed on the mesh, no picture needed
# ==========================================
def make_materials():
    import numpy as np
    if ENV == "pymol":
        from pymol.cgo import BEGIN, TRIANGLES, COLOR, NORMAL, VERTEX, END

    MAX_TRIANGLES = 500000  # about 600 MB of memory while loading
    MOST = {"normal": 600000, "fine": 1000000}  # the same for a picture, and the size of its triangles (angstrom)
    FINEST = {"normal": .22, "fine": .15}
    RIBBON = {"fast": .3, "normal": .11, "fine": .08}  # longest edge on a cartoon (angstrom)
    DETAIL = {"fast": (0, 0), "normal": (0, 1), "fine": (1, 1)}  # surface_quality, times each triangle is split
    TEXTURES = os.path.join(os.path.expanduser("~"), ".molnympheas-beta", "textures")
    MAPS = ("color", "normal", "ao", "height")
    RELIEF = .25  # pixels of the height picture for each edge of a triangle
    SOURCE = "source.txt"  # in the folder of a texture: where its pictures came from
    PLAIN = "as it is"  # what the lights use for what has no material
    TILE = 30.0  # angstrom covered by one picture at pattern size 1

    # ------------------------------------------------------------- noise
    def rnd(i, j, k, s=0):
        h = (i * 374761393 + j * 668265263 + k * 1440662683 + s * 1274126177) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
        return ((h ^ (h >> 16)) & 0xffffff) / 16777216.0

    def noise(p, s=0):
        i = np.floor(p)
        f = p - i
        f = f * f * f * (f * (f * 6 - 15) + 10)
        i = i.astype(np.int64)
        out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                    out = out + w * rnd(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, s)
        return out

    def fbm(p, octaves=4, s=0):
        return sum(noise(p * 2 ** k + 17.3 * k, s + k) * .5 ** (k + 1) for k in range(octaves)) / (1 - .5 ** octaves)

    def step(a, b, x):
        t = np.clip((x - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    def cells(p, s=0):
        """Distances to the two nearest cell centres, and a random number for the cell."""
        i = np.floor(p).astype(np.int64)
        f1, f2, who = np.full(len(p), 9.), np.full(len(p), 9.), np.zeros(len(p))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    x, y, z = i[:, 0] + a, i[:, 1] + b, i[:, 2] + c
                    q = np.stack([x + rnd(x, y, z, s + 1), y + rnd(x, y, z, s + 2), z + rnd(x, y, z, s + 3)], 1)
                    d = np.linalg.norm(q - p, axis=1)
                    near = d < f1
                    f2 = np.where(near, f1, np.minimum(f2, d))
                    f1 = np.where(near, d, f1)
                    who = np.where(near, rnd(x, y, z, s + 4), who)
        return f1, f2, who

    # --------------------------------------------------------- materials
    # position (angstrom) -> relief (angstrom), brightness, share of the second colour (or None)
    def clay(p):
        n = fbm(p * .45, 3, 3)
        prints = np.sin(7.5 * (p[:, 1] * .8 + p[:, 0] * .5 + 6.6 * fbm(p * .22, 2, 8)))
        m = step(.40, .58, noise(p * .16, 12))
        return .75 * n + .075 * prints * m + .05 * noise(p * 3.2), .90 + .34 * (n - .5) + .06 * prints * m, None

    def leather(p):
        w = p + .45 * np.stack([noise(p * .7, k) for k in (5, 6, 7)], 1)
        f1, f2, who = cells(w / 1.35)
        e = step(0, .34, f2 - f1)
        return .13 * e + .03 * noise(p * 3, 30), .56 + .38 * e + .08 * (who - .5) * e + .26 * (fbm(p * .3, 2, 20) - .5), None

    def brick(p):
        q = p + .12 * np.stack([noise(p * 1.3, k) - .5 for k in (1, 2, 3)], 1)
        hi, wi = 2.7, 6.2
        r = np.floor(q[:, 1] / hi)
        y, x, z = q[:, 1] / hi - r, q[:, 0] / wi + .5 * (r % 2), q[:, 2] / wi + .5 * (r % 2)
        ix, iz = np.floor(x), np.floor(z)
        x, z = x - ix, z - iz
        e = step(.2, .42, np.minimum.reduce([np.minimum(y, 1 - y) * hi, np.minimum(x, 1 - x) * wi, np.minimum(z, 1 - z) * wi]))
        n = fbm(p * 1.6, 3)
        tint = rnd(ix.astype(np.int64), r.astype(np.int64), iz.astype(np.int64))
        return .5 * e + .16 * n * e, .82 + .36 * (tint - .5) + .35 * (n - .5), 1 - e

    def wood(p):
        r = np.hypot(p[:, 0] + 1.5 * noise(p * .12, 1), p[:, 2] * .9 + 1.5 * noise(p * .12, 2))
        g = (r * .75 + .9 * noise(p * np.array([.25, .06, .25]), 4)) % 1
        ring = step(0, .75, g) * (1 - step(.88, 1, g))
        fibre = noise(p * np.array([4, .35, 4]), 6)
        return .1 * ring + .1 * fibre, 1.0 - .42 * ring + .16 * (fibre - .5), None

    def marble(p):
        v = np.abs(np.sin(.42 * (p[:, 0] + .6 * p[:, 1]) + 5.5 * fbm(p * .17, 4, 2)))
        fine = np.abs(np.sin(.9 * (p[:, 1] - .5 * p[:, 2]) + 7 * fbm(p * .25, 3, 9)))
        vein = np.clip((1 - step(0, .22, v)) + .4 * (1 - step(0, .10, fine)), 0, 1)
        return 0 * v, 1.0 - .55 * vein + .10 * (fbm(p * .3, 2, 5) - .5), .55 * (1 - vein)

    # name: (function, second colour, shine)
    MATERIALS = {"clay": (clay, None, .05), "leather": (leather, None, .35), "brick": (brick, (.88, .85, .80), .05),
                 "wood": (wood, None, .15), "marble": (marble, (.97, .96, .94), .6)}

    # -------------------------------------------------------------- mesh
    def hidden(name):
        """A name PyMOL has never seen: 3.1.8 loses a selection that is deleted, then made again with the same name."""
        n = pymol.__dict__["_mn_serial"] = max(pymol.__dict__.get("_mn_serial", 0) + 1, int(time.time()))
        return f"_mn_{name}__{n}"

    def export_mesh(sel, rep, quality, solids=False):
        """Triangles of a representation, in the coordinates of the structure. solids: its spheres and cylinders instead."""
        view = cmd.get_view()
        parts = {hidden("tmp"): sel}
        if rep == "cartoon":  # one copy for each object: chains of the same name would be mixed into one ribbon
            parts = {f"{hidden('tmp')}_{k}": f"({sel}) and model {x}" for k, x in enumerate(cmd.get_object_list(sel) or [])} or parts
        shown = cmd.get_names("all", enabled_only=1)
        zoom, still = cmd.get("auto_zoom"), cmd.get("suspend_updates")
        try:
            cmd.set("suspend_updates", 1)
            cmd.set("auto_zoom", 0)
            cmd.disable("all")
            for tmp, part in parts.items():
                cmd.delete(tmp)
                cmd.create(tmp, part, cmd.get_state(), 1, zoom=0, quiet=1)
                cmd.enable(tmp)
                cmd.hide("everything", tmp)
                cmd.set("surface_quality", quality, tmp)
                if rep == "cartoon":
                    cmd.set("cartoon_sampling", 10, tmp)
                cmd.show(rep, tmp)
            flat = list(view)
            flat[:11] = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0]
            cmd.set_view(flat)
            origin = np.array(cmd.get_view()[12:15])
            cmd.set("suspend_updates", 0)
            text = cmd.get_povray()[1] if solids else cmd.get_mtl_obj()[1]
            cmd.set("suspend_updates", 1)
        finally:
            for tmp in parts:
                cmd.delete(tmp)
            for name in shown:
                cmd.enable(name)
            cmd.set_view(view)
            cmd.set("auto_zoom", zoom)
            cmd.set("suspend_updates", still)
        if solids:
            shift, num = origin - np.array(flat[9:12]), r"<([^>]*)>,\s*"
            balls = re.findall(r"sphere\{" + num + r"([\d.eE+-]+)", text)
            rods = re.findall(r"cylinder\{" + num + num + r"([\d.eE+-]+)", text)
            table = [np.array([[float(v) for part in x for v in part.split(",")] for x in rows], float).reshape(-1, wide)
                     for rows, wide in ((balls, 4), (rods, 7))]
            table[0][:, :3] += shift
            table[1][:, :3] += shift
            table[1][:, 3:6] += shift
            return table
        if "\nf " not in text:
            raise ValueError(f"nothing to draw as {rep} in this selection")
        # each triangle is three "v" lines, three "vn" lines and one "f" line
        text = re.sub(r"(?m)^(?:f .*|vn|v)", "", text)
        flat = np.array(text.split(), np.float32).reshape(-1, 6, 3)
        v, n = flat[:, :3] + origin.astype(np.float32), flat[:, 3:]
        # every second triangle of a ribbon is turned over: on screen PyMOL lights it from behind, so it is black
        over = (np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) * n.sum(1)).sum(1) < 0
        v[over], n[over] = v[over][:, ::-1], n[over][:, ::-1]
        return v, n

    def nearest(points, atoms, cell=8.0, reach=6.0):
        """Index of the nearest atom for each point: box by box, then everywhere for the few far away."""
        points, atoms = points.astype(np.float32), atoms.astype(np.float32)
        near = np.empty(len(points), int)

        def search(rows_, pool):
            q, sq = atoms[pool], (atoms[pool] ** 2).sum(1)
            far = []
            for i in range(0, len(rows_), 4000):
                part = rows_[i:i + 4000]
                d = sq - 2 * points[part] @ q.T
                k = d.argmin(1)
                near[part] = pool[k]
                d2 = d[np.arange(len(part)), k] + (points[part] ** 2).sum(1)
                far.append(part[d2 > (reach - .1) ** 2])
            return np.concatenate(far)

        box = np.floor(points / cell).astype(np.int64)
        boxes, group = np.unique(box, axis=0, return_inverse=True)
        group = group.ravel()
        order = np.argsort(group, kind="stable")
        left = []
        for g, part in enumerate(np.split(order, np.cumsum(np.bincount(group))[:-1])):
            low = boxes[g] * cell
            pool = np.flatnonzero(((atoms > low - reach) & (atoms < low + cell + reach)).all(1))
            left.append(search(part, pool) if len(pool) else part)
        left = np.concatenate(left)
        if len(left):
            search(left, np.arange(len(atoms)))
        return near

    def atom_pick(sel, rep):
        pick = f"({sel}) and name CA+P" if rep == "cartoon" else sel
        return pick if cmd.count_atoms(pick) else sel

    def atom_colours(pick, state):
        idx = []
        cmd.iterate_state(state, pick, "idx.append(color)", space={"idx": idx})
        table = {i: cmd.get_color_tuple(int(i)) for i in set(idx)}
        return np.array([table[i] for i in idx])

    def split(a):
        """Each triangle becomes four."""
        m = [(a[:, i] + a[:, (i + 1) % 3]) / 2 for i in range(3)]
        return np.concatenate([np.stack(t, 1) for t in ((a[:, 0], m[0], m[2]), (m[0], a[:, 1], m[1]),
                                                        (m[2], m[1], a[:, 2]), (m[0], m[1], m[2]))])

    def split_by(a, k):
        """Each triangle becomes k x k."""
        a0, a1, a2 = a[:, 0], a[:, 1], a[:, 2]

        def at(i, j):
            return (a0 * (k - i - j) + a1 * i + a2 * j) / k
        up = [(at(i, j), at(i + 1, j), at(i, j + 1)) for i in range(k) for j in range(k - i)]
        down = [(at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for i in range(k - 1) for j in range(k - 1 - i)]
        return np.concatenate([np.stack(t, 1) for t in up + down])

    def slices(rows, wide):
        """How to cut a triangle whose first corner is the tip: rows from the tip to its short side, cut in "wide" at the end.
        Weights of the three corners, for each corner of each small triangle."""
        def at(i, k, parts):
            down, across = i / rows, k / parts if parts else 0
            return 1 - down, down * (1 - across), down * across
        out, above = [], 0
        for i in range(1, rows + 1):
            here, a, b = max(1, -(-wide * i // rows)), 0, 0
            while a < above or b < here:  # go along both lines at the same pace
                if b < here and (a == above or (b + 1) * above <= (a + 1) * here):
                    out.append((at(i - 1, a, above), at(i, b, here), at(i, b + 1, here)))
                    b += 1
                else:
                    out.append((at(i - 1, a, above), at(i, b, here), at(i - 1, a + 1, above)))
                    a += 1
            above = here
        return np.array(out, np.float32)

    def refine(v, n, longest, most):
        """Small, regular triangles for a ribbon. PyMOL draws the flat of a fancy helix with slivers as long as the ribbon is
        wide, and spends most of its triangles on the thin rims: those are hardly cut. The shape itself does not change."""
        side = np.linalg.norm(v[:, [2, 0, 1]] - v[:, [1, 2, 0]], axis=2)  # facing each corner
        tip = side.argmin(1)
        turn = (tip[:, None] + np.arange(3)) % 3
        line = np.arange(len(v))[:, None]
        v, n, side = v[line, turn], n[line, turn], side[line, turn]
        long_, short = side.max(1), side[:, 0]
        rim = (short < .2) & (long_ < 1)
        shapes = {}
        while True:
            step = np.where(rim, 2.5 * longest, longest)
            rows = np.clip(np.ceil(long_ / step - .05), 1, 60).astype(int)
            wide = np.minimum(np.clip(np.ceil(short / step - .05), 1, 60).astype(int), rows)
            kinds, which = np.unique(rows * 100 + wide, return_inverse=True)
            for k in kinds:
                if k not in shapes:
                    shapes[k] = slices(int(k) // 100, int(k) % 100)
            if len(kinds) == 1 and kinds[0] == 101 or sum(len(shapes[k]) * c for k, c in zip(kinds, np.bincount(which.ravel()))) <= most:
                break
            longest *= 1.05  # a large structure gets larger triangles
        out = [[], []]
        for i, k in enumerate(kinds):
            these = which.ravel() == i
            for x, y in zip(out, (v, n)):
                x.append(np.einsum("sck,tkd->tscd", shapes[k], y[these].astype(np.float32)).reshape(-1, 3, 3))
        return np.concatenate(out[0]), np.concatenate(out[1])

    def join(v, n):
        """Vertices shared by several triangles: each one once, and the index of each corner."""
        q = np.round(np.concatenate([v.reshape(-1, 3), n.reshape(-1, 3)], 1) * [2000, 2000, 2000, 500, 500, 500]).astype(np.int64)
        odd = np.array([73856093, 19349663, 83492791, 49979687, 86028121, 67867967], np.int64) * 1000003
        with np.errstate(over="ignore"):
            key = (q * odd).sum(1)
            key ^= key >> 29
        _, first, back = np.unique(key, return_index=True, return_inverse=True)
        return v.reshape(-1, 3)[first], n.reshape(-1, 3)[first], back.ravel()

    def slopes(p, h, back):
        """Slope of the relief at each vertex, from the triangles around it."""
        t = back.reshape(-1, 3)
        a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
        up = np.cross(b - a, c - a)
        size = np.maximum(np.linalg.norm(up, axis=1), 1e-9)
        g = h[t[:, 0], None] * (c - b) + h[t[:, 1], None] * (a - c) + h[t[:, 2], None] * (b - a)
        g = np.cross(up / size[:, None], g)
        area = np.maximum(np.bincount(back, np.repeat(size, 3), len(p)), 1e-9)
        return np.stack([np.bincount(back, np.repeat(g[:, k], 3), len(p)) / area for k in range(3)], 1)

    PROJECTIONS = ("box", "spherical", "cylindrical", "planar")

    def frame_of(v, projection, axes=None):
        """Centre, axes (right, up, towards the viewer) and half sizes of the target, seen from the camera."""
        if axes is None:
            view = cmd.get_view()
            axes = np.array([[view[k], view[k + 3], view[k + 6]] for k in range(3)])
        q = v.reshape(-1, 3) @ axes.T
        low, high = q.min(0), q.max(0)
        return {"kind": projection, "axes": axes, "middle": (low + high) / 2, "half": np.maximum((high - low) / 2, 1)}

    def unroll(p, n, frame):
        """Position on the sphere, cylinder or plane in angstrom, its full width and height, and its two directions."""
        q = p @ frame["axes"].T - frame["middle"]
        half = frame["half"]
        if frame["kind"] == "planar":
            right, up = np.array([1., 0, 0]), np.array([0, 1., 0])
            a, b, wide, high = q[:, 0], q[:, 1], 2 * half[0], 2 * half[1]
            eu, ev = np.repeat(right[None], len(p), 0), np.repeat(up[None], len(p), 0)
        else:
            turn = np.arctan2(q[:, 0], q[:, 2])  # 0 faces the viewer, the seam is at the back
            zero = np.zeros(len(p))
            eu = np.stack([np.cos(turn), zero, -np.sin(turn)], 1)
            if frame["kind"] == "cylindrical":
                radius = float(half[[0, 2]].mean())
                b, high, ev = q[:, 1], 2 * half[1], np.repeat(np.array([[0, 1., 0]]), len(p), 0)
            else:
                radius = float(half.mean())
                lift = np.arctan2(q[:, 1], np.hypot(q[:, 0], q[:, 2]))
                b, high = lift * radius, np.pi * radius
                ev = np.stack([-np.sin(lift) * np.sin(turn), np.cos(lift), -np.sin(lift) * np.cos(turn)], 1)
            a, wide = turn * radius, 2 * np.pi * radius
        return a, b, wide, high, eu @ frame["axes"], ev @ frame["axes"]

    def sculpt(v, n, kind, size, move, frame=None):
        """Points, normals, brightness, second-colour share and own colour of each vertex, plus the triangles."""
        p, n, back = join(v, n)
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        own, tilt, mix = None, 0, None
        if kind == PLAIN:
            h, light = np.zeros(len(p)), np.ones(len(p))
        elif kind in MATERIALS:
            where = p.astype(np.float64)
            if frame:  # a flat sheet of the material, wrapped around the target
                a, b = unroll(where, n, frame)[:2]
                where = np.stack([a, b, np.full(len(p), 1.55 * size)], 1)
            h, light, mix = MATERIALS[kind][0](where / size)
        else:
            long_ = np.linalg.norm(v[:, 0] - v[:, 1], axis=1)
            edge = float(np.median(long_))
            if ENV == "pymol" and not move:  # the many tiny triangles on the rims of a ribbon do not count
                area = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)
                edge = float((long_ * area).sum() / max(area.sum(), 1e-9))
            h, light, own, tilt = picture(p, n, kind, size, edge, frame, 3)
        slope = slopes(p, h * size, back) - tilt
        slope -= (slope * n).sum(1, keepdims=True) * n
        slope /= np.maximum(1, np.linalg.norm(slope, axis=1, keepdims=True) / 1.6)
        bent = n - slope
        bent /= np.linalg.norm(bent, axis=1, keepdims=True)
        out = p + n * ((h - h.mean()) * size)[:, None] if move else p  # moving a ribbon would open cracks
        return p, out, bent, light, mix, own, back

    # ---------------------------------------------------------- pictures
    ROLES = (("normal", r"normal|nrm|_nor?(?![a-z])|nor_"), ("rough", r"rough|gloss|smooth"), ("metal", r"metal(lic|ness|ic)|_met"),
             ("ao", r"(?<![a-z])ao(?![a-z])|ambient|occlusion|occ(?![a-z])"), ("height", r"height|disp|bump"),
             ("opacity", r"opacity|alpha|mask"), ("color", r"albedo|base.?colou?r|diff|colou?r|(?<![a-z])col(?![a-z])"))

    def role_of(name, image):
        """What a picture of a texture set is for: from its name, else from its colours."""
        stem = os.path.splitext(os.path.basename(name))[0].lower()
        for role, words in ROLES:
            if re.search(words, stem):
                return role
        a = np.asarray(image.resize((64, 64)), float).reshape(-1, 3)
        mean = a.mean(0)
        if mean[2] > 200 and abs(mean[0] - 128) < 25 and abs(mean[1] - 128) < 25:
            return "normal"
        return "color" if np.abs(a - a.mean(1, keepdims=True)).mean() > 2 else "grey"

    def as_rgb(im):
        """8-bit colours. Height maps often have 16 bits, which PIL would cut to plain white."""
        from PIL import Image
        if im.mode.startswith("I") or im.mode == "F":
            a = np.asarray(im, np.float32)
            top = float(a.max())
            a = a * (255 if top <= 1 and im.mode == "F" else 1 if top <= 255 else 255 / 65535)
            im = Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))
        return im.convert("RGB")

    def add_texture(files, name=""):
        """Copy the useful pictures of a texture set to the library. Returns its name and what each file was taken for."""
        from PIL import Image
        got, found = {}, []
        for path in files:
            with Image.open(path) as im:
                im = as_rgb(im)
            role = role_of(path, im)
            found.append((os.path.basename(path), role))
            if role in ("color", "normal", "ao", "height"):
                got.setdefault(role, im)
        if not got and len(files) == 1:  # one grey photograph is a texture too
            got["color"], found = im, [(found[0][0], "color")]
        if not got:
            raise ValueError("no colour, normal, AO or height picture was recognised")
        stem = name or os.path.splitext(os.path.basename(
            next((f for f, (_, role) in zip(files, found) if role == "color"), files[0])))[0]
        stem = re.sub(r"(?i)[ _-]*(albedo|base[ _-]?colou?r|diffuse|diff|colou?r|normal\w*|ao|height|(1|2|4|8)k|jpg|png)(?![a-z])", "", stem)
        stem = re.sub(r"[^\w -]+", "", stem).strip(" _-")[:24]
        stem = stem if re.search(r"[^\W\d_]", stem) else f"Texture {stem}".strip()
        label, k = stem, 2
        while label.lower() in MATERIALS or label.lower() == "none" or os.path.exists(os.path.join(TEXTURES, label)):
            label, k = f"{stem} {k}", k + 1
        os.makedirs(os.path.join(TEXTURES, label))
        for role, im in got.items():
            im.thumbnail((2048, 2048))  # ChimeraX shows all of it
            im.save(os.path.join(TEXTURES, label, role + ".png"))
        return label, found

    def add_folder(folder):
        """Add the texture set of a folder, or find it again if it is already in the library."""
        folder = os.path.realpath(folder)
        name = re.sub(r"[^\w -]+", "", os.path.basename(folder)).strip()[:24]
        for label in textures():  # by its folder, not its name: two folders may have the same one
            if source_of(label) == folder:
                return label
        if name in textures() and not source_of(name):  # added before the folders were noted
            return name
        files = [os.path.join(folder, f) for f in sorted(os.listdir(folder))
                 if not f.startswith(".") and re.search(r"(?i)\.(png|jpe?g|webp|tiff?|bmp)$", f)]
        if not files:
            raise ValueError(f"no picture in {folder}")
        label = add_texture(files, name)[0]
        with open(os.path.join(TEXTURES, label, SOURCE), "w", encoding="utf-8") as f:
            f.write(folder)
        return label

    def source_of(label):
        """The folder a texture came from, or nothing."""
        try:
            with open(os.path.join(TEXTURES, label, SOURCE), encoding="utf-8") as f:
                return f.read()
        except OSError:
            return ""

    def textures():
        try:
            return sorted(d for d in os.listdir(TEXTURES) if os.path.isdir(os.path.join(TEXTURES, d)))
        except OSError:
            return []

    def forget_texture(name):
        """Delete a texture from the library (the pictures it came from are not touched)."""
        folder = os.path.join(TEXTURES, name)
        for file in ("color.png", "normal.png", "ao.png", "height.png", SOURCE):
            if os.path.exists(os.path.join(folder, file)):
                os.remove(os.path.join(folder, file))
        os.rmdir(folder)

    def pack_texture(name):
        """The pictures of a texture, to travel in a session file."""
        out = {}
        for role in MAPS:
            try:
                with open(os.path.join(TEXTURES, name, role + ".png"), "rb") as f:
                    out[role] = f.read()
            except OSError:
                pass
        return out

    def unpack_texture(name, files):
        """Put the texture of a session file in the library, unless it is there already. Returns its name here."""
        import io
        from PIL import Image
        stem = re.sub(r"[^\w -]+", "", str(name)).strip()[:24] or "texture"
        files = {role: data for role, data in files.items() if role in MAPS}
        if not files:
            raise ValueError("it has no picture")
        for data in files.values():
            with Image.open(io.BytesIO(data)) as im:
                im.verify()
        label, k = stem, 2
        while os.path.exists(os.path.join(TEXTURES, label)) or label.lower() in list(MATERIALS) + ["none"]:
            if pack_texture(label) == files:
                return label
            label, k = f"{stem} {k}", k + 1
        os.makedirs(os.path.join(TEXTURES, label))
        for role, data in files.items():
            with open(os.path.join(TEXTURES, label, role + ".png"), "wb") as f:
                f.write(data)
        return label

    def sheet(frame, size, wide, high, shape):
        """Width and height in angstrom of one copy of the picture. At size 1 the target wears it once."""
        if frame["kind"] != "planar":
            return wide / max(1, round(1 / size)), high / max(1, round(1 / size))  # whole turns, so that both ends meet
        tile = max(wide, high * shape[1] / shape[0]) * size  # keep the proportions and cover everything
        return tile, tile * shape[0] / shape[1]

    def grade(own):
        """Brightness alone, and colours made for a protein: pictures meant for a renderer are often dark and dull."""
        grey = own @ np.array([.30, .59, .11], np.float32)
        mean, spread = float(grey.mean()), max(float(grey.std()), 1e-3)
        light = np.clip(.88 + (grey - mean) * min(.17 / spread, 14), .35, 1.25)
        flat = own.mean(0)
        own = (flat + (own - flat) * np.clip(.10 / spread, 1, 2.2)) * np.clip(.42 / max(mean, 1e-3), .8, 1.7)
        return light, np.clip(own, 0, 1)

    def read_maps(name, width=None):
        """The pictures of a texture, no wider than asked."""
        from PIL import Image
        maps = {}
        for role in ("color", "normal", "ao", "height"):
            path = os.path.join(TEXTURES, name, role + ".png")
            if os.path.exists(path):
                with Image.open(path) as im:
                    im = im.convert("RGB")
                    if width and im.width > width:  # finer than the mesh would only give noise
                        im = im.resize((width, max(1, round(width * im.height / im.width))), Image.BOX)
                    maps[role] = np.asarray(im, np.float32) / 255
        if not maps:
            raise ValueError(f"the pictures of '{name}' are missing")
        return maps

    def picture(p, n, name, size, edge, frame=None, sharp=3):
        """Project the pictures of a texture along the three axes and blend: no unwrapping, no seams."""
        tile = TILE * size
        if frame:
            a_, b_, wide, high, eu, ev = unroll(p, n, frame)
            tile = sheet(frame, size, wide, high, (1, 1))[0]
        weight = np.abs(n) ** 4
        weight /= weight.sum(1, keepdims=True)
        sharp = sharp if ENV == "pymol" else 1.3  # PyMOL has one colour for each vertex: keep the grain of the picture
        maps = read_maps(name, int(np.clip(sharp * tile / max(edge, 1e-3), 32, 1024)))

        def look(a, u, v):
            hh, ww = a.shape[:2]
            x, y = (u % 1) * ww, (v % 1) * hh * 1.0
            i, j = np.floor(x).astype(int), np.floor(y).astype(int)
            fx, fy = (x - i)[:, None], (y - j)[:, None]
            i, j, i1, j1 = i % ww, j % hh, (i + 1) % ww, (j + 1) % hh
            return (a[j, i] * (1 - fx) + a[j, i1] * fx) * (1 - fy) + (a[j1, i] * (1 - fx) + a[j1, i1] * fx) * fy

        axes = ((0, 2, 1), (1, 0, 2), (2, 0, 1))  # projection axis, picture x, picture y (up)
        spot = [(p[:, a] / tile + .37 * k, -p[:, b] / tile + .61 * k) for k, a, b in axes]

        if frame:
            tile, tall = sheet(frame, size, wide, high, next(iter(maps.values())).shape)
            flat_uv = (a_ / tile + .5, .5 - b_ / tall)

        def blend(a):
            if frame:
                return look(a, *flat_uv)
            return sum(look(a, *spot[k]) * weight[:, k:k + 1] for k in range(3))

        own = blend(maps["color"]) if "color" in maps else np.full((len(p), 3), .8, np.float32)
        shade_ = blend(maps["ao"])[:, 0] if "ao" in maps else np.ones(len(p), np.float32)
        own = own * shade_[:, None]
        grey = own @ np.array([.30, .59, .11], np.float32)
        mean, spread = float(grey.mean()), max(float(grey.std()), 1e-3)
        light, own = grade(own)
        tilt, h = 0, np.zeros(len(p))
        if "height" in maps:
            # a bump needs a few triangles: finer ones (the threads of a fabric) would come out as spikes
            whole = max(float(maps["height"][:, :, 0].std()), .02)
            h = blend(read_maps(name, int(np.clip(RELIEF * tile / max(edge, 1e-3), 8, 1024)))["height"])[:, 0].astype(float)
            h = .22 * (h - h.mean()) / whole
        else:  # the colours tell where the relief is
            h = .11 * np.clip((grey - mean) / max(spread, .012), -2.5, 2.5)
        if "normal" in maps:
            nm = maps["normal"][:, :, :2] * 2 - 1
            nm = nm - nm.mean((0, 1))
            nm = nm * min(.34 / max(float(nm.std()), 1e-4), 14)  # small on a protein, so it needs a push
            tilt = np.zeros((len(p), 3))
            if frame:
                t = look(nm, *flat_uv)
                tilt = t[:, :1] * eu + t[:, 1:] * ev
            for k, a, b in axes if not frame else ():
                t = look(nm, *spot[k]) * weight[:, k:k + 1]
                tilt[:, a] += t[:, 0]
                tilt[:, b] += t[:, 1]
        return h, light, own, tilt

    def tint(rgb, light, mix, kind, own=None):
        if own is not None:
            return np.clip(own, 0, 1)
        c = rgb * light[:, None]
        if mix is not None:
            c = c * (1 - mix[:, None]) + np.asarray(MATERIALS[kind][1]) * mix[:, None]
        return np.clip(c / np.maximum(c.max(1, keepdims=True), 1), 0, 1)  # too bright: keep the hue

    def swatch(kind, px=96):
        """A small lit sample of the material: function(rgb) -> px x px x 3 bytes."""
        a = np.linspace(-1, 1, px)
        x_, y_ = np.meshgrid(a, -a)
        z_ = np.sqrt(np.clip(1.25 - .5 * (x_ ** 2 + y_ ** 2), 0, None))
        n = np.stack([x_ * .5, y_ * .5, z_], -1).reshape(-1, 3)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        wide = 6.5 if kind in MATERIALS else 13
        p = np.stack([x_ * wide, y_ * wide, z_ * .4], -1).reshape(-1, 3) + np.array([31.7, 31.7, 32.2])
        i = np.arange(px * px).reshape(px, px)
        t = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3),
                            np.stack([i[1:, 1:], i[:-1, 1:], i[1:, :-1]], -1).reshape(-1, 3)])
        _, _, bent, light, mix, own, back = sculpt(p[t], n[t], kind, 1.0, False)
        where = np.empty(px * px, int)
        where[t.ravel()] = back
        lit = np.clip(bent @ np.array([-.45, .55, .70]), 0, 1)
        shine = (MATERIALS[kind][2] if kind in MATERIALS else .15) * np.clip(bent @ np.array([-.25, .32, .91]), 0, 1) ** 40

        def paint(rgb, palette=False):
            c = tint(np.repeat(np.asarray(rgb, float)[None], len(light), 0), light, mix, kind, None if palette else own)
            c = c * (.40 + .75 * lit)[:, None] + shine[:, None]
            return (np.clip(c, 0, 1)[where].reshape(px, px, 3) * 255).astype(np.uint8)
        return paint

    # ------------------------------------------------------------ lights
    LAMPS = {"panel": "Panel", "disc": "Disc", "point": "Point", "sun": "Sun"}
    GAIN = 2.0  # a brightly lit place can be twice as bright as its own colour
    CLOSE = 1.15  # a lamp stays outside the molecule, whose radius is 1

    def lamp(kind="panel", x=-1.7, y=1.4, z=1.0, size=1.2, power=100, color="#FFDCB4"):
        """One lamp. Place and size in radii of the molecule: x to the right, y up, z towards the viewer."""
        x, y, z = (min(max(float(a), -20), 20) for a in (x, y, z))
        far = math.sqrt(x * x + y * y + z * z)
        if far < CLOSE:
            x, y, z = (x * CLOSE / far, y * CLOSE / far, z * CLOSE / far) if far > 1e-3 else (0, 0, CLOSE)
        return {"kind": kind if kind in LAMPS else "panel", "x": x, "y": y, "z": z, "size": min(max(float(size), 0), 4),
                "power": min(max(float(power), 0), 400), "color": norm_hex(str(color)) or "#FFFFFF"}

    PRESETS = {
        "Three-point": (35, [lamp(), lamp("panel", 2.2, .3, 1.6, 2.0, 35, "#CFE0FF"), lamp("point", 1.0, 1.4, -1.9, 0, 110, "#FFFFFF")]),
        "Window": (30, [lamp("panel", -2.4, .8, .4, 2.6, 150, "#EAF2FF")]),
        "Rim": (34, [lamp("panel", -1.7, .9, -1.5, .8, 230, "#FFE7C8"), lamp("panel", 1.8, .5, -1.4, .8, 230, "#BBD6FF")]),
        "Dramatic": (12, [lamp("disc", -1.6, 2.0, .7, .15, 150, "#FFF1DC")]),
        "Sunset": (32, [lamp("sun", -2.2, .7, .8, .5, 95, "#FF9A4D"), lamp("panel", 2.0, 1.2, .4, 2.2, 45, "#6F8CFF")]),
        "Neon": (16, [lamp("panel", -2.0, .3, .7, .8, 130, "#FF2FA0"), lamp("panel", 2.0, .4, .5, .8, 140, "#19C8FF")]),
    }

    def ball(level):
        """A sphere of radius 1: triangles."""
        g = (1 + 5 ** .5) / 2
        p = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g),
                      (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)])
        t = p[np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
                        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])]
        for _ in range(level):
            t = split(t / np.linalg.norm(t, axis=2, keepdims=True))
        return t / np.linalg.norm(t, axis=2, keepdims=True)

    def tube(cuts, sides=16):
        """A cylinder of radius 1 along z, open at both ends: triangles. cuts: the heights of its rings."""
        turn = np.arange(sides + 1) * 2 * np.pi / sides
        ring = np.stack([np.cos(turn), np.sin(turn), np.zeros(sides + 1)], 1)
        out = []
        for lo, hi in zip(cuts, cuts[1:]):
            p, q = ring + [0, 0, lo], ring + [0, 0, hi]
            out += [np.stack([p[:-1], p[1:], q[1:]], 1), np.stack([p[:-1], q[1:], q[:-1]], 1)]
        return np.concatenate(out)

    def flat_normals(p, t):
        """Normals of the shape alone, without the relief of a picture."""
        out = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        out = np.stack([np.bincount(t.ravel(), np.repeat(out[:, k], 3), len(p)) for k in range(3)], 1)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)

    def shadow(lifted, cast, source, middle, radius, sun):
        """Share of the light, 0 to 1, that reaches each point: a depth picture taken from the lamp."""
        wide = 420
        d = middle - source
        dist = float(np.linalg.norm(d))
        d = d / dist
        a = np.cross(d, np.array([0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0], np.float32))
        a = a / np.linalg.norm(a)
        b = np.cross(d, a)

        def look(q):
            q = q - source
            z = q @ d
            by = radius if sun else np.maximum(z, .025 * dist) * (radius / math.sqrt(max(dist ** 2 - radius ** 2, .09 * radius ** 2)))
            return ((q @ a) / by * .5 + .5) * wide, ((q @ b) / by * .5 + .5) * wide, z
        x, y, z = look(cast)
        depth = np.full(wide * wide, np.inf, np.float32)
        np.minimum.at(depth, np.clip(y.astype(np.int64), 0, wide - 1) * wide + np.clip(x.astype(np.int64), 0, wide - 1), z)
        x, y, z = look(lifted)
        x, y, z = x - .5, y - .5, z - .45
        i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        fx, fy = x - i, y - j
        lit = np.zeros(len(lifted), np.float32)
        for di, wx in ((0, 1 - fx), (1, fx)):
            for dj, wy in ((0, 1 - fy), (1, fy)):
                lit += (z < depth[np.clip(j + dj, 0, wide - 1) * wide + np.clip(i + di, 0, wide - 1)]) * wx * wy
        return lit

    def spots(x, axes, middle, radius, count):
        """The points a lamp shines from, and the way it faces."""
        centre = middle + radius * (x["x"] * axes[0] + x["y"] * axes[1] + x["z"] * axes[2])
        d = (middle - centre) / np.linalg.norm(middle - centre)
        if x["kind"] == "sun":  # far away: only its direction counts
            centre = middle - d * 2 * radius
        size = radius * x["size"] * (.35 if x["kind"] == "sun" else 1)
        if x["kind"] == "point" or size <= 0:
            return centre[None], d
        a = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])
        a /= np.linalg.norm(a)
        k = np.arange(count) + .5
        if x["kind"] == "panel":
            u, v = k / count - .5, (k * .6180339887) % 1 - .5
        else:
            u, v = np.sqrt(k / count) * .5 * np.cos(k * 2.39996), np.sqrt(k / count) * .5 * np.sin(k * 2.39996)
        return centre + size * (u[:, None] * a + v[:, None] * np.cross(d, a)), d

    def shine_on(parts, lights, eye, kept):
        """What each point receives, as a factor of its colour. parts: points, normals, normals of the shape, opaque or not."""
        from concurrent.futures import ThreadPoolExecutor
        p, n, smooth = (np.concatenate([x[k] for x in parts]).astype(np.float32) for k in range(3))
        cast = np.concatenate([x[0] for x in parts if x[3]] or [x[0] for x in parts]).astype(np.float32)
        low, high = p.min(0), p.max(0)
        middle = (low + high) / 2
        radius = float(np.sqrt(((p - middle) ** 2).sum(1).max())) * 1.02
        lifted, eye = p + smooth * np.float32(.35), np.asarray(eye, np.float32)
        axes, count = np.array(lights["axes"], np.float64), 48 if len(p) < 400000 else 24
        see = np.zeros((len(p), 3), np.float32)
        with ThreadPoolExecutor(max(2, min(8, (os.cpu_count() or 4) - 2))) as pool:
            fill = .5 * (lights["ambient"] / 100) ** 2
            if fill > 0:
                key = (len(p), len(cast), float(p[::97].sum()), float(n[::89].sum()), float(cast[::83].sum()))
                if kept.get("sky", (None,))[0] != key:  # does not depend on the lamps: kept from one setting to the next
                    k = np.arange(count) + .5
                    h, t = 1 - 2 * k / count, k * math.pi * (1 + math.sqrt(5))
                    sky = np.stack([np.sqrt(1 - h * h) * np.cos(t), h, np.sqrt(1 - h * h) * np.sin(t)], 1).astype(np.float32)

                    def dome(d):
                        c = np.maximum(n @ d, 0)
                        return c, c * shadow(lifted, cast, middle + d * 2 * radius, middle, radius, True)
                    total, seen = np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
                    for c, open_ in pool.map(dome, sky):
                        total += c
                        seen += open_
                    kept["sky"] = key, seen / np.maximum(total, 1e-6)
                see += np.float32(fill) * kept["sky"][1][:, None]
            for x in lights["lamps"]:
                if x["power"] <= 0:
                    continue
                places, d = spots(x, axes, middle, radius, count)
                d, sun = d.astype(np.float32), x["kind"] == "sun"

                def one(spot):
                    if sun:
                        to = np.broadcast_to((middle - spot) / -np.linalg.norm(middle - spot), p.shape)
                        weak = np.float32(.17)  # as bright as a lamp at the usual distance
                    else:
                        to = spot - p
                        far = np.sqrt(np.einsum("ij,ij->i", to, to))
                        to = to / far[:, None]
                        weak = (radius / far) ** 2
                        if x["kind"] != "point":
                            weak = weak * np.maximum(-(to @ d), 0)  # a panel lights what is in front of it
                    c = np.maximum(np.einsum("ij,ij->i", n, to), 0)
                    half = to + eye
                    half = half / np.maximum(np.sqrt(np.einsum("ij,ij->i", half, half)), 1e-6)[:, None]
                    c = c + .5 * np.maximum(np.einsum("ij,ij->i", n, half), 0) ** 40 * (c > 0)
                    return c * weak * shadow(lifted, cast, spot, middle, radius, sun)
                got = np.zeros(len(p), np.float32)
                for c in pool.map(one, places.astype(np.float32)):
                    got += c
                see += got[:, None] * (np.array(hex_to_rgb(x["color"]), np.float32) ** 2.2 * .14 * x["power"] / len(places))
        return np.split(see ** (1 / 2.2), np.cumsum([len(x[0]) for x in parts])[:-1])

    def tone(see, colours):
        """Soft highlights: a vivid or pale colour has less room above it, and must keep its shape."""
        room = float(np.clip(1 / max(float(np.percentile(colours.max(1), 98)), .01), 1, GAIN)) if len(colours) else 1.0
        return room * np.tanh(see * (.5 + .25 * room) / room) * 1.08

    def make_lights(store, gather, show, dark):
        """The lights of the scene. store survives a new run of this script. The three functions belong to the program."""
        store.setdefault("on", False)
        store.setdefault("ambient", PRESETS["Three-point"][0])
        store.setdefault("lamps", [dict(x) for x in PRESETS["Three-point"][1]])
        store.setdefault("axes", None)
        kept, inside = {}, [0]

        def refresh():
            try:
                parts, axes, handle = gather()
                if not parts:
                    raise ValueError("there is nothing to light: show a cartoon or a surface first")
                if store["axes"] is None:
                    store["axes"] = np.asarray(axes, float).tolist()
                show(handle, shine_on(parts, store, axes[2], kept))
            except Exception:
                off()
                raise

        def off():
            store["on"] = False
            kept.clear()
            dark()

        def change(on=None, lamps=None, ambient=None, axes=None, aim=False, again=False):
            """New settings. Nothing is drawn while the lights are off. again: look at the whole scene anew."""
            if lamps is not None:
                store["lamps"] = [lamp(**{k: x[k] for k in ("kind", "x", "y", "z", "size", "power", "color") if k in x}) for x in lamps][:12]
            if ambient is not None:
                store["ambient"] = min(max(float(ambient), 0), 100)
            if axes is not None or aim:
                store["axes"] = axes
            if on is False:
                if store["on"]:
                    off()
            elif on or store["on"]:
                if again and store["on"]:
                    off()
                store["on"] = True
                refresh()

        def follows(function):
            """For what changes the materials or the colours: the lights come after it, once."""
            @functools.wraps(function)
            def wrapper(*args, **kw):
                inside[0] += 1
                try:
                    out = function(*args, **kw)
                finally:
                    inside[0] -= 1
                if store["on"] and not inside[0]:
                    try:
                        refresh()
                    except ValueError:
                        pass  # nothing left to light: they are off
                return out
            return wrapper

        def without(function):
            """For what must see the scene as it is without the lights."""
            @functools.wraps(function)
            def wrapper(*args, **kw):
                was = store["on"]
                if was:
                    off()
                try:
                    return function(*args, **kw)
                finally:
                    if was:
                        change(on=True)
            return wrapper

        def command(text):
            text = text.strip().lower()
            found = {k.lower(): k for k in PRESETS}.get(text)
            if found:
                change(True, PRESETS[found][1], PRESETS[found][0], aim=True, again=True)
            elif text in ("on", "off", ""):
                change(on=text != "off", aim=text != "off", again=True)
            else:
                raise ValueError(f"use on, off or one of {', '.join(PRESETS)}")
        if store["on"]:  # left by an earlier run of this script
            off()
        return {"store": store, "change": change, "follows": follows, "without": without, "command": command, "off": off,
                "lamp": lamp, "presets": PRESETS, "kinds": LAMPS}

    def renew(x, have, new):
        """What Update makes of one material: new recipes, and whether they replace it by the other representation."""
        new = dict(new)
        want = new.pop("rep", None) or x["rep"]
        if want == "both":  # the opacity is for the surface: the cartoon is there to be seen through it
            out = [dict(x, **new)]
            if x["rep"] == "cartoon":
                out[0]["opacity"] = x.get("opacity", 1)
            other = "surface" if x["rep"] == "cartoon" else "cartoon"
            if other not in have:
                out.append(dict(x, **dict(new, rep=other, opacity=1 if other == "cartoon" else new.get("opacity", 1))))
            return out, False
        if want == x["rep"]:
            return [dict(x, **new)], False
        return ([], False) if want in have else ([dict(x, **new, rep=want)], True)

    if ENV == "chimerax":
        kit = {"make_lights": make_lights, "flat_normals": flat_normals, "ball": ball, "tube": tube, "gain": GAIN, "tone": tone, "renew": renew, "materials": MATERIALS, "projections": PROJECTIONS, "tile": TILE, "frame": frame_of, "unroll": unroll, "sheet": sheet,
               "maps": read_maps, "grade": grade, "split": split, "sculpt": sculpt, "nearest": nearest, "tint": tint,
               "textures": textures, "add_folder": add_folder}
        shared = {"materials": MATERIALS, "swatch": swatch, "nearest": nearest, "textures": textures, "add_texture": add_texture,
                  "forget_texture": forget_texture, "pack_texture": pack_texture, "unpack_texture": unpack_texture}
        return {**shared, **make_chimerax_materials(kit)}

    def no_undo(function):
        """PyMOL 3 copies the whole mesh for its Undo, which takes longer than all the rest. "material none" undoes it."""
        @functools.wraps(function)
        def wrapper(*args, **kw):
            pause = getattr(cmd, "UndoPauseCM", None)
            if pause is None:
                return function(*args, **kw)
            with pause():
                return function(*args, **kw)
        return wrapper

    def opacity(name):
        """The object may also have been changed with PyMOL's own cgo_transparency: that is what counts."""
        kept = made[name]["recipe"]
        if name in cmd.get_names("all"):
            index = pymol.setting._get_index("cgo_transparency")
            kept["opacity"] = round(1 - next((float(x[2]) for x in cmd.get_object_settings(name) or [] if x[0] == index), 0), 3)
        return kept["opacity"]

    def settle():
        """PyMOL draws these objects one after the other: what comes after a see-through one is hidden behind it.
        Turning an object off and on puts it last."""
        on = cmd.get_names("all", enabled_only=1)
        for name in made:
            if name in on and opacity(name) < 1:
                cmd.disable(name)
                cmd.enable(name)

    @no_undo
    def draw(name, lit=None):
        """(Re)load a material object with the present colours of its atoms. lit: what the lights give to each corner."""
        m = made[name]
        rgb = atom_colours(m["pick"], m["state"])
        if len(rgb) != m["atoms"]:
            raise ValueError("the structure has changed: apply the material again")
        c = tint(rgb[m["near"]], m["light"], m["mix"], m["kind"], m["own"])[m["back"]]
        m["c"], back = c, m["back"]
        if lit is not None:
            c = np.clip(c * tone(lit, c), 0, 1)
        elif lights["store"]["on"]:  # they come next, with all the triangles
            c, back = c[:3], back[:3]
        flat = np.empty((len(c), 12), np.float32)
        flat[:, 0], flat[:, 4], flat[:, 8] = COLOR, NORMAL, VERTEX
        flat[:, 1:4], flat[:, 5:8], flat[:, 9:12] = c, m["n"][back], m["p"][back]
        see = opacity(name)
        zoom, on = cmd.get("auto_zoom"), name not in cmd.get_names("all") or name in cmd.get_names("all", enabled_only=1)
        cmd.set("auto_zoom", 0)
        try:
            cmd.delete(name)  # deleting it leaves its hidden selections in place
            cmd.load_cgo([BEGIN, TRIANGLES] + flat.ravel().tolist() + [END], name)
            if see < 1:
                cmd.set("cgo_transparency", 1 - see, name)
        finally:
            cmd.set("auto_zoom", zoom)
        if not on:
            cmd.disable(name)
        settle()

    def recolour(selection):
        """Bring the materials that cover this selection up to date with the atom colours."""
        clean()
        hit = [k for k in made if cmd.count_atoms(f"({selection}) and {made[k]['sel']}")]
        for k in hit:
            if not made[k].get("auto") or cmd.count_atoms(made[k]["pick"]) == made[k]["atoms"]:
                draw(k)  # else atoms were added or deleted: the lights make a new copy
        return len(hit)

    # ----------------------------------------------------------- objects
    # object name -> its data. Hidden selections: _mn_NAME__NUMBER (in "sel"), and the same with _shown_REP for what was drawn before
    made = {}

    def left_over():
        """Materials of an earlier run of this script, or of a loaded session: hidden selection -> name, representation."""
        out, ours = {}, {m["sel"] for m in made.values()}
        for n in cmd.get_names("all"):
            m = re.fullmatch(r"(_mn_(mat_\w+?)(?:__\d+)?)_shown(?:_(surface|cartoon|sticks|spheres))?", n)
            if m and m.group(1) not in ours:
                out[m.group(1)] = m.group(2), m.group(3) or "surface"
        return out

    def give_back(atoms, rep, sel=None):
        """Show again what the material had replaced, for these atoms or for all."""
        names = cmd.get_names("all")
        for twin, r in ((f"{atoms}_shown_surface", "surface"), (f"{atoms}_shown_cartoon", "cartoon"), (f"{atoms}_shown_sticks", "sticks"),
                        (f"{atoms}_shown_spheres", "spheres"), (atoms + "_shown", rep)):
            if twin in names:
                part = f"({sel}) and {twin}" if sel else twin
                cmd.show(r, part)
                for other in made.values():  # still replaced by the material of the other representation: it keeps it
                    both = f"({part}) and {other['sel']}"
                    if (other["sel"] != atoms and cmd.count_atoms(both)
                            and (other["rep"] == r or r == "surface" and other["rep"] == "cartoon" and not other.get("auto")
                                 and opaque_surface(f"({both})"))):
                        kept = f"{other['sel']}_shown_{r}"
                        cmd.select(kept, f"{kept} or ({both})" if kept in names else both, enable=0)
                        cmd.hide(r, both)
                if sel:
                    cmd.select(twin, f"{twin} and not ({sel})", enable=0)
                else:
                    cmd.delete(twin)

    def remove(name, rep=None, atoms=None):
        m = made.pop(name, None)
        if m:
            rep, atoms = m["rep"], m["sel"]
        give_back(atoms, rep)
        names = cmd.get_names("all")
        for n in (name, atoms, f"{atoms}_full"):
            if n in names:
                cmd.delete(n)

    def clean():
        """Drop materials whose object or structure is gone, and those left by an earlier run."""
        for atoms, (name, rep) in left_over().items():
            if name in made:
                give_back(atoms, rep)
                cmd.delete(atoms)
                cmd.delete(f"{atoms}_full")
            else:
                remove(name, rep, atoms)
        names = cmd.get_names("all")
        for name in list(made):
            atoms = made[name]["sel"]
            if name not in names or atoms not in names or not cmd.count_atoms(atoms):
                remove(name)

    def atom_ids(sel):
        ids = []
        cmd.iterate(sel, "ids.append((model, index))", space={"ids": ids})
        return ids

    def free(sel, rep=None):
        """Take these atoms out of the materials that cover them, or only those on one representation. The rest of each stays."""
        hit = [k for k in made if rep in (None, made[k]["rep"]) and cmd.count_atoms(f"({sel}) and {made[k]['sel']}")]
        autos = {k for k in hit if made[k].get("auto")}
        for name in hit:
            m, atoms = made[name], made[name]["sel"]
            if not cmd.count_atoms(f"{atoms} and not ({sel})"):
                remove(name)
                continue
            old = atom_ids(m["pick"])
            give_back(atoms, m["rep"], sel)
            cmd.select(atoms, f"{atoms} and not ({sel})", enable=0)
            new = {a: i for i, a in enumerate(atom_ids(m["pick"]))}
            index = np.array([new.get(a, -1) for a in old])[m["near"]] if len(old) == m["atoms"] else np.array([])
            tri = index[m["back"]].reshape(-1, 3) if len(index) else np.zeros((0, 3))
            keep = (tri >= 0).all(1)
            if not keep.any():
                remove(name)
                continue
            m.update(near=np.maximum(index, 0), back=m["back"].reshape(-1, 3)[keep].ravel(), atoms=len(new))
            if name in autos and cmd.count_atoms(made[name]["pick"]) != made[name]["atoms"]:
                continue  # atoms were added or deleted: the lights make a new copy
            draw(name)
        return len(hit) - len(autos)

    def buried(target):
        """Is there a cartoon material here that an opaque surface material hides?"""
        on = cmd.get_names("all", enabled_only=1)
        here = {r: [k for k, m in made.items() if m["rep"] == r and k in on and not m.get("auto") and cmd.count_atoms(f"({target}) and {m['sel']}")]
                for r in ("surface", "cartoon")}
        return any(opacity(a) >= 1 and cmd.count_atoms(f"({target}) and {made[a]['sel']} and {made[b]['sel']}")
                   for a in here["surface"] for b in here["cartoon"])

    def opaque_surface(sel):
        """Is there a surface here that would hide a cartoon? Not if it is transparent, a mesh or dots."""
        seen = set()
        cmd.iterate(f"{sel} and rep surface", "seen.add((s.transparency, s.surface_type))", space={"seen": seen})
        return any((clear or 0) <= 0 and not kind for clear, kind in seen)

    @no_undo
    def material(name="", selection="all", representation="", size=0, quality="normal", colour="auto", projection="box",
                 opacity=None, quiet=1, again=None):
        """
DESCRIPTION
    MolNympheas materials (beta): clay, leather, brick, wood, marble, none, or a texture you added.
USAGE
    material name [, selection [, surface|cartoon|both [, size [, fast|normal|fine
             [, own|palette [, box|spherical|cylindrical|planar [, opacity ]]]]]]]
    Spherical, cylindrical and planar follow the present view: turn the molecule first.
    The opacity goes from 0 (invisible) to 1. With "both", it is that of the surface, 0.5 if you give none.
    A surface and a cartoon can each have their own material. "none" removes both, unless one is named.
        """
        name, rep, clock = name.strip(), representation.strip().lower(), time.time()
        name = {k.lower(): k for k in list(MATERIALS) + textures() + ["none"]}.get(name.lower())
        clean()
        if name is None or rep not in ("", "surface", "cartoon", "both"):
            raise pymol.CmdException(f"use one of {', '.join(list(MATERIALS) + textures())} or none, on surface, cartoon or both")
        if name == "none":
            count = free(selection, None if rep in ("", "both") else rep)
            print(f" Materials: removed from {selection}.")
            return count
        opacity = (.5 if rep == "both" else 1) if opacity in (None, "") else opacity
        if rep == "both":
            return [material(name, selection, "surface", size, quality, colour, projection, opacity, quiet, again),
                    material(name, selection, "cartoon", size, quality, colour, projection, 1, quiet, again)]
        rep = rep or "surface"
        sel = f"(({selection}) and polymer)"
        if not cmd.count_atoms(sel):
            raise pymol.CmdException(f"no protein or nucleic acid in '{selection}'")
        size = float(size) or (.6 if rep == "cartoon" else 1.0)
        if not .2 <= size <= 5:
            raise pymol.CmdException("the size goes from 0.2 to 5")
        quality = str(quality).strip().lower()
        if quality not in DETAIL:
            raise pymol.CmdException(f"the detail is one of {', '.join(DETAIL)}")
        projection = str(projection).strip().lower()
        if projection not in PROJECTIONS:
            raise pymol.CmdException(f"the projection is one of {', '.join(PROJECTIONS)}")
        opacity = float(opacity)
        if not 0 <= opacity <= 1:
            raise pymol.CmdException("the opacity goes from 0 to 1")
        level, times = DETAIL[quality]
        if level and rep == "surface" and cmd.count_atoms(sel) * 80 > MAX_TRIANGLES:
            level = 0  # about 80 triangles per atom
            print(" Materials: large structure, a coarser mesh is used.")
        try:
            v, n = export_mesh(sel, rep, level)
        except ValueError as e:
            raise pymol.CmdException(str(e))
        if len(v) > 2 * MAX_TRIANGLES:
            raise pymol.CmdException("this structure is too large for the beta: try one chain at a time")
        if rep == "cartoon":
            v, n = refine(v, n, RIBBON[quality], {"normal": 1100000, "fine": 1700000}.get(quality, MAX_TRIANGLES))
        elif name in MATERIALS:
            if times and len(v) * 4 <= MAX_TRIANGLES:
                v, n = split(v), split(n)
        elif times:  # a picture needs triangles as small as possible: they carry its colours
            edge = float(np.median(np.linalg.norm(v[:, 0] - v[:, 1], axis=1)))
            k = min(int(np.ceil(edge / FINEST[quality])), int(np.sqrt(MOST[quality] / len(v))))
            if k > 1:
                v, n = split_by(v, k), split_by(n, k)
        again = again or {}  # from a session file: the axes of the view and the object it had
        frame = None if projection == "box" else frame_of(v, projection, np.array(again["axes"]) if again.get("axes") else None)
        p0, p, n, light, mix, own, back = sculpt(v, n, name, size, rep == "surface", frame)
        if str(colour).strip().lower() == "palette":
            own = None
        still = cmd.get("suspend_updates")
        cmd.set("suspend_updates", 1)
        try:
            free(sel, rep)
            obj = again.get("object") or "mat_" + (re.sub(r"\W+", "_", selection).strip("_") or "all")[:24]
            if obj in cmd.get_names("all") and not obj.endswith(rep):
                obj = re.sub(r"_(surface|cartoon)$", "", obj) + "_" + rep
            if obj in cmd.get_names("all"):
                obj = cmd.get_unused_name(obj)
            atoms = hidden(obj)
            cmd.select(atoms, sel, enable=0)
            cmd.select(f"{atoms}_full", sel, enable=0)
            covers = [rep] + (["surface"] if rep == "cartoon" and opaque_surface(sel) else [])
            for r in covers:
                cmd.select(f"{atoms}_shown_{r}", f"{sel} and rep {r}", enable=0)
            state, pick, xyz = cmd.get_state(), atom_pick(atoms, rep), []
            cmd.iterate_state(state, pick, "xyz.append((x, y, z))", space={"xyz": xyz})
            made[obj] = {"sel": atoms, "rep": rep, "kind": name, "pick": pick, "state": state, "atoms": len(xyz), "back": back,
                         "recipe": {"target": str(again.get("target") or lasting(selection, sel)), "name": name, "rep": rep,
                                    "size": size, "quality": quality, "projection": projection, "opacity": opacity,
                                    "colour": str(colour), "axes": frame["axes"].tolist() if frame else None, "state": state},
                         "near": nearest(p0, np.array(xyz)), "p": p, "n": n, "light": light, "mix": mix, "own": own}
            try:
                draw(obj)
            except Exception:
                remove(obj)
                raise
            for r in covers:
                cmd.hide(r, atoms)
        finally:
            cmd.set("suspend_updates", still)
        print(f" Materials: {name} on {again.get('object') or selection}, {len(back) // 3} triangles, {time.time() - clock:.1f} s. Object: {obj}")
        return obj

    LIGHT = {"light_count": 4, "spec_count": 1, "ambient": .34, "specular": .2, "depth_cue": 0, "ray_opaque_background": 1}
    before = pymol.__dict__.setdefault("_mn_studio_before", {})  # survives a new run of this script

    @no_undo
    def studio(on):
        if on and not before:
            before.update({k: cmd.get(k) for k in LIGHT})
            for k, val in LIGHT.items():
                cmd.set(k, val)
        elif not on and before:
            for k, val in before.items():
                cmd.set(k, val)
            before.clear()

    # ---------------------------------------------------------- sessions
    def spans(sel):
        """The atoms of a selection as ranges of their index: object -> [[first, last], ...]."""
        out = {}
        for model, index in atom_ids(sel):
            runs = out.setdefault(model, [])
            if runs and runs[-1][1] == index - 1:
                runs[-1][1] = index
            else:
                runs.append([index, index])
        return out

    def lasting(text, sel):
        """"sele" is something else after the next click: name the residues instead."""
        if text.strip("() ").lower() != "sele":
            return text
        found, parts = {}, []
        cmd.iterate(f"byres ({sel})", "found.setdefault(model, {}).setdefault(chain, {})[resi] = 1", space={"found": found})
        for model, chains in found.items():
            if not cmd.count_atoms(f"{model} and polymer and not byres ({sel})"):
                parts.append(model)
                continue
            for chain, residues in chains.items():
                part, runs = f"{model} and chain {chain or repr('')}", []
                if cmd.count_atoms(f"{part} and polymer and not byres ({sel})"):
                    for x in residues:
                        if x.isdigit() and runs and runs[-1][1].isdigit() and int(x) == int(runs[-1][1]) + 1:
                            runs[-1][1] = x
                        else:
                            runs.append([x, x])
                    ranges = [a if a == b else f"{a}-{b}" for a, b in runs]
                    part += " and resi " + "+".join("\\" + a if a.startswith("-") else a for a in ranges)
                parts.append(part)
        return " or ".join(f"({x})" for x in parts) if len(parts) > 1 else "".join(parts) or text

    def select_spans(found):
        name, parts = hidden("again"), []
        for model, runs in found.items():
            if model not in cmd.get_names("objects"):
                raise ValueError(f"{model} is missing")
            parts.append(hidden("again"))
            cmd.select_list(parts[-1], model, [i for a, b in runs for i in range(int(a), int(b) + 1)], mode="index")
        cmd.select(name, " or ".join(parts) or "none", enable=0)
        for part in parts:
            cmd.delete(part)
        return name

    def recipes():
        """What it takes to make the present materials again."""
        clean()
        for name in made:
            opacity(name)
        on = cmd.get_names("all", enabled_only=1)
        return [dict(m["recipe"], object=name, on=name in on, full=spans(f"{m['sel']}_full"), cover=spans(m["sel"]))
                for name, m in made.items() if not m.get("auto")], 0

    @no_undo
    def rebuild(todo):
        """Make materials again, in the same order. Returns what went wrong."""
        wrong, now = [], cmd.get_state()
        for x in todo:
            full = cover = None
            try:
                full, cover = select_spans(x["full"]), select_spans(x["cover"])
                if int(x.get("state") or now) != cmd.get_state():
                    cmd.set("state", int(x["state"]))
                obj = material(x["name"], full, x["rep"], x["size"], x["quality"], x["colour"], x["projection"],
                               x.get("opacity", 1), again={"axes": x.get("axes"), "object": re.sub(r"\W+", "_", str(x["object"]))[:60],
                                      "target": x.get("target") or lasting("sele", full)})
                if cmd.count_atoms(f"{full} and not {cover}"):
                    free(f"({full} and not {cover})", x["rep"])
                if not x.get("on", True) and obj in made:
                    cmd.disable(obj)
            except Exception as e:
                wrong.append(f"{x.get('name')}: {str(e).strip()}")
            finally:
                for n in (full, cover):
                    if n:
                        cmd.delete(n)
        if cmd.get_state() != now:
            cmd.set("state", now)
        return wrong

    def update(target, **new):
        """New settings for the materials already on the target. Where the target is a part of one, only that part changes."""
        todo, reach, gone, count = [], {"surface": [], "cartoon": []}, [], 0
        now = recipes()[0]
        have = {x["rep"] for x in now if cmd.count_atoms(f"({target}) and {made[x['object']]['sel']}")}
        for x in now:
            sel, rep = made[x["object"]]["sel"], x["rep"]
            hit = f"({target}) and {sel}"
            if cmd.count_atoms(hit):
                again, other = renew(x, have, new)
                if not again:
                    continue
                count += 1
                part = f"{sel}_full"
                if cmd.count_atoms(f"{sel} and not ({target})"):
                    part, ids = f"({hit})", spans(hit)
                    for y in again:
                        y.update(full=ids, cover=ids, target=lasting(target, hit),
                                 object="mat_" + (re.sub(r"\W+", "_", target).strip("_") or "all")[:24])
                for y in again:
                    y.update(axes=None, state=None)
                    reach[y["rep"]].append(part)
                    todo.append(y)
                if other:
                    gone.append((hidden("gone"), rep))
                    cmd.select(gone[-1][0], hit, enable=0)
            elif reach[rep] and cmd.count_atoms(f"{sel} and ({' or '.join(reach[rep])})"):
                todo.append(x)  # lies on one that is made again: it has to come back on top
                reach[rep].append(f"{sel}_full")
        wrong = rebuild(todo)
        for old, rep in gone:
            if not wrong:
                free(old, rep)
            cmd.delete(old)
        return count, wrong

    @no_undo
    def scene_out():
        """The PyMOL session as it would be without the materials, which are large and are made again."""
        import pickle
        clean()
        back, still = [], cmd.get("suspend_updates")
        cmd.set("suspend_updates", 1)
        try:
            names = cmd.get_names("all")
            for m in made.values():
                for r in ("surface", "cartoon"):
                    twin = f"{m['sel']}_shown_{r}"
                    if twin in names and cmd.count_atoms(twin):
                        seen = hidden("seen")  # shown again by the user meanwhile
                        cmd.select(seen, f"{twin} and rep {r}", enable=0)
                        back.append((r, twin, seen))
                        cmd.show(r, twin)
            cmd.set("suspend_updates", still)
            keep = [n for n in cmd.get_names("all") if n not in made and not n.startswith("_mn_")]
            return pickle.dumps(cmd.get_session(" ".join(keep) or "none"), 1)
        finally:
            cmd.set("suspend_updates", 1)
            for r, twin, seen in back:
                cmd.hide(r, twin)
                cmd.show(r, seen)
                cmd.delete(seen)
            cmd.set("suspend_updates", still)

    @no_undo
    def scene_in(data):
        """Replace the PyMOL session."""
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "scene.pse")
        try:
            with open(path, "wb") as f:
                f.write(data)
            made.clear()
            before.clear()
            cmd.load(path, quiet=1)
            cmd.set("session_file", "")  # PyMOL's own Save must not write to this temporary file
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    # ------------------------------------------------------------ lights
    FLAT = {"ambient": 1, "direct": 0, "reflect": 0, "specular": 0, "spec_reflect": 0, "spec_direct": 0, "ray_shadows": 0, "depth_cue": 0}
    lamps_on = pymol.__dict__.setdefault("_mn_lights", {})
    lamps_on.setdefault("before", {})

    def rods_and_balls(sel, rep):
        """Sticks or spheres as PyMOL draws them, double bonds included: triangles, normals, and a point inside the right atom."""
        balls, rods = export_mesh(sel, rep, 0, True)
        if not len(balls) and not len(rods):
            raise ValueError(f"nothing to draw as {rep}")
        unit = ball((2 if len(balls) < 1200 else 1) if rep == "spheres" else 1)
        vs = [(balls[:, None, None, :3] + unit[None] * balls[:, None, None, 3:]).reshape(-1, 3, 3)]
        ns = [np.broadcast_to(unit[None], (len(balls), *unit.shape)).reshape(-1, 3, 3)]
        inner = [np.broadcast_to(balls[:, None, None, :3], (len(balls), *unit.shape)).reshape(-1, 3, 3)]
        if len(rods):
            shape = tube((-.5, -.49, -.002, .002, .49, .5), 12 if len(rods) < 1000 else 8)  # the colour may change at the middle and at the ends
            a, b = rods[:, :3], rods[:, 3:6]
            d = b - a
            way = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
            side = np.cross(way, np.where(np.abs(way[:, 1:2]) < .9, [[0., 1, 0]], [[1., 0, 0]]))
            side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
            up = np.cross(way, side)
            n = shape[None, ..., :1] * side[:, None, None] + shape[None, ..., 1:2] * up[:, None, None]
            axis = ((a + b) / 2)[:, None, None] + shape[None, ..., 2:] * d[:, None, None]
            vs.append((axis + n * rods[:, None, None, 6:]).reshape(-1, 3, 3))
            ns.append(n.reshape(-1, 3, 3))
            inner.append((((a + b) / 2)[:, None, None] + .98 * shape[None, ..., 2:] * d[:, None, None]).reshape(-1, 3, 3))
        return [np.concatenate(x).astype(np.float32) for x in (vs, ns, inner)]

    def stand_in(rep):
        """A copy of what is shown without a material, which the lights can colour. It goes away with them."""
        sel = hidden("seen")
        cmd.select(sel, f"visible and rep {rep}" + (" and polymer" if rep == "cartoon" else ""), enable=0)
        try:
            count = cmd.count_atoms(sel)
            if not count or count * {"surface": 80, "cartoon": 5, "sticks": 200, "spheres": 80}[rep] > 2 * MAX_TRIANGLES:
                return
            inner = None
            if rep in ("sticks", "spheres"):
                v, n, inner = rods_and_balls(sel, rep)
            else:
                v, n = export_mesh(sel, rep, 0)
            if rep == "cartoon":
                v, n = refine(v, n, .3, MAX_TRIANGLES)
            elif rep == "surface" and len(v) * 4 <= MAX_TRIANGLES:
                v, n = split(v), split(n)
            p0, p, n, light, mix, own, back = sculpt(v, n, PLAIN, 1, False)
            obj = cmd.get_unused_name(f"mat_lit_{rep}")
            atoms = hidden(obj)
            cmd.select(atoms, sel, enable=0)
            for part in ("_full", f"_shown_{rep}"):
                cmd.select(atoms + part, sel, enable=0)
            state, pick, xyz = cmd.get_state(), atom_pick(atoms, rep), []
            cmd.iterate_state(state, pick, "xyz.append((x, y, z))", space={"xyz": xyz})
            xyz = np.array(xyz)
            near = nearest(p0, xyz)
            if inner is not None:  # the atom of each corner is the one at the heart of its stick or sphere
                owner = np.empty(len(near), near.dtype)
                owner[np.ravel(back)] = nearest(inner.reshape(-1, 3), xyz)
                near = owner
            clear = {"surface": "transparency", "cartoon": "cartoon_transparency", "sticks": "stick_transparency",
                     "spheres": "sphere_transparency"}[rep]
            see = 1 - min(float(cmd.get(clear, x)) for x in cmd.get_object_list(sel))
            made[obj] = {"sel": atoms, "rep": rep, "kind": PLAIN, "pick": pick, "state": state, "atoms": len(xyz), "back": back, "auto": True,
                         "recipe": {"opacity": see}, "near": near, "p": p, "n": n, "light": light, "mix": mix, "own": own}
            try:
                draw(obj)
            except Exception:
                remove(obj)
                raise
            cmd.hide(rep, atoms)
        finally:
            cmd.delete(sel)

    @no_undo
    def gather():
        clean()
        for name in [k for k, m in made.items() if m.get("auto") and cmd.count_atoms(m["pick"]) != m["atoms"]]:
            remove(name)  # atoms were added or deleted: a new copy is needed
        for rep in ("surface", "cartoon", "sticks", "spheres"):
            try:
                stand_in(rep)
            except ValueError as e:
                print(f" Lights: {e}")
        on, parts, names = cmd.get_names("all", enabled_only=1), [], []
        for name, m in made.items():
            if name in on:
                used, back = np.unique(m["back"], return_inverse=True)
                p, n = m["p"][used], m["n"][used]
                smooth = flat_normals(p, back.reshape(-1, 3))
                smooth *= np.where((smooth * n).sum(1) < 0, -1, 1)[:, None]
                parts.append((p, n, smooth, opacity(name) >= 1))
                names.append((name, back.ravel()))
        view = cmd.get_view()
        return parts, np.array([[view[k], view[k + 3], view[k + 6]] for k in range(3)]), names

    @no_undo
    def show_lit(names, lits):
        if not lamps_on["before"]:
            lamps_on["before"].update({k: cmd.get(k) for k in FLAT})
        for k, val in FLAT.items():
            cmd.set(k, val)
        for (name, back), lit in zip(names, lits):
            draw(name, lit[back])
        cmd.refresh()

    @no_undo
    def dark():
        for name in [k for k, m in made.items() if m.get("auto")]:
            remove(name)
        for k, val in lamps_on["before"].items():
            cmd.set(k, val)
        lamps_on["before"].clear()
        for name in list(made):
            if name in cmd.get_names("all"):
                draw(name)
        cmd.refresh()

    lights = make_lights(lamps_on, gather, show_lit, dark)
    material, recolour, update, rebuild = map(lights["follows"], (material, recolour, update, rebuild))
    scene_out, studio = map(lights["without"], (scene_out, studio))

    def light_command(name="on"):
        """
DESCRIPTION
    MolNympheas lights (beta). Lamps stay where they are around the molecule; "on" places them again from the present view.
USAGE
    mollights on|off|three-point|window|rim|dramatic|sunset|neon
        """
        try:
            lights["command"](str(name))
        except ValueError as e:
            raise pymol.CmdException(str(e))
    cmd.extend("mollights", light_command)

    def material_command(*args, **kw):
        material(*args, **{k: v for k, v in kw.items() if k not in ("_self", "again")})
    material_command.__doc__ = material.__doc__
    cmd.extend("material", material_command)
    api = {"material": material, "studio": studio, "made": made, "materials": MATERIALS, "recolour": recolour,
           "swatch": swatch, "nearest": nearest, "textures": textures, "add_texture": add_texture,
           "forget_texture": forget_texture, "lit": before, "clean": clean, "pack_texture": pack_texture,
           "unpack_texture": unpack_texture, "recipes": recipes, "rebuild": rebuild, "scene_out": scene_out, "scene_in": scene_in,
           "update": update, "opacity": opacity, "buried": buried, "settle": settle, "lights": lights}
    clean()
    return api


# ==========================================
# MATERIALS (ChimeraX): same relief, and the picture itself on the graphics card
# ==========================================
def make_chimerax_materials(kit):
    """Follows the uvtexture script by JMB: a real texture with its coordinates, so pictures stay sharp on any mesh."""
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    from chimerax import surface as cx_surface
    from chimerax.atomic.molsurf import surfaces_with_atoms
    from chimerax.core.commands import (BoolArg, Bounded, CmdDesc, EnumOf, FloatArg, ObjectsArg, StringArg, register)
    from chimerax.core.errors import UserError
    from chimerax.core.models import Model, Surface
    from chimerax.graphics import Drawing, Texture

    MATERIALS, PROJECTIONS, TILE = kit["materials"], kit["projections"], kit["tile"]
    MAX_TRIANGLES = 800000
    DETAIL = {"fast": (.7, 0, 2048), "normal": (.5, 1, 3072), "fine": (.35, 1, 4096)}  # grid (angstrom), splits, width of the baked picture
    chimerax = sys.modules["chimerax"]
    made = chimerax.__dict__.setdefault("_mn_materials", {})  # name -> data. Survives a new run of this script
    before = chimerax.__dict__.setdefault("_mn_studio_before", {})

    class TiledTexture(Texture):
        """ChimeraX textures do not repeat, and shimmer from afar: this one repeats and has smaller copies."""
        levels = 1000

        def initialize_texture(self, *args, **kw):
            super().initialize_texture(*args, **kw)
            from OpenGL import GL
            side = GL.GL_TEXTURE_2D
            GL.glBindTexture(side, self.id)
            GL.glTexParameteri(side, GL.GL_TEXTURE_WRAP_S, GL.GL_REPEAT)
            GL.glTexParameteri(side, GL.GL_TEXTURE_WRAP_T, GL.GL_REPEAT)
            GL.glTexParameteri(side, GL.GL_TEXTURE_MAX_LEVEL, self.levels)
            GL.glGenerateMipmap(side)
            GL.glTexParameteri(side, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR_MIPMAP_LINEAR)
            GL.glBindTexture(side, 0)

    class MaterialModel(Model):
        SESSION_SAVE = False
        SESSION_WARN = True

        def delete(self):
            """Closed from the Models panel too: what it covered comes back."""
            for name in [k for k, m in made.items() if m["model"] is self]:
                give_back(made.pop(name))
            Model.delete(self)

    # -------------------------------------------------------------- mesh
    def ribbon_mesh(structure, residues):
        """The ribbon of these residues only: ChimeraX draws it for a moment, and gets its own back."""
        every = structure.residues
        shown = every.ribbon_displays.copy()
        redraw = getattr(structure, "update_graphics_if_needed", None) or structure._update_graphics_if_needed
        try:
            every.ribbon_displays = False
            residues.ribbon_displays = True
            redraw()
            d = structure._ribbons_drawing
            if d is None or d.triangles is None or not len(d.triangles):
                raise UserError("nothing to draw as cartoon in this selection")
            t = d.triangles
            return d.vertices[t].astype(np.float32), d.normals[t].astype(np.float32)
        finally:
            every.ribbon_displays = shown
            redraw()

    def surface_mesh(structure, atoms, grid):
        """One surface for each chain. A surface already on screen with its own resolution gives the shape."""
        vs, ns = [], []
        for _, _, part in atoms.by_chain:
            old = [s for s in surfaces_with_atoms(part) if s.display and getattr(s, "resolution", None)]
            if old:
                v, n, t = cx_surface.gaussian_surface(part.coords, part.element_numbers, old[0].resolution, old[0].level,
                                                      old[0].grid_spacing)[:3]
            else:
                v, n, t = cx_surface.ses_surface_geometry(part.coords, part.radii, 1.4, grid)
            vs.append(v[t])
            ns.append(n[t])
        return np.concatenate(vs).astype(np.float32), np.concatenate(ns).astype(np.float32)

    def frame_of(v, projection, place, axes=None):
        """Axes of the present view, or those of a session file, in the coordinates of the model."""
        if axes is not None:
            return kit["frame"](v, projection, np.array(axes, np.float64))
        camera = session().main_view.camera.position
        axes = place.inverse().transform_vectors(np.array(camera.axes(), np.float64))
        return kit["frame"](v, projection, axes)

    # ---------------------------------------------------------- pictures
    def pictures(name):
        """The colour picture, with its AO and the same correction as on PyMOL, and its grey version."""
        got = kit["maps"](name)
        shape = next(iter(got.values())).shape
        own = got["color"].copy() if "color" in got else np.full(shape, .8, np.float32)
        if "ao" in got:
            ao = got["ao"][:, :, :1]
            if ao.shape[:2] != own.shape[:2]:
                j = np.arange(own.shape[0]) * ao.shape[0] // own.shape[0]
                i = np.arange(own.shape[1]) * ao.shape[1] // own.shape[1]
                ao = ao[j][:, i]
            own = own * ao
        light, own = kit["grade"](own.reshape(-1, 3))
        light = np.repeat(np.clip(light, 0, 1)[:, None], 3, 1)
        return own.reshape(shape), light.reshape(shape).astype(np.float32)

    def shrink(a, times):
        for _ in range(times):
            h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
            a = (a[:h:2, :w:2] + a[1:h:2, :w:2] + a[:h:2, 1:w:2] + a[1:h:2, 1:w:2]) / 4
        return a

    def bake(v, n, picture, tile, width):
        """Box projection: every triangle gets its own small patch of one big picture, where the three views are blended.
        No seam, and much finer than colours on the mesh. Returns the picture and the coordinates of each corner."""
        count = len(v)
        per_row = int(np.ceil(np.sqrt((count + 1) // 2)))
        edge = float(np.median(np.linalg.norm(v[:, 0] - v[:, 1], axis=1)))
        k = int(np.clip(round(1.2 * edge * picture.shape[1] / tile) + 3, 5, min(24, max(5, width // per_row))))
        # smaller copies of the picture, when one patch cannot show all of it
        small = shrink(picture, int(max(0, np.floor(np.log2(max(1, edge * picture.shape[1] / tile / (k - 3)))))))
        hh, ww = small.shape[:2]
        small = small.reshape(-1, 3)
        side, reach = per_row * k, k - 3.0  # one pixel to spare on each side of the diagonal between two triangles
        out = np.zeros((side * side, 3), np.uint8)
        jj, ii = np.mgrid[0:k, 0:k]
        lower = (ii + jj) < k - 1
        first = np.arange(count) // 2
        corner_x, corner_y = (first % per_row) * k, (first // per_row) * k
        axes = ((0, 2, 1), (1, 0, 2), (2, 0, 1))
        uv = np.empty((count, 3, 2), np.float32)

        def fill(job):
            part, i, j, w = job
            p = (w @ v[part]).reshape(-1, 3)
            weight = (w @ n[part]).reshape(-1, 3)
            weight *= weight
            weight *= weight
            weight /= np.maximum(weight.sum(1, keepdims=True), 1e-9)
            weight[weight < .02] = 0
            weight /= weight.sum(1, keepdims=True)
            rgb = np.zeros((len(p), 3), np.float32)
            for z, (axis, a, b) in enumerate(axes):
                on = np.flatnonzero(weight[:, axis])
                x, y = p[on, a] * (ww / tile) + .37 * z * ww, p[on, b] * (-hh / tile) + .61 * z * hh
                x, y = np.floor(x).astype(np.int32) % ww, np.floor(y).astype(np.int32) % hh
                rgb[on] += small[y * ww + x] * weight[on, axis:axis + 1]
            where = ((corner_y[part][:, None] + j) * side + corner_x[part][:, None] + i).ravel()
            out[where] = np.clip(rgb * 255 + .5, 0, 255).astype(np.uint8)

        jobs = []
        for half, mask in enumerate((lower, ~lower)):
            pick = np.arange(half, count, 2)
            i, j = ii[mask], jj[mask]
            s, t = (i / reach, j / reach) if not half else ((k - 1 - i) / reach, (k - 1 - j) / reach)
            w = np.stack([1 - s - t, s, t], 1).astype(np.float32)  # goes a little past the triangle, so edges stay clean
            ends = np.array([[.5, .5], [.5 + reach, .5], [.5, .5 + reach]])
            ends = k - ends if half else ends
            uv[pick] = (np.stack([corner_x[pick], corner_y[pick]], 1)[:, None] + ends) / side
            jobs += [(pick[at:at + 4000], i, j, w) for at in range(0, len(pick), 4000)]
        with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
            list(pool.map(fill, jobs))
        return out.reshape(side, side, 3), uv

    def wrap(corners, normals, frame, size, shape):
        """Coordinates of each corner for the other projections. Corners past the seam get the next turn of the picture."""
        a, b, wide, high = kit["unroll"](corners.reshape(-1, 3).astype(np.float64), normals.reshape(-1, 3), frame)[:4]
        tile, tall = kit["sheet"](frame, size, wide, high, shape)
        u = (a / tile + .5).reshape(-1, 3)
        turn = np.zeros(u.shape, np.int64)
        if frame["kind"] != "planar":
            turns = round(wide / tile)
            far = u.max(1, keepdims=True) - u > turns / 2
            u, turn = u + far * turns, far.astype(np.int64)
        return np.stack([u, (.5 - b / tall).reshape(-1, 3)], -1).astype(np.float32), turn

    # ----------------------------------------------------------- objects
    def atom_colours(m):
        if m["rep"] == "cartoon":
            return m["atoms"].residues.ribbon_colors[:, :3] / 255.
        return m["atoms"].colors[:, :3] / 255.

    def paint(m):
        """Colours of the vertices, with the present colours of the atoms."""
        model, alpha = m["model"], m["alpha"]
        if m["textured"] and not m["tint"]:
            model.color = np.array([255, 255, 255, alpha], np.uint8)
            return
        if m["atoms"] is None:
            rgb = np.repeat(m["base"][None], len(m["light"]), 0)
        else:
            rgb = atom_colours(m)
            if len(rgb) != m["count"]:
                raise UserError("the structure has changed: apply the material again")
            rgb = rgb[m["near"]]
        c = rgb if m["textured"] else kit["tint"](rgb, m["light"], m["mix"], m["kind"], None)
        rgba = np.empty((len(c), 4), np.uint8)
        rgba[:, :3], rgba[:, 3] = np.clip(c * 255 + .5, 0, 255), alpha
        model.vertex_colors = rgba[m["corner"]]

    def give_back(m, atoms=None):
        """Show again what the material had replaced, for these atoms or for all."""
        try:
            for s, part in m["surfaces"]:
                back = part if atoms is None else part.intersect(atoms)
                if s.deleted:
                    continue
                for other in list(made.values()):  # still replaced by the material of the other representation: it keeps it
                    if other is m or other.get("cover") is None or other["rep"] == "cartoon" and see_through(s):
                        continue
                    both = back.intersect(other["cover"])
                    if len(both):
                        other["surfaces"].append((s, both))
                        back = back.subtract(both)
                if len(back):
                    s.show(back)
            if m["residues"] is not None:
                back = m["residues"] if atoms is None else m["residues"].intersect(atoms.unique_residues)
                if len(back):
                    back.ribbon_displays = True
            if m["model3d"] is not None and not m["model3d"].deleted:
                m["model3d"].display = True
        except Exception as e:  # the structure is being closed as well
            print(f"MolNympheas: {e}")

    def remove(name):
        m = made.pop(name, None)
        if m:
            give_back(m)
            if not m["model"].deleted:
                session().models.close([m["model"]])

    def clean():
        for name in list(made):
            m = made[name]
            if m["model"].deleted or (m["atoms"] is not None and not len(m["atoms"])):
                remove(name)

    def free(atoms, models=(), rep=None):
        """Take these atoms out of the materials that cover them, or only those on one representation. The rest of each stays."""
        count = 0
        for name in list(made):
            m = made[name]
            if rep not in (None, m["rep"]):
                continue
            if m["atoms"] is None:
                if m["model3d"] in models or m["model"] in models:
                    remove(name)
                    count += 1
                continue
            if m["model"] in models:
                remove(name)
                count += 1
                continue
            hit = m["cover"].intersect(atoms)
            if not len(hit):
                continue
            count += 1
            rest = m["cover"].subtract(atoms)
            if not len(rest) or len(m["atoms"]) != m["count"]:
                remove(name)
                continue
            keep = ~m["atoms"].mask(hit)[m["near"]][m["corner"]][m["model"].triangles].any(1)
            old = m["model"].triangle_mask
            keep = keep if old is None else keep & old
            if not keep.any():
                remove(name)
                continue
            m["model"].triangle_mask = keep
            give_back(m, hit)
            m["cover"] = rest
            m["surfaces"] = [(s, part.subtract(hit)) for s, part in m["surfaces"]]
            if m["residues"] is not None:
                m["residues"] = m["residues"].subtract(hit.unique_residues)
        return count

    def buried(target):
        """Is there a cartoon material here that an opaque surface material hides?"""
        atoms = ObjectsArg.parse(target, session())[0].atoms
        here = {r: [m["cover"].intersect(atoms) for m in made.values() if m["rep"] == r and m["atoms"] is not None
                    and m["model"].display and (r == "cartoon" or m["alpha"] == 255)] for r in ("surface", "cartoon")}
        return any(a.intersects(b) for a in here["surface"] for b in here["cartoon"])

    def see_through(s):
        colours = s.vertex_colors
        alpha = s.color[3] if colours is None else colours[:, 3].max()
        return alpha < 255 or s.display_style != s.Solid

    def hide(m, atoms):
        """Hide what the material replaces, and remember it."""
        if m["rep"] == "cartoon":
            res = atoms.unique_residues
            m["residues"] = res.filter(res.ribbon_displays)
            res.ribbon_displays = False
        for s in surfaces_with_atoms(atoms):
            part = s.show_atoms.intersect(atoms)
            if m["rep"] == "cartoon" and see_through(s):
                continue  # the ribbon can be seen inside
            if s.display and len(part):
                m["surfaces"].append((s, part))
                s.hide(part)

    def dress(v, n, place, rep, kind, look):
        """Everything heavy: relief, texture and coordinates for one mesh."""
        size, projection, times, width = look["size"], look["projection"], look["times"], look["width"]
        textured = kind not in MATERIALS
        frame = None if projection == "box" else frame_of(v, projection, place, look.get("axes"))
        picture = uv = None
        group = np.arange(len(v))
        if textured:
            own, light = pictures(kind)
            picture = light if look["tint"] else own
            if not frame:
                picture, uv = bake(v, n, picture, TILE * size, width)
        for _ in range(times):
            v, n, group = kit["split"](v), kit["split"](n), np.tile(group, 4)
            uv = kit["split"](uv) if uv is not None else None
        p0, p, bent, light, mix, _, back = kit["sculpt"](v, n, kind, size, rep != "cartoon", frame)
        if textured and frame:
            uv, turn = wrap(v, n, frame, size, picture.shape)
            picture = np.clip(picture * 255 + .5, 0, 255).astype(np.uint8)
        # a vertex is doubled only where the picture needs two places for it
        extra = np.zeros(len(back), np.int64)
        if textured:
            extra = turn.ravel() if frame else np.repeat(group, 3)
        _, first, corner = np.unique(back.astype(np.int64) * (int(extra.max()) + 1) + extra, return_index=True, return_inverse=True)
        return {"axes": frame["axes"].tolist() if frame else None, "p0": p0, "p": p, "n": bent, "light": light, "mix": mix, "picture": picture, "corner": back[first],
                "uv": uv.reshape(-1, 2)[first] if textured else None, "triangles": corner.reshape(-1, 3).astype(np.int32)}

    def build(v, n, parent, place, rep, kind, look, atoms, source=None):
        """Make the model; nothing on screen changes before it is ready."""
        if len(v) > MAX_TRIANGLES:
            raise UserError("this structure is too large for the beta: try one chain at a time")
        look = dict(look, times=look["times"] if len(v) * 4 <= MAX_TRIANGLES else 0)
        d = dress(v, n, place, rep, kind, look)
        m = {"picture": d["picture"] if d["uv"] is not None else None, "levels": 0 if look["projection"] == "box" else 1000,
             "rep": rep, "kind": kind, "light": d["light"], "mix": d["mix"], "corner": d["corner"], "tint": look["tint"],
             "alpha": int(round(255 * look["opacity"])), "textured": d["uv"] is not None, "atoms": None, "count": 0, "cover": atoms,
             "surfaces": [], "residues": None, "model3d": source, "full": atoms, "structure": None if source else parent,
             "recipe": dict(look["recipe"], axes=d["axes"])}
        if atoms is not None:
            m["atoms"] = atoms
            if rep == "cartoon":
                res = atoms.unique_residues
                m["atoms"] = res.existing_principal_atoms
            m["count"] = len(m["atoms"])
            m["near"] = kit["nearest"](d["p0"], m["atoms"].coords)
        else:
            m["base"] = np.asarray(source.color[:3], float) / 255
        model = MaterialModel(name_for(kind), session())
        model.set_geometry(np.ascontiguousarray(d["p"][d["corner"]], np.float32),
                           np.ascontiguousarray(d["n"][d["corner"]], np.float32), d["triangles"])
        if m["textured"]:
            texture = TiledTexture(np.ascontiguousarray(d["picture"]))
            if look["projection"] == "box":
                texture.levels = 0  # no smaller copy: it would mix neighbours, and draw a line around each triangle
            model.texture = texture
            model.texture_coordinates = np.ascontiguousarray(d["uv"])
            model.opaque_texture = look["opacity"] >= 1
        model.use_lighting = not look["unlit"]
        m["model"] = model
        paint(m)
        return m, parent, source

    def name_for(kind):
        k = 1
        while f"material {k} {kind}" in made:
            k += 1
        made_name = f"material {k} {kind}"
        made[made_name] = {"model": None}  # keeps the name while several are being built
        return made_name

    def material(name="", selection="all", representation="", size=0, quality="normal", colour="own", projection="box",
                 opacity=None, unlit=False, axes=None):
        """Same arguments as on PyMOL. The selection is a ChimeraX specifier, or objects already read from one."""
        clock, ses = time.time(), session()
        name, rep = name.strip(), representation.strip().lower()
        folder = os.path.expanduser(name)
        if os.path.sep in name:  # a folder with one texture set
            if not os.path.isdir(folder):
                raise UserError(f"there is no folder {folder}")
            try:
                name = kit["add_folder"](folder)
            except (ValueError, OSError) as e:  # no picture in it, or one that cannot be read
                raise UserError(str(e))
        kinds = list(MATERIALS) + kit["textures"]()
        kind = {k.lower(): k for k in kinds + ["none"]}.get(name.lower())
        if kind is None or rep not in ("", "surface", "cartoon", "both"):
            raise UserError(f"use one of {', '.join(kinds)} or none, on surface, cartoon or both")
        objects, text = selection, getattr(selection, "spec", None) or str(selection)
        if isinstance(selection, str):
            objects, _, rest = ObjectsArg.parse(selection, ses)
            if rest.strip():
                raise UserError(f"'{selection}' is not a selection")
        clean()
        atoms, models = objects.atoms, list(objects.models)
        if kind == "none":
            return free(atoms, models, None if rep in ("", "both") else rep)
        opacity = (.5 if rep == "both" else 1.0) if opacity is None else opacity
        if rep == "both":  # the surface first: one already on screen gives its shape
            return (material(kind, selection, "surface", size, quality, colour, projection, opacity, unlit, axes)
                    + (material(kind, selection, "cartoon", size, quality, colour, projection, 1.0, unlit, axes) if len(atoms) else []))
        rep = rep or "surface"
        size = float(size) or (.6 if rep == "cartoon" else 1.0)
        if not .2 <= size <= 5:
            raise UserError("the size goes from 0.2 to 5")
        if quality not in DETAIL or projection not in PROJECTIONS:
            raise UserError(f"the detail is one of {', '.join(DETAIL)}, and the projection one of {', '.join(PROJECTIONS)}")
        grid, times, width = DETAIL[quality]
        look = {"size": size, "projection": projection, "times": times, "width": width, "opacity": float(opacity),
                "tint": str(colour).lower() == "palette", "unlit": bool(unlit), "axes": axes}
        look["recipe"] = {"target": lasting(text, atoms), "name": kind, "rep": rep, "size": size, "quality": quality, "projection": projection,
                          "colour": str(colour), "opacity": float(opacity), "unlit": bool(unlit)}
        atoms = atoms.filter(atoms.residues.polymer_types != 0) if len(atoms) else atoms
        ours = [m["model"] for m in made.values()]
        others = [s for s in models if rep == "surface" and isinstance(s, Surface) and not hasattr(s, "atoms") and s not in ours
                  and s.triangles is not None and len(s.triangles)
                  and (s.display or any(m.get("model3d") is s for m in made.values()))]  # maps and other surfaces
        ready = []
        try:
            for structure, part in atoms.by_structure if len(atoms) else ():
                if rep == "cartoon":
                    v, n = ribbon_mesh(structure, part.unique_residues)
                else:
                    v, n = surface_mesh(structure, part, grid if len(part) < 40000 else max(grid, .7))
                ready.append(build(v, n, structure, structure.scene_position, rep, kind, look, part))
            for s in others:
                t = s.masked_triangles
                ready.append(build(s.vertices[t].astype(np.float32), s.normals[t].astype(np.float32), s.parent,
                                   s.scene_position, rep, kind, look, None, s))
            if not ready:
                raise UserError(f"no protein, nucleic acid or surface in '{text}'")
        finally:
            for k in [k for k, m in made.items() if m["model"] is None]:
                del made[k]
        free(atoms, others, rep)
        for m, parent, source in ready:
            model = m["model"]
            if source is None:
                hide(m, m["cover"])
            else:
                model.position = source.position
                source.display = False
            made[model.name] = m
            ses.models.add([model], parent=parent)
        count = sum(len(m["model"].triangles) for m, _, _ in ready)
        ses.logger.info(f"MolNympheas: {kind} on {text}, {count} triangles, {time.time() - clock:.1f} s")
        return [m["model"] for m, _, _ in ready]

    def recolour(selection):
        clean()
        objects = ObjectsArg.parse(selection, session())[0] if isinstance(selection, str) else selection
        hit = [m for m in made.values() if m["atoms"] is not None and m["cover"].intersects(objects.atoms)]
        for m in hit:
            paint(m)
        return len(hit)

    def studio(on):
        """Direct light plus soft shadows. The settings of the session come back when it is turned off."""
        view = session().main_view
        if on and not before:
            before.update(vars(view.lighting))
            run(session(), "lighting full", log=False)
            view.lighting.depth_cue = False
        elif not on and before:
            vars(view.lighting).update(before)
            before.clear()
        view.update_lighting = view.redraw_needed = True

    # ---------------------------------------------------------- sessions
    def spans(structure, atoms):
        """Atoms as ranges of their place in the structure."""
        places = np.sort(structure.atoms.indices(atoms))
        places = places[places >= 0]
        cuts = np.flatnonzero(np.diff(places) != 1) + 1
        return [[int(part[0]), int(part[-1])] for part in np.split(places, cuts) if len(part)]

    def lasting(text, atoms):
        """What is selected changes: name the residues instead."""
        if text.strip().lower() not in ("sel", "selected") or not len(atoms):
            return text
        from chimerax.atomic.args import concise_residue_spec
        return concise_residue_spec(session(), atoms.unique_residues)

    def recipe(m, full=None):
        """What it takes to make this material again, or this part of it. None if an older copy of this script made it."""
        if not m.get("recipe"):
            return None
        x = dict(m["recipe"], on=bool(m["model"].display))
        if m["atoms"] is None:
            return dict(x, model=m["model3d"].id_string)
        s, cover = m["structure"], full
        if full is None:
            full, cover = m["full"], m["cover"]
        return dict(x, model=s.id_string, atoms=s.num_atoms, full=spans(s, full), cover=spans(s, cover))

    def recipes():
        """All of them, and how many cannot be made again."""
        clean()
        out = [recipe(m) for m in made.values()]
        return [x for x in out if x], out.count(None)

    def update(target, **new):
        """New settings for the materials already on the target. Where the target is a part of one, only that part changes."""
        clean()
        objects, _, rest = ObjectsArg.parse(target, session())
        if rest.strip():
            raise UserError(f"'{target}' is not a selection")
        atoms, models, todo, count = objects.atoms, list(objects.models), [], 0
        reach, gone = {"surface": [], "cartoon": []}, []
        have = {m["rep"] for m in made.values() if m["atoms"] is not None and m["cover"].intersects(atoms)}
        for m in made.values():
            if m["atoms"] is None:
                if (m["model3d"] in models or m["model"] in models) and m.get("recipe"):
                    count += 1
                    todo.append(dict(recipe(m), axes=None, **{k: v for k, v in new.items() if k != "rep"}))  # has no cartoon
                continue
            part = m["cover"].intersect(atoms)
            if len(part) and m.get("recipe"):
                again, other = kit["renew"](m["recipe"], have, new)
                if not again:
                    continue
                count += 1
                whole = len(part) == len(m["cover"])
                x = recipe(m, None if whole else part)
                if not whole:
                    x["target"] = lasting(target, part)
                for y in again:
                    todo.append(dict(x, **{k: y[k] for k in {"rep", "opacity", *new}}, axes=None))
                    reach[y["rep"]].append(m["full"] if whole else part)
                if other:
                    gone.append((part, m["rep"]))
            elif m.get("recipe") and any(m["cover"].intersects(a) for a in reach[m["rep"]]):
                todo.append(recipe(m))  # lies on one that is made again: it has to come back on top
                reach[m["rep"]].append(m["full"])
        wrong = rebuild(todo)
        for part, rep in gone if not wrong else ():
            free(part, (), rep)
        return count, wrong

    def rebuild(todo):
        """Make materials again, in the same order. Returns what went wrong."""
        from chimerax.core.objects import Objects
        wrong, models = [], {m.id_string: m for m in session().models.list()}
        for x in todo:
            try:
                model = models.get(x["model"])
                if model is None or model.num_atoms != x["atoms"] if "atoms" in x else model is None:
                    raise ValueError(f"model #{x['model']} is missing or has changed")
                if "atoms" in x:
                    pick = [model.atoms[np.concatenate([np.arange(a, b + 1) for a, b in x[k]])] for k in ("full", "cover")]
                    objects = Objects(atoms=pick[0])
                else:
                    objects = Objects(models=[model])
                objects.spec = str(x.get("target") or (lasting("sel", pick[0]) if "atoms" in x else f"#{x['model']}"))
                new = material(x["name"], objects, x["rep"], x["size"], x["quality"], x["colour"], x["projection"],
                               x["opacity"], x["unlit"], x.get("axes"))
                if "atoms" in x and len(pick[0]) > len(pick[1]):
                    free(pick[0].subtract(pick[1]), (), x["rep"])
                if not x.get("on", True):
                    for m in new:
                        m.display = False
            except Exception as e:
                wrong.append(f"{x.get('name')}: {e}")
        return wrong

    def scene_out():
        """The ChimeraX session as it would be without the materials, which are made again."""
        import io
        clean()
        seen, kinds, out = [], {type(m["model"]) for m in made.values()}, io.BytesIO()
        for m in made.values():  # what is shown now, to come back to it
            seen.append(([(s, part, s.show_atoms.intersect(part)) for s, part in m["surfaces"] if not s.deleted],
                         (m["residues"], m["residues"].ribbon_displays.copy()) if m["residues"] is not None else None,
                         (m["model3d"], m["model3d"].display) if m["model3d"] is not None else None))
        try:
            for m in made.values():
                give_back(m)
            for k in kinds:
                k.SESSION_WARN = False
            session().save(out, version=3)
        finally:
            for k in kinds:
                k.SESSION_WARN = True
            for surfaces, ribbon, model3d in seen:
                for s, part, shown in surfaces:
                    s.hide(part)
                    if len(shown):
                        s.show(shown)
                if ribbon:
                    ribbon[0].ribbon_displays = ribbon[1]
                if model3d:
                    model3d[0].display = model3d[1]
        return out.getvalue()

    def scene_in(data):
        """Replace the ChimeraX session."""
        import io
        session().restore(io.BytesIO(data), resize_window=False, clear_log=False)
        clean()
        before.clear()

    def command(session, name, target, on="", size=0, detail="normal", projection="box", tint=False, opacity=None,
                unlit=False):
        """Put a material or a picture on proteins, nucleic acids and surfaces."""
        material(name, target, on, size, detail, "palette" if tint else "own", projection, opacity, unlit)

    # ------------------------------------------------------------ lights
    lamps_on = chimerax.__dict__.setdefault("_mn_lights", {})
    seen = lamps_on.setdefault("seen", {})  # id of a drawing -> the drawing and how it was

    covers = lamps_on.setdefault("covers", [])  # thin copies laid over the atoms and the bonds: the lights colour these

    def instances():
        """The drawings of the atoms, of the bonds and of the dashed bonds on screen: one ball or one rod, repeated."""
        from chimerax.atomic import AtomicStructure, PseudobondGroup
        out = []
        for x in session().models.list():
            if x.deleted or not x.visible:
                continue
            for d in ((x._atoms_drawing, x._bonds_drawing) if isinstance(x, AtomicStructure) else
                      (x._pbond_drawing,) if isinstance(x, PseudobondGroup) else ()):
                if d is not None and d.vertices is not None and len(d.positions) and d.display:
                    out.append((x, d))
        return out

    def look_of(d):
        return d.positions, d.colors, d.display_positions

    def same_look(a, b):
        return all(x is y for x, y in zip(a, b))

    def uncover(some=None):
        for c in list(covers if some is None else some):
            covers.remove(c)
            try:
                c["d"].__dict__.pop("draw_self", None)  # drawn by ChimeraX again
                if c["cover"].parent is not None:
                    c["cover"].parent.remove_drawing(c["cover"])
            except Exception as e:  # closed meanwhile
                print(f"MolNympheas: {e}")

    def highlight(c):
        """The outline of the selected atoms, which the copy would hide."""
        c["marked"] = mark = c["d"].highlighted_positions
        c["cover"].highlighted_triangles_mask = None if mark is None or not mark[c["rows"]].any() else np.repeat(mark[c["rows"]], c["each"])

    def cover(x, d):
        """The copies are drawn in place of the original, which stays there for the mouse."""
        shown, alpha = np.array(d.display_positions, bool), d.colors[:, 3]
        balls = d is getattr(x, "_atoms_drawing", None)
        dashes = d is getattr(x, "_pbond_drawing", None)
        large = np.linalg.norm(d.positions.opengl_matrices()[:, 0, :3], axis=1) > .6 if balls else np.zeros(len(shown), bool)
        new = []
        for clear in (False, True):
            for big in (False, True):
                rows = np.flatnonzero(shown & (alpha > 0) & ((alpha < 255) == clear) & (large == big))
                if len(rows):
                    new.append(copy_of(x, d, rows, balls, dashes, big, clear))
        if not new or None in new:  # too many of them
            for c in new:
                if c:
                    x.remove_drawing(c["cover"])
            return
        # Under the copy, the original would show its inside, lit by ChimeraX, where the front of the view cuts a stick
        d.draw_self = lambda renderer, draw_pass: None
        for c in new:
            c["look"] = look_of(d)
            highlight(c)
        covers.extend(new)

    def copy_of(x, d, rows, balls, dashes, big, clear):
        if balls:
            many = len(rows)
            shape = kit["ball"]((3 if many < 300 else 2 if many < 4000 else 1) if big else 2 if many < 300 else 1)
            normal = shape
        elif dashes:
            shape, normal = d.vertices[d.triangles].astype(float), d.normals[d.triangles].astype(float)
        else:
            low, high = float(d.vertices[:, 2].min()), float(d.vertices[:, 2].max())
            shape = kit["tube"]((low, (low + high) / 2, high))
            normal = shape * [1, 1, 0]
        if len(rows) * len(shape) > MAX_TRIANGLES * 2:
            print(f"MolNympheas: too many atoms or bonds to light in {x.name}: they keep the lights of ChimeraX")
            return None
        # flat sides are a little inside the round shape: push them out
        out = np.ones(3)
        if balls:
            side = np.cross(shape[:, 1] - shape[:, 0], shape[:, 2] - shape[:, 0])
            out *= 1.004 / (np.abs((side * shape[:, 0]).sum(1)) / np.linalg.norm(side, axis=1)).min()
        elif not dashes:
            out[:2] = 1.004 / math.cos(math.pi / 16)
        both = np.round(np.concatenate([shape.reshape(-1, 3), normal.reshape(-1, 3)], 1), 5)
        first, back = np.unique(both, axis=0, return_index=True, return_inverse=True)[1:]
        normal, corner = normal.reshape(-1, 3)[first], shape.reshape(-1, 3)[first]
        m = d.positions.opengl_matrices()[rows].astype(np.float64)
        v = np.einsum("vk,mkj->mvj", corner * out, m[:, :3, :3]) + m[:, None, 3, :3]
        n = np.einsum("vk,mkj->mvj", normal, m[:, :3, :3])
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        t = back.reshape(1, -1, 3) + (np.arange(len(rows)) * len(corner))[:, None, None]
        new = Drawing("lit " + d.name)
        new.pickable = new.casts_shadows = False
        new.skip_bounds = True
        new.set_geometry(v.reshape(-1, 3).astype(np.float32), n.reshape(-1, 3).astype(np.float32), t.reshape(-1, 3).astype(np.int32))
        deep = None
        if big and not clear:
            line(new, corner, new.triangles, m, d.colors[rows])
            deep = buried_in(v, m[:, 3, :3], np.linalg.norm(m[:, 0, :3], axis=1), back.reshape(-1, 3))
        x.add_drawing(new)
        return {"x": x, "d": d, "cover": new, "rows": rows, "each": len(shape), "clear": clear, "deep": deep,
                "colours": np.repeat(d.colors[rows], len(corner), axis=0)}

    INSIDE = .45  # where the front of the view cuts a sphere: a plain, darker shade of its colour

    def line(new, corner, t, m, colours):
        """A plain lining inside the spheres. Only a cut shows it."""
        inner = Drawing("inside " + new.name)
        inner.pickable = inner.casts_shadows = inner.use_lighting = False
        inner.skip_bounds = True
        v = np.einsum("vk,mkj->mvj", corner * .985, m[:, :3, :3]) + m[:, None, 3, :3]
        v = v.reshape(-1, 3).astype(np.float32)
        inner.set_geometry(v, new.normals, t)
        plain = np.repeat(colours, len(corner), axis=0)
        plain[:, :3] = plain[:, :3] * INSIDE + .5
        inner.vertex_colors = plain
        new.add_drawing(inner)

    def buried_in(v, centres, sizes, back):
        """The points of each sphere well inside another one, with all the triangles around them. v: spheres x points x 3."""
        from scipy.spatial import cKDTree
        pairs = cKDTree(centres).query_pairs(2 * float(sizes.max()), output_type="ndarray")
        pairs = np.concatenate([pairs, pairs[:, ::-1]])
        pairs = pairs[np.linalg.norm(centres[pairs[:, 0]] - centres[pairs[:, 1]], axis=1) < sizes[pairs].sum(1)]
        under = np.zeros(v.shape[:2], bool)
        for k in range(0, len(pairs), 20000):
            i, j = pairs[k:k + 20000].T
            gap = v[i] - centres[j][:, None]
            np.logical_or.at(under, i, np.einsum("ijk,ijk->ij", gap, gap) < (sizes[j][:, None] * .97) ** 2)
        shown = ~under[:, back].all(2)  # spheres x triangles
        out = np.ones_like(under)
        for corner in range(back.shape[1]):
            for tri, point in enumerate(back[:, corner]):
                out[:, point] &= ~shown[:, tri]
        return out.ravel()

    def watch(*_):
        """Before each image: a copy must not stay behind when its atoms move, change or go."""
        try:
            gone = [c for c in covers if c["x"].deleted or not c["d"].display or not same_look(look_of(c["d"]), c["look"])]
            uncover(gone)
            for c in covers:
                if c["d"].highlighted_positions is not c["marked"]:
                    highlight(c)
        except Exception as e:
            uncover()
            print(f"MolNympheas: {e}")

    def lightable():
        """What is on screen: our materials, the ribbons and the surfaces. Atoms and bonds: see cover."""
        from chimerax.atomic import AtomicStructure
        ours, out = {id(m["model"]): m for m in made.values()}, []
        for x in session().models.list():
            if x.deleted or not x.visible:
                continue
            d = x._ribbons_drawing if isinstance(x, AtomicStructure) else x if isinstance(x, Surface) or id(x) in ours else None
            if d is None or not d.display or d.vertices is None or d.triangles is None or d.normals is None or not len(d.triangles):
                continue
            if id(x) not in ours and (d.texture is not None or d.display_style != d.Solid):
                continue
            out.append((x, d, ours.get(id(x))))
        return out

    def touched(was):
        """Has ChimeraX given new colours to what we lit? It writes those of a ribbon in the same array."""
        now = was["d"].vertex_colors
        return now is not was["lit"] or now is not None and not np.array_equal(now, was["copy"])

    def catch_up(was, whole):
        """Keep the colours given since, without the lights that are in the others."""
        d = was["d"]
        if was["lit"] is None or not touched(was):
            return
        now, copy = d.vertex_colors, was["copy"]
        if now is not None:
            now = now.copy()
            if not whole and len(now) == len(copy):  # a part of a surface: the rest is as we lit it
                old = np.empty_like(now)
                old[:] = was["colour"] if was["colours"] is None else was["colours"]
                same = (now[:, :3] == copy[:, :3]).all(1)
                now[same, :3] = old[same, :3]
        was.update(colours=now, colour=np.array(d.color))

    def gather():
        for x in session().models.list():  # a ribbon is drawn again only when the screen is
            redraw = getattr(x, "update_graphics_if_needed", None) or getattr(x, "_update_graphics_if_needed", None)
            if redraw and (hasattr(x, "_ribbons_drawing") or hasattr(x, "_pbond_drawing")):
                redraw()
        parts, handle = [], []
        for x, d, m in lightable():
            was = seen.get(id(d))
            if was is None:
                was = seen[id(d)] = {"d": d, "colours": d.vertex_colors, "colour": np.array(d.color), "use": d.use_lighting, "lit": None, "copy": None, "gain": 1.}
            else:
                catch_up(was, m is not None or d is not x)
            used, back = np.unique(d.masked_triangles, return_inverse=True)
            if not len(used):
                continue
            place = x.scene_position
            p, n = place.transform_points(d.vertices[used].astype(np.float64)), place.transform_vectors(d.normals[used].astype(np.float64))
            smooth = kit["flat_normals"](p, back.reshape(-1, 3))
            smooth *= np.where((smooth * n).sum(1) < 0, -1, 1)[:, None]
            alpha = m["alpha"] if m else was["colour"][3] if was["colours"] is None else was["colours"][used, 3].min()
            parts.append((p, n, smooth, alpha == 255))
            handle.append((was, m, used))
        uncover()
        lamps_on["instances"] = []
        for x, d in instances():
            cover(x, d)
            lamps_on["instances"].append((d, look_of(d)))
        for c in covers:
            place, new = c["x"].scene_position, c["cover"]
            p, n = place.transform_points(new.vertices.astype(np.float64)), place.transform_vectors(new.normals.astype(np.float64))
            parts.append((p, n, n, not c["clear"]))
            handle.append(({"d": new, "colours": c["colours"], "gain": 1., "deep": c["deep"]}, None, np.arange(len(p))))
        return parts, np.array(session().main_view.camera.position.axes()), handle

    def dress_again(d, m, gain):
        """The texture of a material, brighter: a lamp can only take light away from it."""
        picture = m["picture"]
        if gain > 1:
            picture = np.clip(np.arange(256) * gain + .5, 0, 255).astype(np.uint8)[picture]
        texture = TiledTexture(np.ascontiguousarray(picture))
        texture.levels = m["levels"]
        old, d.texture = d.texture, texture
        if old is not None and session().main_view.render.make_current():
            old.delete_texture()

    def show_lit(handle, lits):
        for (was, m, used), lit in zip(handle, lits):
            d = was["d"]
            if m and m.get("picture") is not None and was["gain"] == 1:
                top = np.percentile(m["picture"][::7, ::7].max(2), 99)
                gain = float(np.clip(255 / max(top, 1), 1, kit["gain"]))
                if gain > 1.05:
                    was["gain"] = gain
                    dress_again(d, m, gain)
            colours = was["colours"]
            out = np.empty((len(d.vertices), 4), np.uint8)
            out[:] = [255, 255, 255, m["alpha"]] if colours is None and m else was["colour"] if colours is None else colours
            if m and m.get("picture") is not None:
                lit = kit["tone"](lit, np.full((1, 3), 1 / was["gain"]))
            else:
                lit = kit["tone"](lit, out[used, :3] / 255.)
                if was.get("deep") is not None:
                    lit[was["deep"]] = INSIDE
            out[used, :3] = np.clip(out[used, :3] * (lit / was["gain"]) + .5, 0, 255)
            d.vertex_colors = was["lit"] = out
            was["copy"] = out.copy()
            d.use_lighting = False
        lamps_on["sign"] = {id(d): (id(d.vertices), id(d.vertex_colors), id(d.triangle_mask)) for _, d, _ in lightable()}
        session().main_view.redraw_needed = True

    def dark():
        uncover()
        ours = {id(m["model"]): m for m in made.values()}
        for key, was in list(seen.items()):
            d = was["d"]
            try:
                if getattr(d, "deleted", False) or d.vertices is None:
                    continue
                d.use_lighting = was["use"]
                catch_up(was, key in ours or not isinstance(d, Surface))
                if was["colours"] is None:
                    d.vertex_colors = None
                    d.color = was["colour"]
                elif len(was["colours"]) == len(d.vertices):
                    d.vertex_colors = was["colours"]
                if was["gain"] > 1 and key in ours:
                    dress_again(d, ours[key], 1)
            except Exception as e:  # closed meanwhile
                print(f"MolNympheas: {e}")
        seen.clear()

    def stale():
        """Has something on screen changed since the lights were set?"""
        now, then, balls = lightable(), lamps_on.get("instances", []), instances()
        if len(balls) != len(then) or any(d is not old or not same_look(look_of(d), look) for (_, d), (old, look) in zip(balls, then)):
            return True
        return {id(d): (id(d.vertices), id(d.vertex_colors), id(d.triangle_mask)) for _, d, _ in now} != lamps_on.get("sign") or any(
            touched(w) for w in seen.values() if w["lit"] is not None and not getattr(w["d"], "deleted", False) and w["d"].display)

    session = chimerax_session
    lights = kit["make_lights"](lamps_on, gather, show_lit, dark)
    lights["stale"] = stale

    def saving(on):
        """ChimeraX saves its own session: without the lights, which would stay in the colours."""
        if on and lamps_on.pop("saving", False):
            lights["change"](on=True)
        elif not on and lamps_on["on"]:
            lamps_on["saving"] = True
            lights["off"]()
    for old in lamps_on.pop("handlers", []):
        old.remove()
    lamps_on["handlers"] = [session().triggers.add_handler("begin save session", lambda *_: saving(False)),
                            session().triggers.add_handler("end save session", lambda *_: saving(True)),
                            session().triggers.add_handler("new frame", watch)]
    material, recolour, update, rebuild = map(lights["follows"], (material, recolour, update, rebuild))
    scene_out = lights["without"](scene_out)

    def light_command(session, name="on"):
        """Lamps around the molecule. "on" places them again from the present view."""
        try:
            lights["command"](name)
        except ValueError as e:
            raise UserError(str(e))
    register("mollights", CmdDesc(optional=[("name", EnumOf(("on", "off", *(k.lower() for k in lights["presets"]))))],
                                  synopsis="lamps around the molecule (MolNympheas Beta)"), light_command, logger=session().logger)
    register("molmaterial", CmdDesc(
        required=[("name", StringArg), ("target", ObjectsArg)],
        keyword=[("on", EnumOf(("surface", "cartoon", "both"))), ("size", Bounded(FloatArg, .2, 5)), ("detail", EnumOf(tuple(DETAIL))),
                 ("projection", EnumOf(PROJECTIONS)), ("tint", BoolArg), ("opacity", Bounded(FloatArg, 0, 1)), ("unlit", BoolArg)],
        synopsis="put a material or a picture on proteins and surfaces (MolNympheas Beta)"), command, logger=session().logger)
    clean()
    return {"material": material, "studio": studio, "made": made, "recolour": recolour, "lit": before, "clean": clean,
            "recipes": recipes, "rebuild": rebuild, "scene_out": scene_out, "scene_in": scene_in,
            "update": update, "buried": buried, "lights": lights}


MAT = None
if ENV != "standalone":
    try:
        MAT = make_materials()
    except Exception as e:
        print(f"MolNympheas Warning: materials are not available. {e}")


def share_boxes(w, h):
    """Rectangles of the card: picture, title, palette strip, bottom line."""
    m = round(min(w, h) * 0.05)
    line, strip, title = round(m * 0.8), round(m * 1.3), round(m * 1.1)
    y_line = h - m - line
    y_strip = y_line - round(m * 0.4) - strip
    y_title = y_strip - round(m * 0.35) - title
    return (QRectF(m, m, w - 2 * m, y_title - m * 1.4), QRectF(m, y_title, w - 2 * m, title),
            QRectF(m, y_strip, w - 2 * m, strip), QRectF(m, y_line, w - 2 * m, line))


def share_card(w, h, image, colors, title, palette, back, credit):
    """Paint the card. image may be None: the palette then fills its place."""
    out = QtGui.QImage(w, h, _e(QtGui.QImage, "Format", "Format_RGB32"))
    bg = QtGui.QColor(back)
    dark = 0.299 * bg.redF() + 0.587 * bg.greenF() + 0.114 * bg.blueF() < 0.5
    ink, soft = QtGui.QColor("#FFFFFF" if dark else INK), QtGui.QColor("#BDB8CC" if dark else MUTED)
    out.fill(bg)
    pic, r_title, r_strip, r_line = share_boxes(w, h)
    p = QtGui.QPainter(out)
    p.setRenderHint(Antialias)
    p.setRenderHint(SmoothPix)

    def bars(r, radius):
        path = QtGui.QPainterPath()
        path.addRoundedRect(r, radius, radius)
        p.save()
        p.setClipPath(path)
        seg = r.width() / len(colors)
        for i, c in enumerate(colors):
            p.fillRect(QRectF(r.left() + i * seg, r.top(), seg + 1, r.height()), QtGui.QColor(c))
        p.restore()

    def text(r, s, px, color, align, weight):
        f = ui_font(round(px), weight)
        p.setFont(f)
        p.setPen(color)
        p.drawText(r, align | AlignVCenter, QtGui.QFontMetrics(f).elidedText(s, ElideRight, int(r.width())))

    if image is None:
        bars(pic, r_strip.height() * 0.3)
    else:
        k = min(pic.width() / image.width(), pic.height() / image.height())
        iw, ih = image.width() * k, image.height() * k
        p.drawImage(QRectF(pic.center().x() - iw / 2, pic.center().y() - ih / 2, iw, ih), image)
        bars(r_strip, r_strip.height() * 0.25)
    text(r_title, title, r_title.height() * 0.78, ink, AlignLeft, WDemi)
    half = r_line.width() * (0.62 if credit else 1.0)
    text(QRectF(r_line.left(), r_line.top(), half, r_line.height()), palette, r_line.height() * 0.62, soft,
         AlignLeft, WMedium)
    if credit:
        text(QRectF(r_line.left() + half, r_line.top(), r_line.width() - half, r_line.height()),
             "made with MolNympheas", r_line.height() * 0.62, soft, AlignRight, WMedium)
    p.end()
    return out


class ShareDialog(QtWidgets.QDialog):
    """Stays open beside the structure, so the view can be turned and captured again."""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner, self.image, self.card, self._shot = owner, None, None, None
        self.setWindowTitle("Share card")
        self.preview = QtWidgets.QLabel()
        self.preview.setAlignment(AlignCenter)
        self.preview.setFixedSize(500, 440)
        self.preview.setStyleSheet(f"background:{SURFACE}; border-radius:10px;")
        self.title = QtWidgets.QLineEdit()
        self.title.setPlaceholderText("Name of the structure, PDB code")
        self.palette_name = QtWidgets.QLineEdit()
        self.palette_name.setPlaceholderText("Name of the palette")
        self.size_box, self.back_box = QtWidgets.QComboBox(), QtWidgets.QComboBox()
        for key, name, _, _ in SHARE_SIZES:
            self.size_box.addItem(name, key)
        for key, name in SHARE_BACKS:
            self.back_box.addItem(name, key)
        for x in (self.title, self.palette_name, self.size_box, self.back_box):
            x.setProperty("cls", "fld")
        self.ray = QtWidgets.QCheckBox("Ray-trace (sharper, can be slow)")
        self.ray.setVisible(ENV == "pymol")
        self.credit = QtWidgets.QCheckBox("Add “made with MolNympheas”")
        self.credit.setChecked(prefs_read().get("share_credit", True) is not False)
        self.shoot = mk_btn("Capture the view again", icon="refresh")
        self.shoot.setVisible(ENV != "standalone")
        pick = mk_btn("Use a picture…", icon="upload")
        self.note = mk_label("", "hint", wrap=True)
        self.note.setMinimumHeight(34)
        save, copy_img, copy_txt = mk_btn("Save PNG…", icon="download"), mk_btn("Copy image", icon="copy"), \
            mk_btn("Copy post text", icon="copy")
        for b in (self.shoot, pick, save, copy_img, copy_txt):
            b.setAutoDefault(False)
        form = QtWidgets.QVBoxLayout()
        form.setSpacing(6)
        for name, x in (("Title", self.title), ("Palette", self.palette_name), ("Format", self.size_box),
                        ("Background", self.back_box)):
            form.addWidget(mk_label(name, "lbl"))
            form.addWidget(x)
        form.addSpacing(6)
        for x in (self.credit, self.ray, self.shoot, pick, self.note):
            form.addWidget(x)
        form.addStretch(1)
        for x in (save, copy_img, copy_txt):
            form.addWidget(x)
        lay = hbox(self.preview, margins=(16, 16, 16, 16), spacing=16)
        lay.addLayout(form, 1)
        self.setLayout(lay)

        self.poll = QtCore.QTimer(self)
        self.poll.timeout.connect(self._poll)
        self.title.textChanged.connect(lambda _: self.redraw())
        self.palette_name.textChanged.connect(lambda _: self.redraw())
        self.back_box.currentIndexChanged.connect(lambda _: self.redraw())
        self.size_box.currentIndexChanged.connect(lambda _: (self.redraw(), self.capture()))
        self.ray.toggled.connect(lambda _: self.capture())
        self.credit.toggled.connect(lambda on: (prefs_write(share_credit=bool(on)), self.redraw()))
        self.shoot.clicked.connect(self.capture)
        pick.clicked.connect(self.pick_image)
        save.clicked.connect(self.save)
        copy_img.clicked.connect(self.copy_image)
        copy_txt.clicked.connect(lambda: self.copy_text())

    def start(self):
        """Fill in what is known, then take the picture."""
        self.colors = list(self.owner.cur_pal())
        self.title.setText(self.owner.structure_name())
        self.palette_name.setText(self.owner.palette_label())
        self.redraw()
        self.show()
        self.raise_()
        self.capture()

    def dims(self):
        return SHARE_SIZES[max(0, self.size_box.currentIndex())][2:]

    def back_color(self):
        key = self.back_box.itemData(self.back_box.currentIndex())
        if key == "scene" and self.image is not None:
            c = self.image.pixelColor(0, 0)
            if c.alpha() == 255:
                return c.name()
            if ENV == "pymol":  # a see-through picture: ask PyMOL for the colour behind it
                try:
                    return rgb_to_hex(*cmd.get_color_tuple(cmd.get("bg_rgb")))
                except Exception:
                    pass
        return "#15131C" if key == "dark" else "#FFFFFF"

    def redraw(self):
        w, h = self.dims()
        self.card = share_card(w, h, self.image, self.colors, self.title.text().strip(),
                               self.palette_name.text().strip(), self.back_color(), self.credit.isChecked())
        d = _dpr()
        pm = QtGui.QPixmap.fromImage(self.card).scaled(
            int((self.preview.width() - 20) * d), int((self.preview.height() - 20) * d),
            _e(Qt, "AspectRatioMode", "KeepAspectRatio"), _e(Qt, "TransformationMode", "SmoothTransformation"))
        pm.setDevicePixelRatio(d)
        self.preview.setPixmap(pm)

    # -- picture
    def capture(self, *_):
        if ENV == "standalone":
            self.note.setText("Outside PyMOL and ChimeraX, use a picture of your structure.")
            return
        self._drop_shot()
        r = share_boxes(*self.dims())[0]
        w, h = int(r.width()), int(r.height())
        folder = tempfile.mkdtemp(prefix="molnympheas_")
        path = os.path.join(folder, "view.png")
        self._shot = (path, time.time() + 15)
        self.note.setText("Capturing the view…")
        QtWidgets.QApplication.setOverrideCursor(_e(Qt, "CursorShape", "WaitCursor"))
        try:
            if ENV == "pymol":
                cmd.png(path, width=w, height=h, ray=int(self.ray.isChecked()), quiet=1)
            else:
                run(chimerax_session(), f'save "{path}" width {w} height {h} supersample 3')
        except Exception as e:
            self._drop_shot()
            self.note.setText(f"Could not capture the view: {esc(e)}")
            return
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
        self.poll.start(100)  # PyMOL may write the file only at its next redraw
        self._poll()

    def _poll(self):
        if self._shot is None:
            self.poll.stop()
            return
        path, limit = self._shot
        img = QtGui.QImage(path) if os.path.exists(path) else None
        if img is not None and not img.isNull():
            self._drop_shot()
            self.image = img
            self.note.setText("")
            self.redraw()
        elif time.time() > limit:
            self._drop_shot()
            self.note.setText("The view could not be captured. Try Ray-trace, or use a picture." if ENV == "pymol"
                              else "The view could not be captured. Use a picture instead.")

    def _drop_shot(self):
        self.poll.stop()
        if self._shot is not None:
            shutil.rmtree(os.path.dirname(self._shot[0]), ignore_errors=True)
            self._shot = None

    def done(self, r):
        self._drop_shot()
        super().done(r)

    def pick_image(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Picture of the structure", "",
                                                        "Pictures (*.png *.jpg *.jpeg *.tif *.tiff)")
        if not path:
            return
        img = QtGui.QImage(path)
        if img.isNull():
            self.note.setText("This file is not a picture that can be read.")
            return
        self._drop_shot()
        self.image = img
        self.note.setText("")
        self.redraw()

    # -- output
    def save(self):
        base = re.sub(r"[^\w-]+", "_", self.title.text()).strip("_") or "molnympheas"
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Save the card", f"{base}_card.png", "PNG (*.png)")
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        self.note.setText(f"Saved to {esc(path)}" if self.card.save(path, "PNG") else f"Could not write {esc(path)}")

    def copy_image(self):
        QtWidgets.QApplication.clipboard().setImage(self.card)
        self.note.setText("Image copied. Paste it into your post.")

    def copy_text(self):
        pal = self.palette_name.text().strip()
        QtWidgets.QApplication.clipboard().setText(
            (self.title.text().strip() or "My structure") + (f", coloured with {pal}" if pal else "") +
            f".\n\nMade with MolNympheas, a free palette picker for PyMOL and ChimeraX: https://github.com/{REPO}")
        self.note.setText("Text copied. Add a sentence about your structure.")


# ==========================================
# HELP TEXTS
# ==========================================
_GEST = ("<p style='color:%s;font-size:11px;margin-top:6px'><b>On every colour:</b> click to apply to the target · "
         "hover for Copy / Edit / ⋯ · double-click to edit · right-click for all actions. "
         "The pink name under a colour shows where you applied it.<br>"
         "<b>Share card</b> puts the structure and its palette in one picture, ready to post.</p>") % MUTED
HELP = {
    "light": "<b>Lights</b><p>Lamps around the molecule, as in a 3D program. They light what is on screen, with or without a material: "
             "the colours you choose in the other tabs stay and follow.</p><ul>"
             "<li><b>Lights on</b> starts them. <b>Looks</b> are ready-made sets to start from.</li>"
             "<li><b>Drag a lamp</b> in the three views: from the front, from above and from the right side. \"you\" shows where you look from.</li>"
             "<li><b>Size</b>: a large panel gives soft shadows, a small one hard shadows. <b>Fill</b> clears the shadows everywhere.</li>"
             "<li>The lamps turn with the molecule. <b>Place from this view</b> puts them back for the way you look now.</li>"
             + ("<li>In PyMOL, press <b>Refresh</b> after a change typed in the console, and turn the lights off before you show or hide something. "
                "A .pse saved with the lights on opens lit, as a picture of them: <b>Save session</b> keeps the lamps themselves. Cartoons, surfaces, sticks and spheres are lit; "
                "lines, dots and meshes stay flat.</li>" if ENV == "pymol" else "") +
             "<li>In the command line: <code>mollights three-point</code>, <code>mollights off</code>.</li></ul>",
    "cmap": "<b>Colormaps</b><p>Takes evenly spaced colours from a scientific colormap. Use the Colours counter to choose how many.</p><ul>"
            "<li><b>Sequential</b>: values that only go up, such as B-factor, pLDDT or residue number.</li>"
            "<li><b>Diverging</b>: values with a meaningful middle, such as charge or a difference between two states. "
            "The <b>dark centre</b> maps (berlin, managua, vanimo) work best on a black background.</li>"
            "<li><b>Qualitative</b>: separate things such as chains, domains or ligands. The colours are taken in order.</li>"
            "<li><b>Range</b> trims the ends of the map, useful when the palest or darkest colours disappear against "
            "your background. <b>⇄</b> reverses the map.</li>"
            "<li>Type in the list to search by name or family. <b>CVD-safe</b> maps stay readable for colour-blind viewers.</li></ul>" + _GEST,
    "harm": "<b>Harmony</b><p>Builds a palette from one <b>seed</b> colour and a <b>rule</b>. Drag the seed around the wheel or type a hex code.</p><ul>"
            "<li><b>Colour wheel</b> rules place hues at fixed angles. <b>Light &amp; shade</b> keeps one hue. "
            "<b>Mood</b> sets the overall feel. <b>For structures</b> rules are built for chains, domains and data.</li>"
            "<li><b>Spread</b>: how far apart neighbouring hues are. <b>Variation</b>: how much the lightness changes "
            "between colours. Sliders that don't apply to the rule are greyed out.</li>"
            "<li><b>Lightness</b> and <b>Vibrance</b> shift the whole palette. The presets set both for common uses.</li>"
            "<li><b>Perceptual</b> makes every colour look equally strong. <b>Classic HSV</b> is the v5 behaviour.</li>"
            "<li><b>Order → Max contrast</b> puts very different colours side by side, useful when neighbouring chains "
            "touch. <b>Vary</b> gives a new variant of the same rule.</li></ul>" + _GEST,
    "trend": "<b>Trends</b><p>Ready-made palettes chosen by people: designers, artists and online communities.</p><ul>"
             "<li><b>Lospec</b> is read live from the web when you open it, then kept on this "
             "computer for a day. <b>⟳</b> checks for new ones now. Only the list is requested: nothing about your "
             "session is sent.</li>"
             "<li><b>My palettes</b> holds the ones you keep. The <b>heart</b> saves the palette on screen, from any tab. "
             "Right-click a card to rename or delete it. PyMOL and ChimeraX share this list.</li>"
             "<li>All other lists are built in and work offline: paintings (<b>Met</b>, <b>MoMA</b>), films (<b>Wes "
             "Anderson</b>, <b>Studio Ghibli</b>), graphic design, landscapes, the 348 combinations of "
             "<b>Sanzo Wada</b> and the most loved palettes of <b>COLOURlovers</b>.</li>"
             "<li>These palettes are made to look good. The <b>eye</b> icon shows how any of them looks to colour-blind "
             "viewers. For numeric values, Colormaps are a better choice.</li>"
             "<li>Asking for more colours than the palette has adds lighter and darker versions of its own colours.</li>"
             "</ul>" + _GEST,
    "custom": "<b>Custom</b><p>Your own palette, edited colour by colour.</p><ul>"
              "<li><b>+</b> adds a colour. Double-click a colour, or use its pencil icon, to type or paste a hex code.</li>"
              "<li>Right-click a colour to pick it from a colour dialog, paste from the clipboard, duplicate or delete it.</li>"
              "<li>From Colormaps, Harmony or Trends, double-click any colour to copy that whole palette here for editing.</li>"
              "<li><b>Import…</b> reads JSON, GIMP .gpl, Adobe .ase, CSS, CSV or a plain list of hex codes. <b>Paste</b> does "
              "the same with copied text. Press the <b>heart</b> to keep your palette in Trends › My palettes.</li><li>Export (download icon) saves JSON, a hex list, Adobe ASE, or PyMOL / "
              "ChimeraX scripts.</li></ul>" + _GEST,
    "mat": "<b>Materials</b><p>Gives the target a relief and a pattern. Made for covers, posters and posts: in a scientific "
           "figure, a pattern can be mistaken for data.</p><ul>"
           "<li><b>Click a material</b> to put it on the target. A texture brings its own colours.</li>"
           "<li>Clay, leather, brick, wood and marble take the colours of the structure. Colour it in any other tab: they "
           "follow.</li>"
           "<li><b>Surface</b> and <b>Cartoon</b> can each have their own material: choose one, click a material, then do the other. "
           "<b>Both</b> puts the same on the two. Lower the opacity of the surface to see the cartoon inside.</li>"
           "<li><b>Projection</b>: <b>Box</b> has no seam and suits most materials. <b>Planar</b> projects from where you look, "
           "<b>Spherical</b> and <b>Cylindrical</b> wrap around, with the seam at the back. Turn the molecule first, then click "
           "the material. With these three, size 1.0 shows your picture once over the whole target.</li>"
           "<li><b>Size</b>: 1.0 is the normal size. <b>Detail</b>: Fast to try things, Fine for the final picture. "
           "<b>Opacity</b>: under 100 %, you see through the material.</li>"
           "<li><b>Applied</b> shows which material is on what. Click one to get its target and its settings back, change them, "
           "then press <b>Update</b>. When the target is only a part of a material, only that part changes.</li>"
           "<li><b>Add yours</b>: select together the pictures of one texture (colour, normal, AO, height). Roughness and "
           "metallic pictures are not used: neither program can show them.</li>"
           + ("<li><b>In ChimeraX</b> pictures stay sharp, even in Fast. Density maps and other surfaces "
              "work too. In the command line: <code>molmaterial brick #1/A on cartoon size 0.6 opacity 0.5</code>. The name "
              "can be the folder of a texture set.</li>" if ENV == "chimerax" else "") +
           "<li><b>Studio light</b> sets soft lights; untick it to get your own back.</li>"
           + ("<li>Each material is an extra model. Close it, or press Remove, and what it covered comes back. ChimeraX does not "
              "save materials in its own sessions: use <b>Save session</b> at the top of this window.</li></ul>" if ENV == "chimerax" else
              "<li>The structure is never changed: each material is an extra object called mat_…</li></ul>"),
    "render": "<b>Render</b><p>Rendering presets for the whole PyMOL session, inspired by ChimeraX's look. They change "
              "lighting, shadows and background, not your colours.</p><ul>"
              "<li><b>Cartoon</b> and <b>Surface</b> are for working on screen.</li>"
              "<li><b>Publication</b> switches to a white background with outlines. Then type <code>ray 2400</code> in PyMOL.</li>"
              "<li><b>Ligand highlight</b> greys the protein so the ligand stands out.</li>"
              "<li>Each mode replaces your current lighting settings.</li></ul>",
}

PRESETS = [("Surfaces · pastel", 0.12, 0.6), ("Cartoon · vivid", 0.0, 1.25), ("Print · muted", -0.05, 0.7),
           ("Dark background", 0.15, 1.15), ("Reset", 0.0, 1.0)]


# ==========================================
# MAIN WINDOW
# ==========================================
NO_PALETTE = ("render", "mat", "light")


def np_axes(x):
    """The three directions of a view read from a file, or nothing."""
    if isinstance(x, list) and len(x) == 3 and all(isinstance(a, list) and len(a) == 3 for a in x):
        out = [[float(v) for v in a] for a in x]
        if all(.9 < sum(v * v for v in a) < 1.1 for a in out):
            return out
    return None


class LampPad(QtWidgets.QWidget):
    """The molecule seen from the front, from above or from the side, with the lamps around it. Drag one to move it."""
    # title, what goes right, what goes down (axis and direction), where you are, help
    VIEWS = {"front": ("From the front", ("x", 1), ("y", -1), None, "Seen from where you look: drag a lamp left or right, up or down"),
             "top": ("From above", ("x", 1), ("z", 1), "AlignHCenter", "Seen from above: drag a lamp left or right, towards you (down) or behind (up)"),
             "side": ("From the right side", ("z", -1), ("y", -1), "AlignLeft",
                      "Seen from the right, you are on the left: drag a lamp towards you (left) or behind (right), up or down")}
    moved = Signal(int, object)
    picked = Signal(int)
    SPAN = 3.4  # radii of the molecule from the middle to the edge

    def __init__(self, view):
        super().__init__()
        self.title, self.right, self.down, self.you, tip = self.VIEWS[view]
        self.lamps, self.now, self.hold = [], 0, False
        self.setFixedSize(218, 218)
        self.setCursor(PointingHand)
        self.setToolTip(tip)

    def set_lamps(self, lamps, now):
        self.lamps, self.now = lamps, now
        self.update()

    def spot(self, x):
        c = self.width() / 2.0
        k = c / self.SPAN
        edge = c - 9
        a, b = (x[axis] * way * k for axis, way in (self.right, self.down))
        return QPointF(c + min(max(a, -edge), edge), c + min(max(b, -edge), edge))

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(Antialias)
        w = self.width()
        c, k = w / 2.0, w / 2.0 / self.SPAN
        p.setPen(QtGui.QPen(QtGui.QColor(LINE), 1))
        p.setBrush(QtGui.QColor(SURFACE))
        p.drawRoundedRect(QRectF(.5, .5, w - 1, w - 1), 10, 10)
        g = QtGui.QRadialGradient(c - k * .3, c - k * .35, k * 1.5)
        g.setColorAt(0, QtGui.QColor("#FFFFFF"))
        g.setColorAt(1, QtGui.QColor("#B9B1C9"))
        p.setPen(NoPen)
        p.setBrush(QtGui.QBrush(g))
        p.drawEllipse(QPointF(c, c), k, k)
        p.setPen(QtGui.QColor(MUTED))
        p.setFont(ui_font(10))
        p.drawText(QRectF(8, 6, w - 16, 16), self.title)
        if self.you:
            p.drawText(QRectF(8, w - 22 if self.you == "AlignHCenter" else c - 8, w - 16, 16), _e(Qt, "AlignmentFlag", self.you), "you")
        for i in sorted(range(len(self.lamps)), key=lambda i: i == self.now):
            x = self.lamps[i]
            q = self.spot(x)
            p.setPen(QtGui.QPen(QtGui.QColor(ACCENT if i == self.now else LINE), 1.2))
            p.drawLine(q, QPointF(c, c))
            p.setPen(QtGui.QPen(QtGui.QColor(ACCENT if i == self.now else INK), 2.4 if i == self.now else 1.2))
            p.setBrush(QtGui.QColor(x["color"]))
            p.drawRoundedRect(QRectF(q.x() - 8, q.y() - 8, 16, 16), *((3, 3) if x["kind"] == "panel" else (8, 8)))
            p.setPen(QtGui.QColor(INK))
            p.setFont(ui_font(10, WDemi))
            p.drawText(QRectF(q.x() - 8, q.y() - 8, 16, 16), AlignCenter, str(i + 1))
        p.end()

    def mousePressEvent(self, e):
        q = _pos(e)
        near = sorted(((self.spot(x) - q).manhattanLength(), i != self.now, i) for i, x in enumerate(self.lamps))
        if near and near[0][0] < 24:
            self.hold = True
            self.picked.emit(near[0][2])

    def mouseMoveEvent(self, e):
        if self.hold:
            c = self.width() / 2.0
            k, q = c / self.SPAN, _pos(e)
            a, b = (min(max((v - c) / k, -self.SPAN), self.SPAN) for v in (q.x(), q.y()))
            self.moved.emit(self.now, {self.right[0]: a * self.right[1], self.down[0]: b * self.down[1]})

    def mouseReleaseEvent(self, _):
        self.hold = False


class MolNympheasUI(QtWidgets.QMainWindow):
    TABS = ("cmap", "harm", "trend", "custom", "mat", "light", "render")
    trend_loaded = Signal(str, object, str)
    update_done = Signal(str, object, str, object)

    def __init__(self):
        super().__init__()
        self.setObjectName("mnRoot")
        self.setWindowTitle(f"MolNympheas Beta {APP_VERSION} — {ENV_NAMES.get(ENV, 'Standalone')}")
        self.setStyleSheet(QSS + arrow_qss())
        self.setMinimumWidth(720)

        # --- state
        self.tab = self.last_tab = "cmap"
        self.mat_rep, self.mat_paint = "surface", {}
        self._names_seen = None
        self.pal = {"cmap": [], "harm": [], "trend": [], "custom": OKABE_ITO[:6]}
        self.hist = {k: {"u": [], "r": []} for k in ("cmap", "harm", "trend", "custom")}
        self.n = {"cmap": 7, "harm": 6, "trend": 5}
        self.catalogue = build_catalogue()
        self.cat_by_name = {e.name: e for e in self.catalogue}
        first = "viridis" if "viridis" in self.cat_by_name else self.catalogue[0].name
        self.cm = {"name": first, "rev": False, "a": 0.0, "b": 1.0}
        self.hs = {"seed": "#D63F79", "rule": "split", "engine": "oklch", "spread": 30, "variation": 0.5,
                   "light": 0.0, "vib": 1.0, "order": "gen", "jitter": 0}
        self.tr_state = {"src": "all", "mood": "any", "page": 0, "sel": None}
        self.tr_lists = {k: list(s[3]()) for k, s in TREND_SOURCES.items() if s[3]}
        self.tr_lists["all"] = [i for v in list(self.tr_lists.values()) for i in v]
        self.tr_view = []
        self.tr_busy = set()
        self.tr_err = {}
        self.tr_fresh = set()
        self.trend_loaded.connect(self.on_trend_loaded)
        self.up_busy, self.release = False, None
        self.share_dlg = None
        self.session_path = ""
        self.update_done.connect(self.on_update_done)
        self.pts = []
        self.assign = {}
        self._snap = None
        self._pix_cache = {}
        self._msg_timer = QtCore.QTimer(self)
        self._msg_timer.setSingleShot(True)
        self._msg_timer.timeout.connect(lambda: (setattr(self, "_flash", False), self.hint()))
        self._flash = False

        self._build()
        self.refresh_targets()
        self.gen_cmap(False)
        self.pts = harmony_points(self.hs["seed"], self.hs["rule"], self.n["harm"], self.hs)
        self.pal["harm"] = [p["hex"] for p in self.pts]
        self.sync_cmap_ui()
        self.sync_harm_ui()
        self.tr_state["sel"] = self.tr_lists["all"][0]
        self.n["trend"] = len(self.tr_state["sel"]["colors"])
        self.gen_trend(False)
        self.switch_tab("cmap")
        self.resize(760, 640)
        QtCore.QTimer.singleShot(2000, self.auto_check_updates)

    # ------------------------------------------------------------------ build
    def _build(self):
        central = QtWidgets.QFrame()
        central.setObjectName("mnCentral")
        self.setCentralWidget(central)
        root = QtWidgets.QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.ribbon = Ribbon()
        root.addWidget(self.ribbon)

        # header
        self.logo = Logo()
        title = QtWidgets.QLabel("MolNympheas Beta")
        title.setFont(ui_font(15, WDemi))
        self.env_btn = mk_btn(f"{ENV_NAMES.get(ENV, 'Standalone')} · {APP_VERSION}", "env")
        self.env_btn.setToolTip("Version and updates")
        self.env_btn.clicked.connect(self.about_menu)
        self.update_btn = mk_btn("", "update")
        self.update_btn.clicked.connect(self.offer_update)
        self.update_btn.hide()
        self.target = TargetCombo(lambda: self.refresh_targets(quiet=True))
        self.target.setProperty("cls", "fld")
        self.target.setEditable(True)
        self.target.setMaxVisibleItems(20)
        self._target_timer = QtCore.QTimer(self)
        self._target_timer.timeout.connect(self.auto_refresh_targets)
        self._target_timer.start(3000)
        self.target.setMinimumWidth(170)
        self.target.setToolTip("Object or selection the colours are applied to. You can type any selection.")
        self.target.currentTextChanged.connect(lambda _: self.hint())
        ref = mk_ib("refresh", "Refresh objects and selections")
        ref.clicked.connect(lambda: self.refresh_targets(announce=True))
        root.addLayout(hbox(self.logo, title, self.env_btn, self.update_btn, None, mk_label("Target", "lbl"), self.target, ref,
                            margins=(16, 12, 16, 10), spacing=8))

        # tabs + help
        tabs = mk_frame("tabs")
        tl = hbox(margins=(4, 4, 4, 4), spacing=4)
        tabs.setLayout(tl)
        self.tab_group = QtWidgets.QButtonGroup(self)
        self.tab_btns = {}
        for key, name in zip(self.TABS, ("Colormaps", "Harmony", "Trends", "Custom", "Materials", "Lights", "Render")):
            b = mk_btn(name, "tab")
            b.setCheckable(True)
            b.clicked.connect(lambda _=False, k=key: self.switch_tab(k))
            self.tab_group.addButton(b)
            tl.addWidget(b, 1)
            self.tab_btns[key] = b
        if ENV == "chimerax" or not RENDER_TAB:
            self.tab_btns["render"].hide()
        if MAT is None:
            self.tab_btns["mat"].hide()
            self.tab_btns["light"].hide()
        self.help_btn = mk_ib("help", "Help for this tab", checkable=True, size=18)
        self.help_btn.toggled.connect(self.render_help)
        self.save_btn = mk_btn("Save session", icon="save")
        self.save_btn.setToolTip("Keep everything in one file: the 3D scene, the materials and their textures, the palettes and this window")
        self.save_btn.clicked.connect(self.save_session)
        self.open_btn = mk_ib("folder", "Open a session saved here", size=18)
        self.open_btn.clicked.connect(self.open_session)
        row = hbox(tabs, self.save_btn, self.open_btn, self.help_btn, margins=(16, 0, 16, 0), spacing=6)
        row.setStretch(0, 1)
        root.addLayout(row)

        # everything below the tabs scrolls, so nothing gets squeezed on small screens
        scroll = QtWidgets.QScrollArea()
        scroll.setObjectName("mnScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(_e(QtWidgets.QFrame, "Shape", "NoFrame"))
        scroll.setHorizontalScrollBarPolicy(ScrollOff)
        body = FitBody()
        body.setObjectName("mnBody")
        self.body = body
        scroll.setWidget(body)
        top = root
        root = QtWidgets.QVBoxLayout(body)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        top.addWidget(scroll, 1)

        self.help = mk_frame("help")
        self.help_text = QtWidgets.QLabel()
        self.help_text.setWordWrap(True)
        self.help_text.setOpenExternalLinks(False)
        close = mk_ib("x", "Close help", size=14)
        close.clicked.connect(lambda: self.help_btn.setChecked(False))
        hl = hbox(self.help_text, margins=(14, 10, 8, 10), spacing=6)
        hl.addWidget(close, 0, AlignTop)
        hl.setStretch(0, 1)
        self.help.setLayout(hl)
        self.help.hide()
        wrap = QtWidgets.QVBoxLayout()
        wrap.setContentsMargins(16, 10, 16, 0)
        wrap.addWidget(self.help)
        root.addLayout(wrap)

        # panels
        self.panels = {"cmap": self._panel_cmap(), "harm": self._panel_harm(),
                       "trend": self._panel_trend(), "custom": self._panel_custom(), "mat": self._panel_mat(), "light": self._panel_light(),
                       "render": self._panel_render()}
        for p in self.panels.values():
            root.addWidget(p)

        # workspace
        self.work = QtWidgets.QWidget()
        wl = QtWidgets.QVBoxLayout(self.work)
        wl.setContentsMargins(16, 6, 16, 12)
        wl.setSpacing(6)
        wl.addWidget(mk_frame("hline"))
        stepper = mk_frame("stepper")
        self.n_minus = mk_ib("minus", "One colour fewer", size=14)
        self.n_plus = mk_ib("plus", "One colour more", size=14)
        self.n_val = QtWidgets.QLabel("7")
        self.n_val.setFont(ui_font(13, WDemi))
        self.n_val.setMinimumWidth(22)
        self.n_val.setAlignment(AlignCenter)
        stepper.setLayout(hbox(self.n_minus, self.n_val, self.n_plus, margins=(2, 2, 2, 2), spacing=0))
        self.n_minus.clicked.connect(lambda: self.step_count(-1))
        self.n_plus.clicked.connect(lambda: self.step_count(1))
        self.undo_btn = mk_ib("undo", "Undo (Ctrl+Z)")
        self.redo_btn = mk_ib("redo", "Redo (Ctrl+Shift+Z)")
        self.undo_btn.clicked.connect(lambda: self.history(-1))
        self.redo_btn.clicked.connect(lambda: self.history(1))
        self.cvd_btn = mk_ib("eye", "Colour-vision check")
        self.cvd_btn.clicked.connect(self.show_cvd)
        self.keep_btn = mk_ib("heart", "Save to My palettes")
        self.keep_btn.clicked.connect(self.keep_palette)
        copy_all = mk_ib("copy", "Copy the whole palette as a Python list")
        copy_all.clicked.connect(self.copy_all)
        self.export_btn = mk_ib("download", "Export palette")
        self.export_btn.clicked.connect(self.export_menu)
        self.share_btn = mk_btn("Share card", icon="share")
        self.share_btn.setToolTip("Make a picture of the structure with its palette, ready to post")
        self.share_btn.clicked.connect(self.share)
        wl.addLayout(hbox(mk_label("Colours", "lbl"), stepper, None, self.undo_btn, self.redo_btn,
                          mk_frame("vline"), self.cvd_btn, self.keep_btn, copy_all, self.export_btn, 4, self.share_btn, spacing=4))
        self.tiles_host = QtWidgets.QWidget()
        self.tiles = FlowLayout(self.tiles_host, 8, 6)
        wl.addWidget(self.tiles_host)
        self.session_host = QtWidgets.QWidget()
        self.session = FlowLayout(self.session_host, 6, 6)
        wl.addWidget(self.session_host)
        root.addWidget(self.work)
        root.addStretch(1)
        root = top

        # footer / status
        foot = mk_frame("footer")
        self.msg = mk_label("", "msg", wrap=True)
        self.metric_lbl = mk_label("", "metric")
        self.metric_lbl.setToolTip("Smallest perceptual distance between two colours (OKLab ΔE), in normal vision and "
                               "for deuteranopia. Below 6 they are hard to tell apart.")
        fl = hbox(self.msg, self.metric_lbl, margins=(16, 8, 16, 8), spacing=12)
        fl.setStretch(0, 1)
        foot.setLayout(fl)
        root.addWidget(foot)

        z = QShortcut(QtGui.QKeySequence(_e(QtGui.QKeySequence, "StandardKey", "Undo")), self)
        z.activated.connect(lambda: self.history(-1))
        y = QShortcut(QtGui.QKeySequence(_e(QtGui.QKeySequence, "StandardKey", "Redo")), self)
        y.activated.connect(lambda: self.history(1))

    def _panel(self):
        w = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(w)
        lay.setContentsMargins(16, 14, 16, 6)
        lay.setSpacing(12)
        return w, lay

    def _panel_cmap(self):
        w, lay = self._panel()
        self.cmap_btn = PickerButton()
        self.cmap_popup = PickerPopup(self, self.cmap_entries, search=f"Search {len(self.catalogue)} colormaps")
        self.cmap_popup.chosen.connect(self.choose_cmap)
        self.cmap_btn.clicked.connect(lambda: self.cmap_popup.open_below(self.cmap_btn))
        self.rev_btn = mk_ib("swap", "Reverse the colormap", checkable=True)
        self.rev_btn.toggled.connect(self.toggle_reverse)
        lay.addLayout(hbox(self.cmap_btn, self.rev_btn))
        self.range = RangeSlider()
        self.range.changed.connect(self.on_range)
        self.range_lbl = QtWidgets.QLabel("0.00 – 1.00")
        self.range_lbl.setFont(mono_font(11))
        self.range_lbl.setMinimumWidth(90)
        r = hbox(mk_label("Range", "lbl"), self.range, self.range_lbl, spacing=10)
        r.setStretch(1, 1)
        lay.addLayout(r)
        return w

    def _panel_harm(self):
        w, lay = self._panel()
        seed = mk_frame("seedbox")
        self.seed_sw = QtWidgets.QPushButton()
        self.seed_sw.setProperty("cls", "swatch")
        self.seed_sw.setFixedSize(28, 28)
        self.seed_sw.setCursor(PointingHand)
        self.seed_sw.setToolTip("Pick the seed colour")
        self.seed_sw.clicked.connect(self.pick_seed)
        self.seed_hex = QtWidgets.QLineEdit()
        self.seed_hex.setProperty("cls", "seedhex")
        self.seed_hex.setFont(mono_font(13))
        self.seed_hex.setFixedWidth(82)
        self.seed_hex.setMaxLength(9)
        self.seed_hex.setToolTip("Seed hex code. Press Enter to apply.")
        self.seed_hex.editingFinished.connect(self.seed_typed)
        paste = mk_ib("paste", "Paste a hex code from the clipboard", size=14)
        paste.clicked.connect(self.paste_seed)
        seed.setLayout(hbox(self.seed_sw, self.seed_hex, paste, margins=(3, 3, 3, 3), spacing=1))
        self.rule_btn = PickerButton()
        self.rule_popup = PickerPopup(self, self.rule_entries, width=420)
        self.rule_popup.chosen.connect(self.choose_rule)
        self.rule_btn.clicked.connect(lambda: self.rule_popup.open_below(self.rule_btn))
        r1 = hbox(seed, self.rule_btn)
        r1.setStretch(1, 1)
        lay.addLayout(r1)

        self.wheel = HueWheel()
        self.wheel.dragged.connect(self.wheel_drag)
        self.wheel.released.connect(self.wheel_release)
        cap = mk_label("Drag to turn the seed", "cap")
        cap.setAlignment(AlignCenter)
        wb = QtWidgets.QVBoxLayout()
        wb.setSpacing(4)
        wb.addWidget(self.wheel, 0, AlignCenter)
        wb.addWidget(cap)

        grid = QtWidgets.QGridLayout()
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(10)
        self.sliders = {}
        specs = [("spread", "Spread", 10, 90, 1, lambda v: f"{v}°"),
                 ("variation", "Variation", 0, 100, 100.0, lambda v: f"{v}%"),
                 ("light", "Lightness", -25, 25, 100.0, lambda v: f"{v:+d}" if v else "0"),
                 ("vib", "Vibrance", 30, 160, 100.0, lambda v: f"{v}%")]
        for idx, (key, name, lo, hi, scale, fmt) in enumerate(specs):
            box = QtWidgets.QWidget()
            bl = QtWidgets.QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(4)
            nl = mk_label(name, "hint")
            nl.setFont(ui_font(12))
            vl = mk_label("", "val")
            vl.setFont(mono_font(11))
            s = QtWidgets.QSlider(Horizontal)
            s.setRange(lo, hi)
            s.setCursor(PointingHand)
            s.valueChanged.connect(lambda v, k=key: self.on_slider(k, v))
            s.sliderPressed.connect(self.snapshot)
            s.sliderReleased.connect(lambda: self.gen_harm(True, base=self._take_snap()))
            bl.addLayout(hbox(nl, None, vl))
            bl.addWidget(s)
            grid.addWidget(box, idx // 2, idx % 2)
            self.sliders[key] = (s, vl, scale, fmt, box)
        hg = hbox(spacing=18)
        hg.addLayout(wb)
        hg.addLayout(grid, 1)
        lay.addLayout(hg)

        seg = mk_frame("seg")
        sl = hbox(margins=(2, 2, 2, 2), spacing=0)
        seg.setLayout(sl)
        self.eng_btns = {}
        eg = QtWidgets.QButtonGroup(self)
        for key, name, tip in (("oklch", "Perceptual", "Hue steps that look even to the eye (OKLCH)"),
                               ("hsv", "Classic HSV", "Classic HSV maths, as in v5")):
            b = mk_btn(name, "segb")
            b.setCheckable(True)
            b.setToolTip(tip)
            b.clicked.connect(lambda _=False, k=key: self.set_harm("engine", k))
            eg.addButton(b)
            sl.addWidget(b)
            self.eng_btns[key] = b
        self.order = QtWidgets.QComboBox()
        self.order.setProperty("cls", "fld")
        for key, name in (("gen", "As generated"), ("contrast", "Max contrast between neighbours"),
                          ("hue", "By hue"), ("light", "Light to dark")):
            self.order.addItem(name, key)
        self.order.setSizeAdjustPolicy(_e(QtWidgets.QComboBox, "SizeAdjustPolicy",
                                          "AdjustToMinimumContentsLengthWithIcon"))
        self.order.setMinimumContentsLength(14)
        self.order.currentIndexChanged.connect(lambda i: self.set_harm("order", self.order.itemData(i)))
        vary = mk_btn("Vary", icon="shuffle")
        vary.setToolTip("Small random shifts in hue and lightness. Undo to go back.")
        vary.clicked.connect(self.vary)
        lay.addLayout(hbox(seg, 6, mk_label("Order", "lbl"), self.order, vary, None, spacing=8))

        self.preset_btns = []
        host = QtWidgets.QWidget()
        flow = FlowLayout(host, 6, 6)
        plab = mk_label("Presets", "lbl")
        plab.setFixedHeight(26)
        flow.addWidget(plab)
        for name, light, vib in PRESETS:
            b = mk_btn(name, "chip")
            b.setIconSize(QSize(28, 8))
            b.clicked.connect(lambda _=False, l=light, v=vib, nm=name: self.apply_preset(l, v, nm))
            flow.addWidget(b)
            self.preset_btns.append((b, light, vib))
        lay.addWidget(host)
        return w

    def _panel_trend(self):
        w, lay = self._panel()
        self.tr_btn = PickerButton()
        self.tr_popup = PickerPopup(self, lambda: [
            {"id": k, "group": s[0], "name": s[1], "current": k == self.tr_state["src"]} for k, s in TREND_SOURCES.items()],
            width=300)
        self.tr_popup.setFixedHeight(452)
        self.tr_popup.chosen.connect(self.choose_trend_source)
        self.tr_btn.clicked.connect(lambda: self.tr_popup.open_below(self.tr_btn))
        self.tr_refresh = mk_ib("refresh", "Check the web for new palettes")
        self.tr_refresh.clicked.connect(lambda: self.load_trend(force=True))
        self.tr_mood = QtWidgets.QComboBox()
        self.tr_mood.setProperty("cls", "fld")
        self.tr_mood.setMinimumWidth(160)
        for key, name, _ in MOODS:
            self.tr_mood.addItem(name, key)
        self.tr_mood.currentIndexChanged.connect(lambda i: self.set_trend_mood(self.tr_mood.itemData(i)))
        surprise = mk_btn("Surprise me", icon="shuffle")
        surprise.setToolTip("Pick a random palette from this list")
        surprise.clicked.connect(self.surprise)
        r = hbox(self.tr_btn, self.tr_refresh, mk_label("Mood", "lbl"), self.tr_mood, surprise)
        r.setStretch(0, 1)
        lay.addLayout(r)
        self.tr_grid = TrendGrid()
        self.tr_grid.chosen.connect(lambda i: self.choose_trend(self.tr_grid.items[i]))
        self.tr_grid.turned.connect(self.turn_trend_page)
        self.tr_grid.menu.connect(lambda i, pos: self.trend_menu(self.tr_grid.items[i], pos))
        lay.addWidget(self.tr_grid)
        self.tr_status = mk_label("", "cap")
        self.tr_prev = mk_ib("left", "Previous page", size=14)
        self.tr_next = mk_ib("right", "Next page", size=14)
        self.tr_prev.clicked.connect(lambda: self.turn_trend_page(-1))
        self.tr_next.clicked.connect(lambda: self.turn_trend_page(1))
        self.tr_page_lbl = mk_label("", "cap")
        lay.addLayout(hbox(self.tr_status, None, self.tr_prev, self.tr_page_lbl, self.tr_next, spacing=4))
        return w

    def _panel_custom(self):
        w, lay = self._panel()
        load, paste = mk_btn("Import…", icon="upload"), mk_btn("Paste", icon="copy")
        load.setToolTip("Open a palette file: JSON, GIMP .gpl, Adobe .ase, .pal, CSS, CSV or a list of hex codes")
        paste.setToolTip("Read every hex code in the copied text, or a coolors.co address")
        load.clicked.connect(self.load_palette)
        paste.clicked.connect(self.paste_palette)
        lay.addLayout(hbox(mk_label("Build a palette tile by tile. Double-click a tile to type a hex code.", "hint"),
                           None, paste, load))
        return w

    def _panel_mat(self):
        w, lay = self._panel()
        self.mat_btns = {}
        host = QtWidgets.QWidget()
        self.mat_cards = FlowLayout(host, 6, 6)
        lay.addWidget(host)
        seg = mk_frame("seg")
        sl = hbox(margins=(3, 3, 3, 3), spacing=2)
        seg.setLayout(sl)
        self.mat_group, self.mat_rep_btns = QtWidgets.QButtonGroup(self), {}
        self.mat_auto = False
        for key, name, tip in (("surface", "Surface", "The surface only. A material on the cartoon stays."),
                               ("cartoon", "Cartoon", "The cartoon only. A material on the surface stays."),
                               ("both", "Both", "The surface and the cartoon. The opacity is that of the surface: the cartoon shows through.")):
            b = mk_btn(name, "segb")
            b.setToolTip(tip)
            b.setCheckable(True)
            b.setChecked(key == "surface")
            b.clicked.connect(lambda _=False, k=key: self.set_mat_rep(k))
            self.mat_group.addButton(b)
            self.mat_rep_btns[key] = b
            sl.addWidget(b)
        self.mat_proj = QtWidgets.QComboBox()
        self.mat_proj.setProperty("cls", "fld")
        for key, name in (("box", "Box"), ("spherical", "Spherical"), ("cylindrical", "Cylindrical"), ("planar", "Planar")):
            self.mat_proj.addItem(name, key)
        self.mat_proj.setToolTip("Box: from six sides, no seam. The others follow the present view: turn the molecule first.")
        self.mat_size = QtWidgets.QSlider(Horizontal)
        self.mat_size.setRange(3, 30)
        self.mat_size.setValue(10)
        self.mat_size_lbl = mk_label("1.0", "val")
        self.mat_size_lbl.setMinimumWidth(26)
        self.mat_size.valueChanged.connect(lambda v: self.mat_size_lbl.setText(f"{v / 10:.1f}"))
        self.mat_detail = QtWidgets.QComboBox()
        self.mat_detail.setProperty("cls", "fld")
        for key, name in (("fast", "Fast"), ("normal", "Normal"), ("fine", "Fine")):
            self.mat_detail.addItem(name, key)
        self.mat_detail.setCurrentIndex(1)
        self.mat_detail.setToolTip("Fast to try things, Fine for the final picture")
        self.mat_opacity = QtWidgets.QSlider(Horizontal)
        self.mat_opacity.setRange(10, 100)
        self.mat_opacity.setSingleStep(5)
        self.mat_opacity.setValue(100)
        self.mat_opacity.setToolTip("Less than 100 % lets you see what is behind or inside")
        self.mat_opacity_lbl = mk_label("100 %", "val")
        self.mat_opacity_lbl.setMinimumWidth(40)
        self.mat_opacity.valueChanged.connect(lambda v: self.mat_opacity_lbl.setText(f"{v} %"))
        self.mat_light = QtWidgets.QCheckBox("Studio light")
        self.mat_light.setToolTip("Soft lights for the whole session. Untick to get your own settings back.")
        self.mat_light.setChecked(bool(MAT and MAT["lit"]))
        self.mat_light.toggled.connect(lambda on: MAT["studio"](on))
        r = hbox(mk_label("On", "lbl"), seg, mk_label("Projection", "lbl"), self.mat_proj,
                 mk_label("Size", "lbl"), self.mat_size, self.mat_size_lbl, spacing=10)
        r.setStretch(5, 1)
        lay.addLayout(r)
        self.mat_update = mk_btn("Update", icon="refresh")
        self.mat_update.setToolTip("Give these settings to the materials already on the target. Planar, spherical and cylindrical "
                                   "take the present view.")
        self.mat_update.clicked.connect(self.update_material)
        off, wipe, ray = mk_btn("Remove from target"), mk_btn("Remove all"), mk_btn("Ray-trace")
        ray.setVisible(ENV == "pymol")
        off.clicked.connect(lambda: self.put_material("none"))
        wipe.clicked.connect(lambda: self.put_material("none", "all"))
        ray.clicked.connect(self.ray_view)
        r = hbox(mk_label("Detail", "lbl"), self.mat_detail, mk_label("Opacity", "lbl"), self.mat_opacity, self.mat_opacity_lbl,
                 self.mat_light, spacing=10)
        r.setStretch(3, 1)
        lay.addLayout(r)
        lay.addLayout(hbox(self.mat_update, off, wipe, None, ray))
        self.mat_on_host, self.mat_on_seen, self.mat_names_seen = QtWidgets.QWidget(), None, None
        self.mat_on = FlowLayout(self.mat_on_host, 6, 6)
        lay.addWidget(self.mat_on_host)
        return w

    def _panel_light(self):
        w, lay = self._panel()
        self.lamps = [dict(x) for x in MAT["lights"]["store"]["lamps"]] if MAT else []
        self.lamp_now, self.lamp_quiet = 0, False
        self.light_timer = QtCore.QTimer(self)
        self.light_timer.setSingleShot(True)
        self.light_timer.timeout.connect(self.shine)
        self.light_on = mk_btn("Lights on")
        self.light_on.setCheckable(True)
        self.light_on.setToolTip("Light what is on screen with these lamps. Off: everything is as it was.")
        self.light_on.clicked.connect(self.toggle_lights)
        self.light_again = mk_btn("Refresh", icon="refresh")
        self.light_again.setToolTip("Light again after a change made elsewhere, and set the shine for the present view. The lamps do not move.")
        self.light_again.clicked.connect(lambda: self.shine(now=True, again=True))
        self.light_aim = mk_btn("Place from this view")
        self.light_aim.setToolTip("The lamps turn with the molecule. This puts them back around it as drawn here, for the way you look now.")
        self.light_aim.clicked.connect(lambda: self.shine(aim=True, now=True))
        ray = mk_btn("Ray-trace")
        ray.setVisible(ENV == "pymol")
        ray.clicked.connect(self.ray_view)
        lay.addLayout(hbox(self.light_on, self.light_again, self.light_aim, None, ray))
        looks = QtWidgets.QWidget()
        flow = FlowLayout(looks, 6, 6)
        flow.addWidget(mk_label("Looks", "lbl"))
        for name in MAT["lights"]["presets"] if MAT else ():
            b = mk_btn(name, "chip")
            b.setIcon(QtGui.QIcon(dots_pixmap([x["color"] for x in MAT["lights"]["presets"][name][1]], 14, round_=True)))
            b.clicked.connect(lambda _=False, n=name: self.light_look(n))
            flow.addWidget(b)
        lay.addWidget(looks)
        self.pads = {view: LampPad(view) for view in LampPad.VIEWS}
        for pad in self.pads.values():
            pad.picked.connect(self.pick_lamp)
            pad.moved.connect(lambda i, at: self.move_lamp(i, **at))
        lay.addLayout(hbox(*self.pads.values(), None, spacing=12))
        side, bars = QtWidgets.QVBoxLayout(), QtWidgets.QVBoxLayout()
        side.setSpacing(10)
        bars.setSpacing(10)
        self.lamp_host = QtWidgets.QWidget()
        self.lamp_row = FlowLayout(self.lamp_host, 6, 6)
        side.addWidget(self.lamp_host)
        self.lamp_kind = QtWidgets.QComboBox()
        self.lamp_kind.setProperty("cls", "fld")
        for key, name in (MAT["lights"]["kinds"] if MAT else {}).items():
            self.lamp_kind.addItem(name, key)
        self.lamp_kind.setToolTip("Panel and disc: soft light from an area. Point: a bulb, sharp shadows. Sun: the same light everywhere.")
        self.lamp_kind.currentIndexChanged.connect(lambda _: self.edit_lamp(kind=self.lamp_kind.currentData()))
        self.lamp_color = mk_btn("Colour")
        self.lamp_color.clicked.connect(self.choose_lamp_color)
        self.lamp_del = mk_btn("Remove")
        self.lamp_del.setToolTip("Remove this lamp")
        self.lamp_del.clicked.connect(self.remove_lamp)
        side.addLayout(hbox(self.lamp_kind, self.lamp_color, None, self.lamp_del))

        def slider(name, low, high, tip, change, text):
            bar, val = QtWidgets.QSlider(Horizontal), mk_label(text(low), "val")
            bar.setRange(low, high)
            bar.setToolTip(tip)
            val.setMinimumWidth(44)
            bar.valueChanged.connect(lambda v: (val.setText(text(v)), change(v)))
            label = mk_label(name, "lbl")
            label.setMinimumWidth(74)
            row = hbox(label, bar, val, spacing=8)
            row.setStretch(1, 1)
            bars.addLayout(row)
            return bar
        self.lamp_power = slider("Intensity", 0, 300, "A lamp that is closer also lights more", lambda v: self.edit_lamp(power=v), lambda v: f"{v} %")
        self.lamp_size = slider("Size", 0, 40, "Large: soft shadows. Small: hard shadows. A point has no size.",
                                lambda v: self.edit_lamp(size=v / 10), lambda v: f"{v / 10:.1f}")
        self.lamp_fill = slider("Fill", 0, 100, "Light from everywhere, for the whole scene: it clears the shadows", lambda v: self.edit_lamp(), lambda v: f"{v} %")
        side.addStretch(1)
        bars.addStretch(1)
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(18)
        row.addLayout(side, 1)
        row.addLayout(bars, 1)
        lay.addLayout(row)
        self.sync_lamps()
        return w

    def sync_lamps(self):
        """The lamps, and the settings of the chosen one."""
        if not MAT:
            return
        self.lamp_quiet = True
        store, some = MAT["lights"]["store"], bool(self.lamps)
        self.lamp_now = min(self.lamp_now, max(0, len(self.lamps) - 1))
        self.light_on.setChecked(store["on"])
        self.light_on.setText("Lights off" if store["on"] else "Lights on")
        for b in (self.light_again, self.light_aim):
            b.setEnabled(store["on"])
        self.mat_light.setEnabled(not store["on"] or ENV != "pymol")
        self.lamp_row.clear()
        for i, x in enumerate(self.lamps):
            b = mk_btn(f"{i + 1}  {MAT['lights']['kinds'][x['kind']]}", "chip")
            b.setIcon(QtGui.QIcon(dots_pixmap([x["color"]], 14, round_=True)))
            if i == self.lamp_now:
                b.setStyleSheet(f"border:1.5px solid {ACCENT};")
            b.clicked.connect(lambda _=False, k=i: self.pick_lamp(k))
            self.lamp_row.addWidget(b)
        add = mk_btn("Add", "chip", icon="plus")
        add.setToolTip("One more lamp")
        add.setEnabled(len(self.lamps) < 12)
        add.clicked.connect(self.add_lamp)
        self.lamp_row.addWidget(add)
        for x in (self.lamp_kind, self.lamp_color, self.lamp_del, self.lamp_power, self.lamp_size):
            x.setEnabled(some)
        if some:
            x = self.lamps[self.lamp_now]
            self.lamp_kind.setCurrentIndex(self.lamp_kind.findData(x["kind"]))
            self.lamp_color.setIcon(QtGui.QIcon(dots_pixmap([x["color"]], 14, round_=True)))
            self.lamp_size.setEnabled(x["kind"] != "point")
            for bar, val in ((self.lamp_power, x["power"]), (self.lamp_size, x["size"] * 10)):
                bar.setValue(-1)
                bar.setValue(round(val))
        self.lamp_fill.setValue(round(store["ambient"]))
        for pad in self.pads.values():
            pad.set_lamps(self.lamps, self.lamp_now)
        self.lamp_quiet = False

    def pick_lamp(self, i):
        self.lamp_now = i
        self.sync_lamps()

    def move_lamp(self, i, **at):
        self.lamps[i] = MAT["lights"]["lamp"](**dict(self.lamps[i], **at))
        for pad in self.pads.values():
            pad.set_lamps(self.lamps, self.lamp_now)
        self.edit_lamp()

    def edit_lamp(self, **new):
        """A setting was changed by hand: the scene follows shortly after the last one."""
        if self.lamp_quiet or not MAT:
            return
        store = MAT["lights"]["store"]
        if new and self.lamps:
            self.lamps[self.lamp_now] = MAT["lights"]["lamp"](**dict(self.lamps[self.lamp_now], **new))
        store["ambient"] = self.lamp_fill.value()
        store["lamps"] = [dict(x) for x in self.lamps]
        if "kind" in new or "color" in new:
            self.sync_lamps()
        if store["on"]:
            self.light_timer.start(180)
        else:
            self.say("The lights are off. Press <b>Lights on</b> to see them.")

    def add_lamp(self):
        place = [(-1.7, 1.4, 1.0), (1.9, .8, 1.0), (0, 2.2, -.8), (0, -1.9, 1.2)][len(self.lamps) % 4]
        self.lamps.append(MAT["lights"]["lamp"]("panel", *place, 1.0, 80, "#FFFFFF"))
        self.lamp_now = len(self.lamps) - 1
        self.sync_lamps()
        self.edit_lamp()

    def remove_lamp(self):
        if self.lamps:
            del self.lamps[self.lamp_now]
            self.sync_lamps()
            self.edit_lamp()

    def choose_lamp_color(self):
        c = QtWidgets.QColorDialog.getColor(QtGui.QColor(self.lamps[self.lamp_now]["color"]), self, "Colour of the lamp")
        if c.isValid():
            self.edit_lamp(color=c.name().upper())

    def light_look(self, name):
        fill, lamps = MAT["lights"]["presets"][name]
        self.lamps, self.lamp_now = [dict(x) for x in lamps], 0
        MAT["lights"]["store"].update(ambient=fill, lamps=[dict(x) for x in lamps])
        self.shine(on=True, aim=True, now=True)

    def toggle_lights(self):
        on = not MAT["lights"]["store"]["on"]
        self.shine(on=on, aim=on and MAT["lights"]["store"]["axes"] is None, now=True)

    def shine(self, on=None, aim=False, now=False, again=False):
        """Draw the lights as they are set here."""
        self.light_timer.stop()
        lights, clock = MAT["lights"], time.time()
        if on is None and not lights["store"]["on"]:
            return
        if now:
            self.say("Working…")
            self.msg.repaint()
        try:
            self.busy(lambda: lights["change"](on=on, lamps=self.lamps, aim=aim, again=again))
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>{esc(str(e).strip().replace('Error: ', '', 1))}</span>")
        else:
            self.say(f"Lit in {time.time() - clock:.1f} s." if lights["store"]["on"] else "Lights off: everything is as it was.")
        self.sync_lamps()

    def set_mat_rep(self, rep):
        if rep == "both" and self.mat_opacity.value() == 100:  # else the surface would hide the cartoon
            self.mat_opacity.setValue(50)
            self.mat_auto = True
        elif rep != "both" and self.mat_auto:
            self.mat_opacity.setValue(100)
            self.mat_auto = False
        self.mat_rep = rep
        self.mat_size.setValue(6 if rep == "cartoon" else 10)

    def sync_mat_ui(self):
        """One sample for each material. Clay and the like have no colour of their own: a neutral one."""
        kinds = list(MAT["materials"]) + MAT["textures"]()
        if list(self.mat_btns) != kinds + ["+"]:
            self.mat_cards.clear()
            self.mat_btns = {k: self.mat_card(k) for k in kinds + ["+"]}
            for b in self.mat_btns.values():
                self.mat_cards.addWidget(b)
        for kind in kinds:
            if kind not in self.mat_paint:
                try:
                    self.mat_paint[kind] = MAT["swatch"](kind, 128)
                except Exception as e:
                    self.mat_btns[kind].setToolTip(f"This texture cannot be read: {e}")
                    continue
            a = self.mat_paint[kind](hex_to_rgb("#CDC5B8"), False)
            img = QtGui.QImage(a.tobytes(), 128, 128, 384, _e(QtGui.QImage, "Format", "Format_RGB888")).copy()
            pm = _new_pixmap(84, 84)
            p = QtGui.QPainter(pm)
            p.setRenderHint(Antialias)
            path = QtGui.QPainterPath()
            path.addRoundedRect(QRectF(0, 0, 84, 84), 10, 10)
            p.setClipPath(path)
            p.drawImage(QRectF(0, 0, 84, 84), img)
            p.end()
            self.mat_btns[kind].setIcon(QtGui.QIcon(pm))
        self.render_applied(True)
        self.refit()

    def applied(self):
        """The materials in place: target, material and settings. Several models under one target count once."""
        out = {}
        for k, m in list(MAT["made"].items()) if MAT else ():
            x = m.get("recipe")
            if x and not m.get("auto"):
                see = MAT["opacity"](k) if "opacity" in MAT else x.get("opacity", 1)
                out.setdefault((str(x.get("target") or "all"), x["name"], x["rep"], x["size"], x["quality"], x["projection"], see), None)
        return list(out)

    def render_applied(self, again=False):
        """What is on what, like the labels of the colours."""
        on = self.applied()
        if on == self.mat_on_seen and not again:
            return
        self.mat_on_seen = on
        self.mat_on.clear()
        self.mat_on_host.setVisible(bool(on))
        self.mat_update.setEnabled(bool(on))
        if on:
            self.mat_on.addWidget(mk_label("Applied", "lbl"))
        for x in on:
            target, kind, rep, size, quality, projection, see = x
            b = mk_btn("", "chip")
            wide, end = b.fontMetrics(), _e(Qt, "TextElideMode", "ElideRight")
            b.setText(f"{wide.elidedText(target, end, 200)}  ·  {wide.elidedText(kind[:1].upper() + kind[1:], end, 130)}  ·  {rep}".replace("&", "&&"))
            if kind in self.mat_btns:
                b.setIcon(self.mat_btns[kind].icon())
                b.setIconSize(QSize(18, 18))
            b.setToolTip(f"{esc(target[:300])}<br>{esc(kind)} · {rep} · {projection} · size {size:.1f} · {quality} · opacity {see:.0%}<br>"
                         "Click: make it the target, with its settings")
            b.clicked.connect(lambda _=False, x=x: self.pick_applied(x))
            self.mat_on.addWidget(b)
        self.refit()

    def pick_applied(self, x):
        target, kind, rep, size, quality, projection, see = x
        self.target.setCurrentText(target)
        self.mat_rep_btns[rep].setChecked(True)
        self.set_mat_rep(rep)
        self.mat_size.setValue(round(size * 10))
        self.mat_opacity.setValue(round(see * 100))
        for box, val in ((self.mat_detail, quality), (self.mat_proj, projection)):
            box.setCurrentIndex(max(0, box.findData(val)))
        self.say(f"Target is now <b>{esc(target)}</b>, with the settings of {esc(kind)}. Change them, then press <b>Update</b>.")

    def update_material(self):
        """The settings of the tab, for what is already on the target."""
        target, clock, got = self.target_text(), time.time(), []
        self.say("Working…")
        self.msg.repaint()
        try:
            self.busy(lambda: got.append(MAT["update"](target, rep=self.mat_rep, size=self.mat_size.value() / 10,
                                                       quality=self.mat_detail.currentData(), projection=self.mat_proj.currentData(),
                                                       opacity=self.mat_opacity.value() / 100)))
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>{esc(str(e).strip().replace('Error: ', '', 1))}</span>")
            return
        finally:
            self.render_applied()
        count, wrong = got[0]
        if wrong:
            self.say(f"<span style='color:{BAD}'>{esc('; '.join(wrong))}</span>")
        elif not count:
            self.say(f"There is no material on <b>{esc(target)}</b> yet. Click one above to put it there.")
        else:
            self.say(f"Material{'s' if count > 1 else ''} on <b>{esc(target)}</b> updated in {time.time() - clock:.1f} s." + self.mat_hint(target))

    def mat_hint(self, target):
        return " The surface hides the cartoon: lower the <b>Opacity</b> of the surface, then press Update." if MAT["buried"](target) else ""

    def mat_card(self, kind):
        b = QtWidgets.QToolButton()
        b.setProperty("cls", "ib")
        b.setToolButtonStyle(_e(Qt, "ToolButtonStyle", "ToolButtonTextUnderIcon"))
        b.setIconSize(QSize(84, 84))
        b.setFixedWidth(100)
        b.setCursor(PointingHand)
        if kind == "+":
            b.setText("Add yours")
            b.setToolTip("Choose the pictures of one texture: colour, and normal, AO or height if you have them")
            b.setIcon(QtGui.QIcon(icon_pixmap("plus", MUTED, 84)))
            b.clicked.connect(self.add_texture)
            return b
        b.setText(b.fontMetrics().elidedText(kind[:1].upper() + kind[1:], _e(Qt, "TextElideMode", "ElideRight"), 92))
        b.setToolTip(f"Put {kind} on the target")
        b.clicked.connect(lambda _=False, k=kind: self.put_material(k))
        if kind not in MAT["materials"]:
            b.setToolTip(f"Put {kind} on the target · right-click to remove it from the list")
            b.setContextMenuPolicy(_e(Qt, "ContextMenuPolicy", "CustomContextMenu"))
            b.customContextMenuRequested.connect(lambda pos, k=kind, w=b: self.texture_menu(k, w.mapToGlobal(pos)))
        return b

    def texture_menu(self, kind, gpos):
        m = QtWidgets.QMenu(self)
        m.addAction("Remove from the list").triggered.connect(lambda: self.drop_texture(kind))
        _exec(m, gpos)

    def drop_texture(self, kind):
        MAT["forget_texture"](kind)
        self.mat_paint.pop(kind, None)
        self.sync_mat_ui()
        self.say(f"<b>{esc(kind)}</b> removed from the list. Your own pictures were not touched.")

    def add_texture(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self, "Pictures of one texture (select them all together)", "", "Pictures (*.png *.jpg *.jpeg *.webp *.tif *.tiff *.bmp)")
        if files:
            name, ok = QtWidgets.QInputDialog.getText(self, "Add texture", "Name of the texture (leave empty to use the file name):")
            if ok:
                self.take_texture(files, re.sub(r"[^\w -]+", "", name).strip())

    def take_texture(self, files, name=""):
        try:
            name, found = MAT["add_texture"](files, name)
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>This texture could not be added: {esc(e)}</span>")
            return
        self.sync_mat_ui()
        words = {"color": "colour", "normal": "relief (normal)", "ao": "shadows (AO)", "height": "relief (height)"}
        used = [words[role] for _, role in found if role in words]
        skip = [f for f, role in found if role not in words]
        self.say(f"<b>{esc(name)}</b> added: {', '.join(dict.fromkeys(used))}."
                 + (f" Not used: {esc(', '.join(skip))}." if skip else ""))

    def busy(self, action):
        QtWidgets.QApplication.setOverrideCursor(_e(Qt, "CursorShape", "WaitCursor"))
        try:
            action()
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

    def put_material(self, kind, target=None):
        everything = bool(target)
        target = target or self.target_text()
        self.say("Working…")
        self.msg.repaint()
        clock, rep = time.time(), "" if kind == "none" and everything else self.mat_rep

        def work():
            if kind == "none":  # the one chosen above, or what there is
                if not MAT["material"](kind, target, rep):
                    MAT["material"](kind, target)
                return
            MAT["material"](kind, target, self.mat_rep, self.mat_size.value() / 10,
                            self.mat_detail.currentData(), "own", self.mat_proj.currentData(), self.mat_opacity.value() / 100)
        try:
            self.busy(work)
        except Exception as e:
            text = str(e).strip().replace("Error: ", "", 1)
            self.say(f"<span style='color:{BAD}'>{esc(text)}</span>")
            return
        finally:
            self.render_applied()
        if kind == "none":
            self.say(f"Materials removed from <b>{esc(target)}</b>.")
        else:
            self.say(f"{esc(kind[:1].upper() + kind[1:])} on <b>{esc(target)}</b> in {time.time() - clock:.1f} s. "
                     + (self.mat_hint(target).strip() or ("Ray-trace to see it at its best." if ENV == "pymol" else "")))

    def ray_view(self):
        """The way PyMOL's own Ray button does it; the picture stays until the view changes."""
        cmd.do("ray async=1", echo=0)
        self.say("Ray-tracing: the picture appears in the PyMOL window. It stays until you move the molecule.")

    def _panel_render(self):
        w, lay = self._panel()
        lay.addWidget(mk_label("One-click ChimeraX-style rendering for the PyMOL session. "
                               "This resets your current lighting settings.", "hint", wrap=True))
        grid = QtWidgets.QGridLayout()
        grid.setSpacing(10)
        self.render_glyphs = []
        cards = [("cartoon", "Cartoon", "Soft ambient occlusion, matte ribbons"),
                 ("surface", "Surface", "Shaded solvent-accessible surface"),
                 ("publication", "Publication", "White background, outlines, ready to ray"),
                 ("ligand", "Ligand highlight", "Greyed protein, glowing ligand")]
        for i, (mode, name, desc) in enumerate(cards):
            b = QtWidgets.QPushButton()
            b.setProperty("cls", "card")
            b.setCursor(PointingHand)
            b.setMinimumHeight(62)
            glyph = QtWidgets.QLabel()
            glyph.setFixedSize(36, 36)
            self.render_glyphs.append(glyph)
            t = QtWidgets.QLabel(f"<b>{name}</b><br><span style='color:{MUTED};font-size:12px'>{desc}</span>")
            for x in (glyph, t):
                x.setAttribute(TransparentForMouse)
            b.setLayout(hbox(glyph, t, None, margins=(12, 10, 12, 10), spacing=12))
            b.clicked.connect(lambda _=False, m=mode, nm=name: self.render_mode(m, nm))
            grid.addWidget(b, i // 2, i % 2)
        lay.addLayout(grid)
        lay.addWidget(mk_label("After Publication, type <code>ray 2400</code> in the PyMOL console for the final image.",
                               "hint", wrap=True))
        return w

    # ------------------------------------------------------------ status bar
    def hint(self, html=None):
        if self._flash:
            return
        if html is None:
            html = (f"Click a material to put it on <b>{esc(self.target_text())}</b>"
                    if self.tab == "mat" else "Lamps around the molecule: drag them in the three views" if self.tab == "light" else "Pick a rendering mode. It applies to the whole PyMOL session." if self.tab == "render" else
                    f"Click a colour to apply it to <b>{esc(self.target_text())}</b> · hover for actions · "
                    f"right-click for more")
        self.msg.setStyleSheet(f"color:{MUTED};")
        self.msg.setText(html)

    def say(self, html):
        self._flash = True
        self.msg.setStyleSheet(f"color:{INK};")
        self.msg.setText(html)
        self._msg_timer.start(3200)

    def hint_tile(self, i):
        pal = self.pal.get(self.tab) or []
        if i >= len(pal):
            return
        hx = pal[i]
        tg = self.targets_for(hx)
        on = f" · on <b style='color:{ACCENT}'>{esc(', '.join(tg))}</b>" if tg else ""
        dbl = "edit" if self.tab == "custom" else "edit in Custom"
        self.hint(f"<b style='color:{INK}'>{hx}</b>{on} · Click: apply to <b>{esc(self.target_text())}</b> · "
                  f"Double-click: {dbl} · Right-click: more")

    def update_metric(self):
        pal = self.cur_pal()
        if len(pal) < 2:
            self.metric_lbl.setText("One colour")
            return
        a, _ = min_pair(pal)
        d, _ = min_pair([simulate_cvd(h, "deutan") for h in pal])
        w = min(a, d)
        col, word = (BAD, "too close") if w < 6 else ((WARN, "tight") if w < 10 else (OK, "clear"))
        self.metric_lbl.setText(f"<span style='color:{col}'>●</span> Closest pair ΔE {a:.0f} · deutan {d:.0f} · {word}")

    # ------------------------------------------------------------- palettes
    def cur_pal(self):
        return self.pal[self.last_tab] if self.tab in NO_PALETTE else self.pal[self.tab]

    def set_pal(self, tab, arr, record=True, base=None):
        prev = base if base is not None else self.pal[tab]
        if record and prev and list(prev) != list(arr):
            h = self.hist[tab]
            h["u"].append(list(prev))
            del h["u"][:-60]
            h["r"] = []
        self.pal[tab] = list(arr)
        if tab == self.tab:
            self.render_tiles()

    def history(self, d):
        if self.tab not in self.hist:
            return
        h = self.hist[self.tab]
        src, dst = (h["u"], h["r"]) if d < 0 else (h["r"], h["u"])
        if not src:
            return
        dst.append(list(self.pal[self.tab]))
        self.pal[self.tab] = src.pop()
        self.render_tiles()
        self.say("Undone" if d < 0 else "Redone")

    def snapshot(self):
        self._snap = list(self.pal[self.tab]) if self.tab in self.pal else None

    def _take_snap(self):
        s, self._snap = self._snap, None
        return s

    def step_count(self, d):
        if self.tab == "custom":
            if d > 0:
                self.add_color()
            else:
                self.remove_color(len(self.pal["custom"]) - 1)
            return
        self.n[self.tab] = int(clamp(self.n[self.tab] + d, 2, 30))
        self.regen(True)

    def regen(self, record=True):
        if self.tab == "cmap":
            self.gen_cmap(record)
        elif self.tab == "harm":
            self.gen_harm(record)
        elif self.tab == "trend":
            self.gen_trend(record)

    def gen_cmap(self, record=True, base=None):
        e = self.cat_by_name[self.cm["name"]]
        self.set_pal("cmap", cmap_colors(e, self.n["cmap"], self.cm["a"], self.cm["b"], self.cm["rev"]), record, base)

    def gen_harm(self, record=True, base=None):
        self.pts = harmony_points(self.hs["seed"], self.hs["rule"], self.n["harm"], self.hs)
        self.set_pal("harm", [p["hex"] for p in self.pts], record, base)
        self.wheel.set_data(self.pts, self.hs["engine"], self.hs["seed"])

    # ---------------------------------------------------------------- tiles
    def render_tiles(self):
        if self.tab in NO_PALETTE:
            if self.tab == "mat":
                self.sync_mat_ui()
            self.paint_chrome()
            return
        pal = self.pal[self.tab]
        editable = self.tab == "custom"
        self.tiles.clear()
        for i, hx in enumerate(pal):
            tg = self.targets_for(hx)
            label = (tg[0] + (f" +{len(tg) - 1}" if len(tg) > 1 else "")) if tg else ""
            self.tiles.addWidget(ColorTile(self, i, hx, editable, label, ", ".join(tg)))
        if editable:
            add = AddTile()
            add.clicked.connect(self.add_color)
            self.tiles.addWidget(add)
        self.tiles_host.updateGeometry()
        self.n_val.setText(str(len(pal)))
        self.n_minus.setToolTip("Remove the last colour" if editable else "One colour fewer")
        self.n_plus.setToolTip("Add a colour" if editable else "One colour more")
        h = self.hist[self.tab]
        self.undo_btn.setEnabled(bool(h["u"]))
        self.redo_btn.setEnabled(bool(h["r"]))
        self.paint_chrome()
        self.update_metric()
        self.render_session()
        if self.tab == "harm":
            self.refresh_presets()
        self.refit()

    def refit(self):
        QtCore.QTimer.singleShot(0, self.body.fit)

    def tile_widget(self, i):
        for k in range(self.tiles.count()):
            w = self.tiles.itemAt(k).widget()
            if isinstance(w, ColorTile) and w.i == i:
                return w
        return None

    def focus_tile(self, i):
        w = self.tile_widget(i)
        if w is not None:
            w.setFocus()

    def tile_double(self, i):
        if self.tab == "custom":
            w = self.tile_widget(i)
            if w:
                w.start_edit()
        else:
            self.send_to_custom()

    def commit_tile_edit(self, i, text):
        if text is None:
            self.render_tiles()
            self.focus_tile(i)
            return
        v = norm_hex(text)
        if v is None:
            self.say("That is not a hex code. Try <b>#3B528B</b> or <b>3B528B</b>.")
            QtCore.QTimer.singleShot(0, self.render_tiles)
        elif v != self.pal["custom"][i]:
            arr = list(self.pal["custom"])
            arr[i] = v
            QtCore.QTimer.singleShot(0, lambda: (self.set_pal("custom", arr), self.focus_tile(i)))
            self.say(f"Colour {i + 1} set to {v}")
        else:
            QtCore.QTimer.singleShot(0, self.render_tiles)

    def set_custom(self, i, v):
        arr = list(self.pal["custom"])
        arr[i] = v
        self.set_pal("custom", arr)

    def add_color(self):
        p = self.pal["custom"]
        # try hues and lightnesses, keep the candidate farthest from every existing colour
        cands = [oklch_to_hex(L, 0.14, h) for L in (0.5, 0.65, 0.8) for h in range(0, 360, 15)]
        new = max(cands, key=lambda c: min((delta_e(c, q) for q in p), default=100))
        self.set_pal("custom", p + [new])
        self.say("Colour added. Double-click it to edit.")

    def remove_color(self, i):
        if len(self.pal["custom"]) <= 1:
            self.say("A palette needs at least one colour.")
            return
        arr = list(self.pal["custom"])
        gone = arr.pop(i)
        self.set_pal("custom", arr)
        self.say(f"Removed {gone} · Undo brings it back")
        self.focus_tile(min(i, len(arr) - 1))

    def send_to_custom(self):
        self.set_pal("custom", list(self.pal[self.tab]))
        self.switch_tab("custom")
        self.say("Palette copied to Custom. Double-click a tile to edit it.")

    def tile_menu(self, i, gpos):
        pal = self.pal[self.tab]
        if i >= len(pal):
            return
        hx = pal[i]
        tile = self.tile_widget(i)
        m = QtWidgets.QMenu(self)
        head = m.addAction(QtGui.QIcon(dots_pixmap([hx], 10, round_=True)), f"{hx} · colour {i + 1}")
        head.setEnabled(False)
        m.addSeparator()
        m.addAction(f"Apply to {self.target_text()}\tEnter").triggered.connect(lambda: self.apply_color(hx, i))
        m.addSeparator()
        m.addAction("Copy HEX\tC").triggered.connect(lambda: self.copy_text(hx))
        m.addAction("Copy RGB (0–1)").triggered.connect(lambda: self.copy_text(rgb01(hx)))
        m.addAction("Copy PyMOL set_color").triggered.connect(
            lambda: self.copy_text(f"set_color mn_{hx[1:].lower()}, {rgb01(hx)}"))
        m.addAction("Copy ChimeraX command").triggered.connect(
            lambda: self.copy_text(f"color {self.target_text() if ENV == 'chimerax' else 'sel'} {hx}"))
        m.addSeparator()
        m.addAction("Use as Harmony seed").triggered.connect(lambda: self.use_as_seed(hx))
        if self.tab == "custom":
            m.addAction("Edit hex\tDouble-click").triggered.connect(lambda: tile and tile.start_edit())
            m.addAction("Pick colour…").triggered.connect(lambda: self.pick_for(i))
            m.addAction("Paste hex from clipboard").triggered.connect(lambda: self.paste_into(i))
            m.addAction("Duplicate").triggered.connect(
                lambda: self.set_pal("custom", pal[:i + 1] + [hx] + pal[i + 1:]))
            m.addAction("Delete\tDel").triggered.connect(lambda: self.remove_color(i))
        else:
            m.addAction("Edit palette in Custom\tDouble-click").triggered.connect(self.send_to_custom)
        tg = self.targets_for(hx)
        if tg:
            m.addSeparator()
            m.addAction(f"Forget label ({', '.join(tg)})").triggered.connect(lambda: self.forget(tg))
        if tile:
            tile.menu_open = True
            tile.update()
        _exec(m, gpos)
        if tile is not None:
            try:
                tile.menu_open = False
                tile.update()
            except RuntimeError:
                pass

    def pick_for(self, i):
        c = QtWidgets.QColorDialog.getColor(QtGui.QColor(self.pal["custom"][i]), self, "Pick a colour")
        if c.isValid():
            self.set_custom(i, c.name().upper())

    def paste_into(self, i):
        v = norm_hex(QtWidgets.QApplication.clipboard().text())
        if v:
            self.set_custom(i, v)
            self.say(f"Pasted {v}")
        else:
            self.say("The clipboard doesn't contain a hex code.")

    # ------------------------------------------------------ apply & labels
    def target_text(self):
        return self.target.currentText().strip() or "all"

    def targets_for(self, hx):
        return [t for t, c in self.assign.items() if c == hx]

    def forget(self, tg):
        for t in tg:
            self.assign.pop(t, None)
        self.render_tiles()

    def apply_color(self, hx, i=None):
        sele = self.target_text()
        command = None
        try:
            if ENV == "pymol":
                name = f"mn_{hx[1:].lower()}"
                cmd.set_color(name, list(hex_to_rgb(hx)))
                cmd.color(name, sele)
                command = f"color {name}, {sele}"
                if MAT and (MAT["made"] or MAT["lights"]["store"]["on"]):
                    MAT["recolour"](sele)
            elif ENV == "chimerax":
                command = f"color {sele} {hx}"
                run(chimerax_session(), command)
                if MAT and (MAT["made"] or MAT["lights"]["store"]["on"]):
                    MAT["recolour"](sele)
            else:
                command = f"color {hx}, {sele}"
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>Could not colour <b>{esc(sele)}</b>: {esc(e)}</span>")
            return
        if sele == "all":
            self.assign = {}
        self.assign[sele] = hx
        if self.tab not in NO_PALETTE:
            self.render_tiles()
            if i is not None:
                self.focus_tile(i)
        self.say(f"Applied <b>{hx}</b> to <b>{esc(sele)}</b> · <code>{esc(command)}</code>")

    def render_session(self):
        self.session.clear()
        if not self.assign:
            self.session_host.hide()
            return
        self.session_host.show()
        self.session.addWidget(mk_label("Applied", "lbl"))
        for t, hx in self.assign.items():
            b = mk_btn(f"{t}  {hx[1:]}", "chip")
            b.setIcon(QtGui.QIcon(dots_pixmap([hx], 14, round_=True)))
            b.setIconSize(QSize(14, 14))
            b.setToolTip(f"Make {t} the target")
            b.clicked.connect(lambda _=False, tt=t: self.select_target(tt))
            self.session.addWidget(b)
        clr = mk_btn("Clear", "link")
        clr.setToolTip("Clear the labels. Colours in the session are unchanged.")
        clr.clicked.connect(self.clear_labels)
        self.session.addWidget(clr)

    def clear_labels(self):
        self.assign = {}
        self.render_tiles()
        self.say("Labels cleared. Colours in the session are unchanged.")

    def select_target(self, t):
        self.target.setCurrentText(t)
        self.say(f"Target is now <b>{esc(t)}</b>")

    def auto_refresh_targets(self):
        """Quiet periodic check: only touches the list when the session really changed."""
        if not self.isVisible():
            return
        if self.tab == "mat" and MAT:  # a material may come from the command line, or be closed there
            names = self.pymol_names() if ENV == "pymol" else None
            if names is None or names != self.mat_names_seen:
                self.mat_names_seen = names
                MAT["clean"]()
            self.render_applied()
        if MAT and self.tab == "light" and not self.light_timer.isActive():  # the command line changes them too
            store = MAT["lights"]["store"]
            if store["lamps"] != self.lamps or store["on"] != self.light_on.isChecked():
                self.lamps = [dict(x) for x in store["lamps"]]
                self.sync_lamps()
        if MAT and ENV == "pymol" and MAT["made"]:
            shown = cmd.get_names("objects", enabled_only=1)
            if shown != getattr(self, "seen_objects", None):  # one was turned on: it is now drawn after the see-through ones
                MAT["settle"]()
                self.seen_objects = cmd.get_names("objects", enabled_only=1)
        if MAT and ENV == "chimerax" and MAT["lights"]["store"]["on"] and not self.light_timer.isActive() and MAT["lights"]["stale"]():
            self.shine()  # new colours, or something shown or hidden from the command line
        if self.target.view().isVisible() or self.target.lineEdit().hasFocus():
            return
        if ENV == "pymol" and self._names_seen == self.pymol_names():
            return  # counting atoms or listing chains makes PyMOL drop a ray-traced picture; names do not
        self.refresh_targets(quiet=True)

    @staticmethod
    def pymol_names():
        return (cmd.get_names("public"), cmd.get_names("public_objects"))

    def refresh_targets(self, announce=False, quiet=False):
        current = self.target.currentText() or ("chain A" if ENV == "standalone" else "all")
        names = ["all"]
        try:
            if ENV == "pymol":
                self._names_seen = self.pymol_names()
                mats = set(MAT["made"]) if MAT else set()
                objs = [o for o in cmd.get_names("public_objects") or [] if o not in mats]
                for n in cmd.get_names("public") or []:
                    if n not in names and n not in mats:
                        names.append(n)
                for o in objs:
                    try:
                        chains = [c for c in cmd.get_chains(o) if c]
                    except Exception:
                        chains = []
                    for c in chains:
                        names.append(f"chain {c}" if len(objs) == 1 else f"{o} and chain {c}")
                try:
                    if cmd.count_atoms("organic") > 0:
                        names.append("organic")
                except Exception:
                    pass
            elif ENV == "chimerax":
                ses = chimerax_session()
                names.append("sel")
                if ses is None:
                    raise RuntimeError("no ChimeraX session found")
                for m in ses.models.list():
                    chains = getattr(m, "chains", None)
                    if chains is None and "." in m.id_string:
                        continue  # skip sub-models such as surfaces and labels
                    names.append(f"#{m.id_string}")
                    for ch in chains or []:
                        names.append(f"#{m.id_string}/{ch.chain_id}")
                if len(names) > 2:
                    names += ["protein", "nucleic", "ligand"]  # built-in ChimeraX specifiers
            else:
                names += ["1hsg", "chain A", "chain B", "organic", "sele"]
        except Exception as e:
            if not quiet:
                print(f"MolNympheas Warning: could not list targets. {e}")
        seen, uniq = set(), []
        for n in names:
            if n not in seen:
                seen.add(n)
                uniq.append(n)
        old = [self.target.itemText(i) for i in range(self.target.count())]
        if uniq != old:
            self.target.blockSignals(True)
            self.target.clear()
            self.target.addItems(uniq)
            self.target.setCurrentText(current)
            self.target.blockSignals(False)
        if quiet:
            return
        if announce:
            self.say(f"Found {len(uniq)} objects, chains and selections.")
        else:
            self.hint()

    # -------------------------------------------------------- tab handling
    def switch_tab(self, key):
        if key not in NO_PALETTE:
            self.last_tab = key
        self.tab = key
        self.tab_btns[key].setChecked(True)
        for k, p in self.panels.items():
            p.setVisible(k == key)
        self.work.setVisible(key not in NO_PALETTE)
        if key == "harm":
            self.sync_harm_ui()
            self.wheel.set_data(self.pts, self.hs["engine"], self.hs["seed"])
        elif key == "trend":
            self.sync_trend_ui()
        elif key == "mat" and MAT:
            self.render_applied()
        elif key == "light" and MAT:
            self.lamps = [dict(x) for x in MAT["lights"]["store"]["lamps"]]
            self.sync_lamps()
        self.render_tiles()
        self.render_help(self.help_btn.isChecked())
        self._flash = False
        self.hint()

    def render_help(self, on):
        self.help.setVisible(bool(on))
        if on:
            self.help_text.setText(HELP[self.tab])
        self.metric_lbl.setVisible(self.tab not in NO_PALETTE)
        self.refit()

    def paint_chrome(self):
        pal = self.cur_pal() or ["#D63F79"]
        self.ribbon.set_colors(pal)
        self.logo.set_colors(pal)
        for i, g in enumerate(self.render_glyphs):
            a, b = pal[i % len(pal)], pal[(i + 2) % len(pal)]
            pm = _new_pixmap(36, 36)
            p = QtGui.QPainter(pm)
            p.setRenderHint(Antialias)
            grad = QtGui.QRadialGradient(12, 11, 30)
            grad.setColorAt(0, QtGui.QColor("#FFFFFF" if i == 2 else a))
            grad.setColorAt(0.75, QtGui.QColor(a if i == 2 else b))
            p.setPen(NoPen)
            p.setBrush(QtGui.QBrush(grad))
            p.drawEllipse(QRectF(0, 0, 36, 36))
            p.end()
            g.setPixmap(pm)

    # ------------------------------------------------------------ colormaps
    def _cm_pix(self, e, rev, w, h):
        key = (e.name, rev, w, h)
        if key not in self._pix_cache:
            self._pix_cache[key] = gradient_pixmap(cmap_preview(e, rev), w, h, e.qual)
        return self._pix_cache[key]

    def cmap_entries(self):
        return [{"id": e.name, "group": e.group, "name": e.name, "badges": e.badges,
                 "pix": self._cm_pix(e, self.cm["rev"], 88, 12), "current": e.name == self.cm["name"]}
                for e in self.catalogue]

    def sync_cmap_ui(self):
        e = self.cat_by_name[self.cm["name"]]
        self.cmap_btn.set_content(e.name, self._cm_pix(e, self.cm["rev"], 130, 14),
                                  suffix="reversed" if self.cm["rev"] else "", badges=e.badges)
        self.range.set_colors(cmap_preview(e, self.cm["rev"]), e.qual)
        self.range.set_values(self.cm["a"], self.cm["b"])
        self.range.setEnabled(not e.qual)
        self.range.setToolTip("A qualitative set has no range: its colours are taken in order." if e.qual else
                              "Drag the handles to skip the ends of the map")
        self.range_lbl.setText("whole set" if e.qual else f"{self.cm['a']:.2f} – {self.cm['b']:.2f}")
        self.rev_btn.blockSignals(True)
        self.rev_btn.setChecked(self.cm["rev"])
        self.rev_btn.blockSignals(False)

    def choose_cmap(self, name):
        self.cm["name"] = name
        self.sync_cmap_ui()
        self.gen_cmap(True)

    def toggle_reverse(self, on):
        self.cm["rev"] = bool(on)
        self.sync_cmap_ui()
        self.gen_cmap(True)

    def on_range(self, a, b, final):
        if not final and self._snap is None:
            self.snapshot()
        self.cm["a"], self.cm["b"] = a, b
        self.range_lbl.setText(f"{a:.2f} – {b:.2f}")
        self.gen_cmap(final, base=self._take_snap() if final else None)

    # -------------------------------------------------------------- harmony
    def rule_entries(self):
        return [{"id": r[1], "group": r[0], "name": r[2], "desc": r[3], "current": r[1] == self.hs["rule"],
                 "dots": dots_pixmap([p["hex"] for p in harmony_points(self.hs["seed"], r[1], 5, self.hs, True)])}
                for r in RULES]

    def sync_harm_ui(self):
        hs = self.hs
        r = RULE[hs["rule"]]
        self.seed_sw.setStyleSheet(f"background:{hs['seed']}; border-radius:6px;")
        if not self.seed_hex.hasFocus():
            self.seed_hex.setText(hs["seed"])
        self.rule_btn.set_content(r[2], prefix=r[0])
        vals = {"spread": hs["spread"], "variation": round(hs["variation"] * 100),
                "light": round(hs["light"] * 100), "vib": round(hs["vib"] * 100)}
        for key, (s, vl, scale, fmt, box) in self.sliders.items():
            s.blockSignals(True)
            s.setValue(int(vals[key]))
            s.blockSignals(False)
            vl.setText(fmt(int(vals[key])))
            on = key not in ("spread", "variation") or key in r[4]
            s.setEnabled(on)
            box.setToolTip("" if on else f"Not used by {r[2]}")
        self.eng_btns[hs["engine"]].setChecked(True)
        self.order.blockSignals(True)
        self.order.setCurrentIndex(max(0, self.order.findData(hs["order"])))
        self.order.blockSignals(False)

    def refresh_presets(self):
        saved = (self.hs["light"], self.hs["vib"])
        for b, light, vib in self.preset_btns:
            self.hs["light"], self.hs["vib"] = light, vib
            cols = [p["hex"] for p in harmony_points(self.hs["seed"], self.hs["rule"], 3, self.hs, True)]
            b.setIcon(QtGui.QIcon(dots_pixmap(cols, 8, 2, round_=True)))
        self.hs["light"], self.hs["vib"] = saved

    def on_slider(self, key, v):
        s, vl, scale, fmt, _ = self.sliders[key]
        vl.setText(fmt(v))
        self.hs[key] = v if key == "spread" else v / scale
        if s.isSliderDown():
            self.gen_harm(False)
        else:
            self.gen_harm(True)

    def set_harm(self, key, value):
        if value is None or self.hs.get(key) == value:
            return
        self.hs[key] = value
        self.sync_harm_ui()
        self.gen_harm(True)

    def choose_rule(self, rid):
        self.hs["rule"], self.hs["jitter"] = rid, 0
        self.sync_harm_ui()
        self.gen_harm(True)

    def apply_preset(self, light, vib, name):
        self.hs["light"], self.hs["vib"] = light, vib
        self.sync_harm_ui()
        self.gen_harm(True)
        self.say(f"Preset: {esc(name)}")

    def vary(self):
        self.hs["jitter"] = random.randint(1, 10 ** 6)
        self.gen_harm(True)
        self.say("New variation of the same rule. Undo to go back.")

    def set_seed(self, hx, record=True):
        self.hs["seed"] = hx
        self.sync_harm_ui()
        self.gen_harm(record)

    def seed_typed(self):
        v = norm_hex(self.seed_hex.text())
        if v and v != self.hs["seed"]:
            self.set_seed(v)
        elif not v:
            self.say("Type a hex code such as <b>#D63F79</b> or <b>D63F79</b>.")
            self.seed_hex.setText(self.hs["seed"])

    def paste_seed(self):
        v = norm_hex(QtWidgets.QApplication.clipboard().text())
        if v:
            self.set_seed(v)
            self.say(f"Seed set to {v}")
        else:
            self.say("The clipboard doesn't contain a hex code.")

    def pick_seed(self):
        c = QtWidgets.QColorDialog.getColor(QtGui.QColor(self.hs["seed"]), self, "Seed colour")
        if c.isValid():
            self.set_seed(c.name().upper())

    def use_as_seed(self, hx):
        self.switch_tab("harm")
        self.set_seed(hx)
        self.say(f"Seed set to {hx}")

    def wheel_drag(self, hue):
        if self._snap is None:
            self.snapshot()
            L, C, _ = ENGINES[self.hs["engine"]]["base"](self.hs["seed"])
            self._drag_lc = (L, max(C, 0.08))
        L, C = self._drag_lc
        self.hs["seed"] = ENGINES[self.hs["engine"]]["make"](L, C, hue)
        self.sync_harm_ui()
        self.gen_harm(False)

    def wheel_release(self):
        self.gen_harm(True, base=self._take_snap())
        self.say(f"Seed moved to {self.hs['seed']}")

    # --------------------------------------------------------------- trends
    def sync_trend_ui(self, keep_page=True):
        src = self.tr_state["src"]
        live = bool(TREND_SOURCES[src][2])
        busy = src in self.tr_busy
        items = self.tr_lists.get(src, [])
        self.tr_view = [i for i in items if MOOD[self.tr_state["mood"]](i)]
        per = TrendGrid.COLS * TrendGrid.ROWS
        pages = max(1, math.ceil(len(self.tr_view) / per))
        self.tr_state["page"] = int(clamp(self.tr_state["page"], 0, pages - 1)) if keep_page else 0
        a = self.tr_state["page"] * per
        if busy:
            msg = "Reading palettes from the web…"
        elif not items and src == "mine":
            msg = self.tr_err.get(src) or "Nothing here yet.\nPress the heart below to keep the palette on screen, or import some in Custom."
        elif not items:
            why = f" ({self.tr_err[src]})" if self.tr_err.get(src) else ""
            msg = f"{TREND_SOURCES[src][1]} could not be read{why}.\nPress ⟳ to try again, or choose a built-in list."
        else:
            msg = "No palette in this list has that mood."
        self.tr_grid.set_items(self.tr_view[a:a + per], self.tr_state["sel"], msg)
        self.tr_btn.set_content(TREND_SOURCES[src][1], prefix=TREND_SOURCES[src][0])
        self.tr_refresh.setEnabled(live and not busy)
        self.tr_refresh.setToolTip("Check the web for new palettes" if live else
                                   "Your palettes, saved on this computer" if src == "mine" else "This list is built in")
        self.tr_status.setText("Checking for new palettes…" if busy and items else f"{len(self.tr_view)} palettes")
        self.tr_page_lbl.setText(f"{self.tr_state['page'] + 1} / {pages}")
        self.tr_prev.setEnabled(self.tr_state["page"] > 0)
        self.tr_next.setEnabled(self.tr_state["page"] < pages - 1)

    def choose_trend_source(self, src):
        self.tr_state["src"] = src
        self.load_trend()
        self.sync_trend_ui(keep_page=False)

    def load_trend(self, force=False):
        """Show the cached list at once; read the web only when it is old, missing or asked for."""
        src = self.tr_state["src"]
        if src == "mine":
            self.load_mine()
        if not TREND_SOURCES[src][2] or src in self.tr_busy:
            return
        if not force:
            if src in self.tr_fresh:
                return
            items, age = trend_cache_read(src)
            if items:
                self.tr_lists[src] = items
                if age < TREND_MAX_AGE:
                    self.tr_fresh.add(src)
                    return
        self.tr_busy.add(src)
        self.sync_trend_ui()

        def work():
            items, err = None, ""
            try:
                items = trend_fetch(src)
                trend_cache_write(src, items)
            except Exception as e:
                err = str(e) or type(e).__name__
            try:
                self.trend_loaded.emit(src, items, err)
            except RuntimeError:
                pass  # the window was closed meanwhile
        threading.Thread(target=work, daemon=True).start()

    # -- palettes saved by the user
    def load_mine(self, change=None):
        """Read My palettes, after an optional change. Returns False when that failed."""
        try:
            items, err = mine_change(change) if change else mine_read(), ""
        except (OSError, ValueError) as e:
            items, err = self.tr_lists.get("mine", []), str(e)
            self.say(f"<span style='color:{BAD}'>My palettes were not {'changed' if change else 'read'}: {esc(err)}</span>")
        self.tr_lists["mine"], self.tr_err["mine"] = items, err
        sel = self.tr_state["sel"]  # keep the selected card lit: reading makes new objects
        self.tr_state["sel"] = next((i for i in items if _same_palette(i, sel)), sel)
        if self.tr_state["src"] == "mine":
            self.sync_trend_ui()
        return not err

    def keep_palette(self):
        """The heart: save the palette on screen, whatever the tab."""
        label, item = self.palette_label(), self.tr_state["sel"]
        whole = self.tab == "trend" and label and self.n["trend"] == len(item["colors"])
        self.keep(item["name"] if whole else label.strip("“”") if self.tab != "trend" else "",
                  self.cur_pal(), item["by"] if whole else "")

    def keep(self, name, colors, by=""):
        typed, ok = QtWidgets.QInputDialog.getText(self, "Save to My palettes", "Name of the palette:", text=name)
        if not ok:
            return
        try:
            new = mine_item(typed.strip() or name or "My palette", colors, by if typed.strip() == name else "")
        except ValueError as e:
            self.say(f"<span style='color:{BAD}'>Not saved: {esc(e)}.</span>")
            return
        added = []
        if self.load_mine(lambda items: added.append(mine_add(items, new))):
            self.say(f"<b>{esc(new['name'])}</b> " + ("saved in Trends › My palettes." if added[0] else
                                                      "is already in My palettes."))

    def trend_menu(self, item, gpos):
        m = QtWidgets.QMenu(self)
        m.addAction(item["name"].replace("&", "&&")).setEnabled(False)
        m.addSeparator()
        m.addAction("Edit in Custom").triggered.connect(
            lambda: (self.set_pal("custom", item["colors"]), self.switch_tab("custom")))
        if self.tr_state["src"] == "mine":
            m.addAction("Rename…").triggered.connect(lambda: self.rename_mine(item))
            m.addAction("Delete").triggered.connect(lambda: self.delete_mine(item))
        else:
            m.addAction("Save to My palettes…").triggered.connect(
                lambda: self.keep(item["name"], item["colors"], item["by"]))
        _exec(m, gpos)

    def rename_mine(self, item):
        typed, ok = QtWidgets.QInputDialog.getText(self, "Rename", "Name of the palette:", text=item["name"])
        name = " ".join(typed.split())[:80]
        if not ok or not name or name == item["name"]:
            return

        def change(items):
            if any(i["name"] == name for i in items):
                raise ValueError(f"“{name}” already exists")
            hit = [i for i in items if _same_palette(i, item)]
            if not hit:
                raise ValueError("it was deleted meanwhile")
            hit[0]["name"] = name
        if self.load_mine(change):
            self.say(f"Renamed to <b>{esc(name)}</b>.")

    def delete_mine(self, item):
        yes = _e(QtWidgets.QMessageBox, "StandardButton", "Yes")
        no = _e(QtWidgets.QMessageBox, "StandardButton", "No")
        if QtWidgets.QMessageBox.question(self, "My palettes", f"Delete “{item['name']}” from My palettes?",
                                          yes | no, no) != yes:
            return

        def change(items):
            items[:] = [i for i in items if not _same_palette(i, item)]
        if self.load_mine(change):
            self.say(f"<b>{esc(item['name'])}</b> was deleted from My palettes.")

    def on_trend_loaded(self, src, items, err):
        self.tr_busy.discard(src)
        self.tr_err[src] = err[:80]
        name = TREND_SOURCES[src][1]
        if items:
            self.tr_lists[src] = items
            self.tr_fresh.add(src)
        if src != self.tr_state["src"]:
            return
        self.sync_trend_ui()
        if self.tab != "trend":
            return
        if items:
            self.say(f"{len(items)} palettes from {esc(name)}")
        else:
            kept = " Showing the last saved list." if self.tr_lists.get(src) else ""
            self.say(f"<span style='color:{BAD}'>Could not read {esc(name)}: {esc(err[:120])}.</span>{kept}")

    def set_trend_mood(self, mood):
        self.tr_state["mood"] = mood
        self.sync_trend_ui(keep_page=False)

    def turn_trend_page(self, d):
        self.tr_state["page"] += d
        self.sync_trend_ui()

    def choose_trend(self, item):
        self.tr_state["sel"] = item
        self.n["trend"] = len(item["colors"])
        self.sync_trend_ui()
        self.gen_trend(True)
        by = f" by {esc(item['by'])}" if item["by"] else ""
        self.say(f"<b>{esc(item['name'])}</b>{by}")

    def surprise(self):
        pool = [i for i in self.tr_view if i is not self.tr_state["sel"]]
        if not pool:
            self.say("Nothing else to pick from in this list.")
            return
        item = random.choice(pool)
        self.tr_state["page"] = next(k for k, i in enumerate(self.tr_view) if i is item) // (TrendGrid.COLS * TrendGrid.ROWS)
        self.choose_trend(item)

    def gen_trend(self, record=True, base=None):
        self.set_pal("trend", trend_colors(self.tr_state["sel"]["colors"], self.n["trend"]), record, base)

    # -------------------------------------------------------------- updates
    def about_menu(self):
        m = QtWidgets.QMenu(self)
        m.addAction(f"MolNympheas {APP_VERSION}").setEnabled(False)
        m.addSeparator()
        if IN_BUNDLE:
            m.addAction("Test version: no automatic updates").setEnabled(False)
        else:
            m.addAction("Check for updates now").triggered.connect(lambda: self.check_updates(manual=True))
            auto = m.addAction("Check once a day")
            auto.setCheckable(True)
            auto.setChecked(prefs_read().get("check_updates", True) is not False)
            auto.triggered.connect(lambda on: prefs_write(check_updates=bool(on)))
        m.addSeparator()
        m.addAction("Project page").triggered.connect(lambda: self.open_url(f"https://github.com/{REPO}"))
        _exec(m, self.env_btn.mapToGlobal(QPoint(0, self.env_btn.height() + 4)))

    def open_url(self, url):
        QtGui.QDesktopServices.openUrl(QtCore.QUrl(url))

    def auto_check_updates(self):
        prefs = prefs_read()
        last = prefs.get("last_check", 0)
        if IN_BUNDLE or prefs.get("check_updates", True) is False:
            return
        if isinstance(last, (int, float)) and 0 <= time.time() - last < 24 * 3600:
            return
        self.check_updates()

    def check_updates(self, manual=False):
        if self.up_busy:
            return
        self.up_busy = True
        if manual:
            self.say("Checking for updates…")
        prefs_write(last_check=time.time())
        self._in_background("check", latest_release, manual)

    def _in_background(self, what, fn, extra):
        def work():
            res, err = None, ""
            try:
                res = fn()
            except Exception as e:
                err = str(e) or type(e).__name__
            try:
                self.update_done.emit(what, res, err, extra)
            except RuntimeError:
                pass  # the window was closed meanwhile
        threading.Thread(target=work, daemon=True).start()

    def on_update_done(self, what, res, err, extra):
        self.up_busy = False
        if what == "install":
            if err:
                self.say(f"<span style='color:{BAD}'>Update failed, nothing was changed: {esc(err[:160])}</span>")
                return
            self.update_btn.hide()
            QtWidgets.QMessageBox.information(
                self, "MolNympheas", f"MolNympheas {extra['version']} is installed. Restart "
                f"{ENV_NAMES[ENV] if ENV in ENV_NAMES else 'the program'} to use it.\n\n"
                "The previous version is kept next to it as MolNympheas.py.bak.")
            return
        manual = extra
        if err:
            if manual:
                self.say(f"<span style='color:{BAD}'>Could not check for updates: {esc(err[:160])}</span>")
            return
        if res is None or version_tuple(res["version"]) <= version_tuple(APP_VERSION):
            if manual:
                self.say(f"MolNympheas {APP_VERSION} is the latest version.")
            return
        if not manual and prefs_read().get("skip_version") == res["version"]:
            return
        self.release = res
        self.update_btn.setText(f"Update to {res['version']}")
        self.update_btn.show()
        if manual:
            self.offer_update()

    def offer_update(self):
        rel, path = self.release, own_file()
        box = QtWidgets.QMessageBox(self)
        box.setWindowTitle("MolNympheas")
        box.setTextFormat(_e(Qt, "TextFormat", "PlainText"))
        box.setText(f"MolNympheas {rel['version']} is available. You have {APP_VERSION}.")
        notes = rel["notes"].strip()
        info = notes[:600] + ("…" if len(notes) > 600 else "")
        if path:
            info += f"\n\nThis file will be replaced (a copy is kept):\n{path}"
        box.setInformativeText(info.strip())
        role = lambda n: _e(QtWidgets.QMessageBox, "ButtonRole", n)
        go = box.addButton("Install" if path else "Open download page", role("AcceptRole"))
        skip = box.addButton("Skip this version", role("DestructiveRole"))
        box.addButton("Later", role("RejectRole"))
        _exec(box)
        if box.clickedButton() is skip:
            prefs_write(skip_version=rel["version"])
            self.update_btn.hide()
        elif box.clickedButton() is go and not path:
            self.open_url(RELEASES_PAGE)
        elif box.clickedButton() is go and not self.up_busy:
            self.up_busy = True
            self.say(f"Installing MolNympheas {esc(rel['version'])}…")
            self._in_background("install", lambda: install_release(rel, path), rel)

    # --------------------------------------------------------- share card
    def share(self):
        if self.share_dlg is None:
            self.share_dlg = ShareDialog(self)
        self.share_dlg.start()

    def structure_name(self):
        """Name of the structure when there is no doubt about it."""
        try:
            if ENV == "pymol":
                names = [n for n in cmd.get_names("public_objects", enabled_only=1) if not (MAT and n in MAT["made"])]
            elif ENV == "chimerax":
                names = [m.name for m in chimerax_session().models.list() if getattr(m, "chains", None) is not None]
            else:
                names = []
        except Exception:
            names = []
        if len(names) != 1:
            return ""
        return f"PDB {names[0].upper()}" if re.fullmatch(r"[1-9][A-Za-z0-9]{3}", names[0]) else names[0]

    def palette_label(self):
        """Name of the palette on screen; empty once undo or edits made it something else."""
        pal = self.cur_pal()
        if self.tab == "trend":
            it = self.tr_state["sel"]
            if pal == trend_colors(it["colors"], self.n["trend"]):
                return f"“{it['name']}”" + (f" by {it['by']}" if it["by"] else "")
        elif self.tab == "cmap":
            e = self.cat_by_name[self.cm["name"]]
            if pal == cmap_colors(e, self.n["cmap"], self.cm["a"], self.cm["b"], self.cm["rev"]):
                return e.name
        elif self.tab == "harm" and pal == [p["hex"] for p in self.pts]:
            return f"{RULE[self.hs['rule']][2]} harmony"
        elif self.tab == "custom":
            return next((f"“{i['name']}”" for i in self.tr_lists.get("mine", []) if i["colors"] == pal), "")
        return ""

    # ------------------------------------------------------------ toolbar
    def copy_text(self, text, label=None):
        QtWidgets.QApplication.clipboard().setText(text)
        self.say(f"Copied <code>{esc(label or text)}</code>")

    def copy_all(self):
        pal = self.cur_pal()
        self.copy_text("[" + ", ".join(f"'{h}'" for h in pal) + "]", f"{len(pal)} colours as a Python list")

    def show_cvd(self):
        pop = CvdPopup(self, self.cur_pal())
        pop.adjustSize()
        g = self.cvd_btn.mapToGlobal(QPoint(self.cvd_btn.width() - pop.width(), self.cvd_btn.height() + 4))
        pop.move(g)
        pop.show()

    def export_menu(self):
        m = QtWidgets.QMenu(self)
        m.addAction("JSON\t.json").triggered.connect(self.save_json)
        m.addAction("Hex list\t.txt").triggered.connect(self.save_hex)
        m.addAction("Adobe swatches\t.ase").triggered.connect(self.export_ase)
        m.addSeparator()
        m.addAction("PyMOL script\t.pml").triggered.connect(lambda: self.export_script("pml"))
        m.addAction("ChimeraX script\t.cxc").triggered.connect(lambda: self.export_script("cxc"))
        m.addSeparator()
        m.addAction("Copy as Python list").triggered.connect(self.copy_all)
        _exec(m, self.export_btn.mapToGlobal(QPoint(self.export_btn.width() - 200, self.export_btn.height() + 4)))

    def render_mode(self, mode, name):
        if pymerax_apply(mode):
            self.say(f"{name} rendering applied to the session.")
        else:
            self.say(f"{name} rendering needs PyMOL. Nothing was changed.")

    # ------------------------------------------------------------- sessions
    def state(self):
        """The window as it is, ready for JSON."""
        tr = self.tr_state
        return {"tab": self.tab, "last_tab": self.last_tab, "pal": self.pal, "hist": self.hist, "n": self.n, "cm": self.cm,
                "hs": self.hs, "assign": self.assign, "target": self.target_text(), "size": [self.width(), self.height()],
                "trend": {"src": tr["src"], "mood": tr["mood"], "page": tr["page"],
                          "sel": {k: tr["sel"].get(k, "") for k in ("name", "colors", "by")}},
                "mat": {"rep": self.mat_rep, "size": self.mat_size.value(), "detail": self.mat_detail.currentData(),
                        "projection": self.mat_proj.currentData(), "opacity": self.mat_opacity.value()}}

    def set_state(self, s):
        """Put the window back. Whatever is missing or makes no sense here is left as it is."""
        def cols(x):
            out = [norm_hex(c) if isinstance(c, str) else None for c in x] if isinstance(x, list) else []
            return out if out and None not in out and len(out) <= MINE_MAX else None

        def number(x, low, high, other):
            ok = isinstance(x, (int, float)) and not isinstance(x, bool) and low <= x <= high
            return x if ok else other

        def part(key):
            return s[key] if isinstance(s.get(key), dict) else {}
        cm, hs, tr, mat = part("cm"), part("hs"), part("trend"), part("mat")
        for k in self.n:
            self.n[k] = int(number(part("n").get(k), 1, MINE_MAX, self.n[k]))
        if cm.get("name") in self.cat_by_name:
            a, b = number(cm.get("a"), 0, 1, 0.0), number(cm.get("b"), 0, 1, 1.0)
            self.cm = {"name": cm["name"], "rev": bool(cm.get("rev")), "a": min(a, b), "b": max(a, b)}
        for k, known in (("rule", RULE), ("engine", ENGINES), ("order", [self.order.itemData(i) for i in range(self.order.count())])):
            if hs.get(k) in known:
                self.hs[k] = hs[k]
        self.hs["seed"] = norm_hex(str(hs.get("seed", ""))) or self.hs["seed"]
        for k, low, high in (("spread", 0, 360), ("variation", 0, 1), ("light", -1, 1), ("vib", 0, 4), ("jitter", 0, 10 ** 6)):
            self.hs[k] = number(hs.get(k), low, high, self.hs[k])
        self.pts = harmony_points(self.hs["seed"], self.hs["rule"], self.n["harm"], self.hs)
        if tr.get("src") in TREND_SOURCES:
            self.tr_state["src"] = tr["src"]
            self.load_trend()
        if tr.get("mood") in MOOD:
            self.tr_state["mood"] = tr["mood"]
            self.tr_mood.blockSignals(True)
            self.tr_mood.setCurrentIndex(max(0, self.tr_mood.findData(tr["mood"])))
            self.tr_mood.blockSignals(False)
        self.tr_state["page"] = int(number(tr.get("page"), 0, 10 ** 6, 0))
        sel = tr.get("sel") if isinstance(tr.get("sel"), dict) else {}
        if cols(sel.get("colors")):
            sel = mine_item(sel.get("name", ""), sel["colors"], sel.get("by") or "")
            self.tr_state["sel"] = next((i for i in self.tr_lists.get(self.tr_state["src"], []) if _same_palette(i, sel)), sel)
        for k in self.pal:
            self.pal[k] = cols(part("pal").get(k)) or self.pal[k]
            past = part("hist").get(k)
            for side in ("u", "r"):
                old = past.get(side) if isinstance(past, dict) else None
                self.hist[k][side] = [c for c in map(cols, old if isinstance(old, list) else []) if c][-60:]
        self.assign = {str(t): norm_hex(c) for t, c in part("assign").items() if isinstance(c, str) and norm_hex(c)}
        if mat.get("rep") in self.mat_rep_btns:
            self.mat_rep_btns[mat["rep"]].setChecked(True)
            self.set_mat_rep(mat["rep"])
        self.mat_size.setValue(int(number(mat.get("size"), 3, 30, self.mat_size.value())))
        self.mat_opacity.setValue(int(number(mat.get("opacity"), 10, 100, 100)))
        for box, key in ((self.mat_detail, "detail"), (self.mat_proj, "projection")):
            if box.findData(mat.get(key)) >= 0:
                box.setCurrentIndex(box.findData(mat[key]))
        size = s.get("size")
        if isinstance(size, list) and len(size) == 2:
            self.resize(int(number(size[0], 720, 6000, self.width())), int(number(size[1], 300, 4000, self.height())))
        self.refresh_targets(quiet=True)
        if isinstance(s.get("target"), str):  # a selection, never a second command
            self.target.setCurrentText(re.split(r"[;\r\n]", s["target"])[0].strip()[:500] or "all")
        self.sync_cmap_ui()
        self.sync_harm_ui()
        shown = [k for k in self.TABS if not self.tab_btns[k].isHidden()]
        if s.get("last_tab") in self.pal:
            self.last_tab = s["last_tab"]
        self.switch_tab(s["tab"] if s.get("tab") in shown else self.last_tab)

    def write_session(self, path):
        """Everything in one file. Returns how many materials could not be kept."""
        state = {"molnympheas": APP_VERSION, "program": ENV, "window": self.state(), "materials": [], "studio": {}}
        scene, textures, lost = None, {}, 0
        if MAT:
            state["lights"] = {k: MAT["lights"]["store"][k] for k in ("on", "ambient", "lamps", "axes")}
            state["materials"], lost = MAT["recipes"]()
            state["studio"] = {k: v if isinstance(v, (str, bool)) else [float(x) for x in v] if hasattr(v, "__len__") else float(v)
                               for k, v in MAT["lit"].items() if v is not None}
            for x in state["materials"]:
                if x["name"] not in MAT["materials"]:
                    textures[x["name"]] = MAT["pack_texture"](x["name"])
            scene = MAT["scene_out"]()
        session_write(path, state, scene, textures)
        self.session_path = path
        return lost

    def read_session(self, path):
        """Put everything back. Returns what could not be."""
        state, scene, textures = session_read(path)
        wrong, todo = [], [x for x in state.get("materials") or [] if isinstance(x, dict)]
        lit = state.get("lights") if isinstance(state.get("lights"), dict) else {}
        if scene is not None and MAT:
            MAT["lights"]["change"](on=False)
            MAT["scene_in"](scene)
            studio = state.get("studio")
            if isinstance(studio, dict) and studio:
                MAT["lit"].update({k: tuple(v) if isinstance(v, list) else v for k, v in studio.items()})
            names = {}
            for name in {x.get("name") for x in todo} & set(textures):
                try:
                    names[name] = MAT["unpack_texture"](name, textures[name])
                except Exception as e:
                    wrong.append(f"{name}: {e}")
            wrong += MAT["rebuild"]([dict(x, name=names.get(x.get("name"), x.get("name"))) for x in todo])
            self.mat_light.blockSignals(True)
            self.mat_light.setChecked(bool(MAT["lit"]))
            self.mat_light.blockSignals(False)
        elif ENV != state.get("program"):
            wrong.append(f"the 3D scene is for {ENV_NAMES.get(state.get('program'), 'another program')}: only the palettes and "
                         "settings are back")
        if MAT and lit:
            try:
                axes = np_axes(lit.get("axes"))
                MAT["lights"]["change"](lamps=[x for x in lit.get("lamps") or [] if isinstance(x, dict)], ambient=lit.get("ambient") or 0)
                MAT["lights"]["store"]["axes"] = axes
                self.lamps = [dict(x) for x in MAT["lights"]["store"]["lamps"]]
                if lit.get("on") and scene is not None:
                    MAT["lights"]["change"](on=True)
            except (ValueError, TypeError) as e:
                wrong.append(f"lights: {e}")
            self.sync_lamps()
        self.set_state(state["window"])
        self.session_path = path
        return wrong

    def save_session(self):
        name = re.sub(r"[^\w -]+", "", self.structure_name()).strip() or "molnympheas"
        path = self._save_path("Save session", self.session_path or os.path.join(os.path.expanduser("~"), name + ".molnym"),
                               SESSION_FILES)
        if not path:
            return
        if not path.lower().endswith(".molnym"):
            path += ".molnym"
            if os.path.exists(path) and not self.ask("Replace this file?", f"{os.path.basename(path)} already exists.", "Replace"):
                return
        self.say("Saving…")
        self.msg.repaint()
        try:
            lost = []
            self.busy(lambda: lost.append(self.write_session(path)))
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>The session was not saved: {esc(e)}</span>")
            return
        self.say(f"Session saved to <b>{esc(path)}</b>." + (f" {lost[0]} material(s) from an older version were left out: apply them "
                                                         "again, then save." if lost[0] else ""))

    def open_session(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Open a session", self.session_path, SESSION_FILES)
        if not path:
            return
        busy = cmd.get_names("objects") if ENV == "pymol" else chimerax_session().models.list() if ENV == "chimerax" else []
        if busy and not self.ask("Open this session?", "It replaces everything open now. What was not saved is lost.", "Open"):
            return
        self.say("Opening…")
        self.msg.repaint()
        try:
            wrong = []
            self.busy(lambda: wrong.extend(self.read_session(path)))
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>The session could not be opened: {esc(e)}</span>")
            return
        self.say(f"<b>{esc(os.path.basename(path))}</b> is back." if not wrong else
                 f"<span style='color:{WARN}'>{esc(os.path.basename(path))} is back, except: {esc('; '.join(wrong))}</span>")

    def ask(self, title, text, yes):
        box = QtWidgets.QMessageBox(self)
        box.setWindowTitle(title)
        box.setText(f"<b>{title}</b>")
        box.setInformativeText(text)
        go = box.addButton(yes, _e(QtWidgets.QMessageBox, "ButtonRole", "AcceptRole"))
        box.addButton("Cancel", _e(QtWidgets.QMessageBox, "ButtonRole", "RejectRole"))
        _exec(box)
        return box.clickedButton() is go

    # ---------------------------------------------------------------- files
    def _save_path(self, title, default, filt):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, title, default, filt)
        return path

    def save_json(self):
        path = self._save_path("Save palette", "molnympheas_palette.json", "JSON Files (*.json);;All Files (*)")
        if not path:
            return
        try:
            with open(path, "w") as f:
                json.dump({"colors": self.cur_pal(), "palette_name": f"molnympheas_{self.tab}"}, f, indent=4)
            self.say(f"Saved {len(self.cur_pal())} colours to {esc(path)}")
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>Could not save: {esc(e)}</span>")

    def save_hex(self):
        path = self._save_path("Save hex list", "molnympheas_palette.txt", "Text Files (*.txt)")
        if not path:
            return
        try:
            with open(path, "w") as f:
                f.write("\n".join(self.cur_pal()) + "\n")
            self.say(f"Saved {len(self.cur_pal())} colours to {esc(path)}")
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>Could not save: {esc(e)}</span>")

    def load_palette(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Import a palette", "", PALETTE_FILES)
        if not path:
            return
        try:
            if os.path.getsize(path) > TREND_MAX_BYTES:
                raise ValueError("the file is too large for a palette")
            with open(path, "rb") as f:
                raw = f.read()
            self.import_palettes(read_palettes(raw, os.path.splitext(os.path.basename(path))[0]))
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>Could not read {esc(path)}: {esc(e)}</span>")

    def paste_palette(self):
        text = QtWidgets.QApplication.clipboard().text()
        try:
            self.import_palettes(read_palettes(text[:TREND_MAX_BYTES].encode("utf-8", "replace"), "Pasted palette"))
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>Could not read the clipboard: {esc(e)}</span>")

    @staticmethod
    def _fit(cols):
        """At most MINE_MAX colours, spread over the whole list."""
        k = len(cols) - 1
        return cols if k < MINE_MAX else [cols[round(i * k / (MINE_MAX - 1))] for i in range(MINE_MAX)]

    def import_all(self, found):
        count = []

        def change(items):
            count.append(sum(mine_add(items, mine_item(n, self._fit(c))) for n, c in reversed(found)))
        if self.load_mine(change):
            self.switch_tab("trend")
            self.choose_trend_source("mine")
            same = len(found) - count[0]
            self.say(f"{count[0]} palettes saved in My palettes." + (f" {same} were already there." if same else ""))

    def import_palettes(self, found):
        """Put a palette in Custom, asking which one when there are several."""
        if not found:
            self.say("No colours were found. Hex codes such as #69D2E7 always work.")
            return
        name, cols = found[0]
        if len(found) > 1:
            every = f"All {len(found)} palettes → My palettes"
            names = [every] + [f"{i}. {n or 'Untitled'} ({len(c)} colours)" for i, (n, c) in enumerate(found, 1)]
            pick, ok = QtWidgets.QInputDialog.getItem(self, "Import a palette", "Which palette?", names, 0, False)
            if not ok:
                return
            if pick == every:
                self.import_all(found)
                return
            name, cols = found[names.index(pick) - 1]
        total = len(cols)
        cols = self._fit(cols)
        self.set_pal("custom", cols)
        self.say(f"Loaded {len(cols)} of {total} colours from {esc(name)}." if total > MINE_MAX else
                 f"Loaded {total} colours from {esc(name)}.")

    def export_script(self, kind):
        pal = self.cur_pal()
        if kind == "pml":
            path = self._save_path("Export PyMOL script", "molnympheas_palette.pml", "PyMOL scripts (*.pml)")
            lines = ["# MolNympheas palette"] + [f"set_color mn_{i + 1}, {rgb01(h)}  # {h}" for i, h in enumerate(pal)]
        else:
            path = self._save_path("Export ChimeraX script", "molnympheas_palette.cxc", "ChimeraX scripts (*.cxc)")
            lines = ["# MolNympheas palette"] + [f"color name mn_{i + 1} {h}" for i, h in enumerate(pal)]
        if not path:
            return
        try:
            with open(path, "w") as f:
                f.write("\n".join(lines) + "\n")
            self.say(f"Exported {len(pal)} colours to {esc(path)}")
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>Could not export: {esc(e)}</span>")

    def export_ase(self):
        colors = self.cur_pal()
        path = self._save_path("Export as Adobe Swatch (.ase)", "molnympheas_palette.ase", "ASE Files (*.ase)")
        if not path:
            return
        if not path.lower().endswith(".ase"):
            path += ".ase"
        try:
            blocks = b""
            for hx in colors:
                r, g, b = hex_to_rgb(hx)
                name = f"MolNympheas_{hx}".encode("utf-16be") + b"\x00\x00"
                payload = (struct.pack(">H", len(name) // 2) + name + b"RGB " +
                           struct.pack(">fff", r, g, b) + struct.pack(">H", 0))
                blocks += struct.pack(">H", 0x0001) + struct.pack(">I", len(payload)) + payload
            header = b"ASEF" + struct.pack(">HHI", 1, 0, len(colors))
            with open(path, "wb") as f:
                f.write(header + blocks)
            self.say(f"Saved Adobe swatches to {esc(path)}")
        except Exception as e:
            self.say(f"<span style='color:{BAD}'>ASE export failed: {esc(e)}</span>")


# ==========================================
# LAUNCHER
# ==========================================
def launch_app():
    app = QtWidgets.QApplication.instance()
    standalone = app is None
    if standalone:
        app = QtWidgets.QApplication(sys.argv)
    global main_window
    bring_palettes()
    main_window = getattr(app, "_molnym_beta_window", None)
    if not isinstance(main_window, MolNympheasUI):  # none yet, or one from an older copy of this script
        main_window = MolNympheasUI()
        app._molnym_beta_window = main_window  # keep a reference so ChimeraX doesn't garbage-collect it
    main_window.show()
    main_window.raise_()
    if standalone:
        sys.exit(_exec(app))


def bring_palettes():
    """First start: copy My palettes from the official version, which is only read."""
    old = os.path.join(os.path.expanduser("~"), ".molnympheas", "my_palettes.json")
    try:
        if os.path.exists(old) and not os.path.exists(mine_path()):
            os.makedirs(os.path.dirname(mine_path()), exist_ok=True)
            shutil.copyfile(old, mine_path())
    except OSError as e:
        print(f"MolNympheas Warning: My palettes were not copied. {e}")


if ENV == "pymol":
    def __init_plugin__(app=None):
        from pymol.plugins import addmenuitemqt
        addmenuitemqt("MolNympheas Beta", launch_app)


def _own_module():
    """After PyMOL's `run`: load this file again as a module of its own, and give PyMOL its names back."""
    import types
    g = globals()
    kept, path = g["_mn_beta_kept"], g["__script__"]
    for k in [k for k in g if k not in kept]:
        del g[k]
    g.update(kept)
    mod = types.ModuleType("molnympheas_beta")
    mod.__file__ = mod.__dict__["__script__"] = path
    sys_modules = __import__("sys").modules
    sys_modules["molnympheas_beta"] = mod
    with open(path, encoding="utf-8") as f:
        exec(compile(f.read(), path, "exec"), mod.__dict__)
    mod.launch_app()


# Opened as a script: show the window. Installed as a PyMOL plugin: wait for the menu.
if __name__ == "pymol":
    _own_module()
elif ENV == "chimerax" and not chimerax_session().ui.is_gui:
    print("MolNympheas: no window without the ChimeraX interface. The molmaterial command is ready.")
elif __name__ == "__main__" or ENV == "chimerax":
    launch_app()
