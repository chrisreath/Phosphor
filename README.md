# Phosphor

A standalone WebGL2 laboratory for stacked stroke planes, illumination sweeps, stroke-travel scans, depth staggering, sliced forms, and procedural scene effects.

## Run

From the repository folder, run:

```sh
python3 server.py
```

Open `http://localhost:8978`.

The app also works by opening `index.html` directly, but the local feedback archive requires `server.py`. It has no build step, package manager, or external dependencies.

## Why The App Is One File

The interface, WebGL2 shaders, camera system, and animation engine all live in `index.html`. You can run or share the HTML file on its own.

## Current System

- Motion: eight travel modes, five sweep profiles, line fill, attack/release, row handoff, concurrent additive scans, illumination-only glow, and four motion presets.
- Scene: up to 64 depth planes; Box, Cylinder, Sphere, Cone, and Diamond forms; horizontal or concentric stroke layouts; exact-cube geometry; six camera views.
- Effects: Clean, Electric Edge, Edge Chase, Rhythmic Blocks, Radial Moire, and Hybrid recipes with editable pattern strength, density, curvature, depth duotone, independently timed perimeter illumination, edge glow, and color.
- Inspect: plane outlines, selectable parts, labels, leader lines, and focused spec callouts.
- Transport: pause/play, reset, PNG export, reversible auto rotation with adjustable orbit speed, and Space playback control from the canvas.
- Preference capture: `Y` keeps a study, `N` passes it, and `C` copies the current canvas PNG. Captures save under the git-ignored `feedback/` folder with the PNG, full settings, animation/camera context, and a deduplicated `feedback.jsonl` index. Repeating identical settings updates the existing vote instead of creating a duplicate.
- Camera: drag to orbit, Shift/right-drag to pan, mouse wheel to zoom, arrow keys to orbit, WASD/QE to move, and six state-aware preset views.
- Interface: a 304px smoked-glass adjustment panel with compact mono-value rows, thin instrument sliders, folder-style groups, and a mobile sheet above the transport. Decorative backing panes were removed because this build has one inspector. Keyboard, reduced-motion, reduced-transparency, and control-label accessibility remain intact.

## Project Map

- `index.html` - complete zero-dependency application.
- `server.py` - static local server plus the feedback archive endpoints.
- `PRODUCT.md` - product intent and interface principles.
- `docs/DESIGN-NOTES.md` - rendering, controls, and QA notes.
- `docs/QA-REPORT.md` - release-candidate interaction, visual, and accessibility matrix.
