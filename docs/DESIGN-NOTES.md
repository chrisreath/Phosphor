# Phosphor V2 Design Notes

## Scene Recipes

- Clean uses stacked parallel planes with additive brightness where lines overlap. The default Band Sweep motion staggers a narrow illuminated region through depth.
- Electric Edge combines depth duotone with independent lighting at each plane boundary.
- Edge Chase moves a luminous trail around each plane perimeter and gives it an adjustable halo.
- Rhythmic Blocks varies the width and brightness of stroke segments using stable hashes.
- Radial Moire intersects the strokes with a radial ridge field.
- Hybrid combines segmentation, curvature, depth color, and edge accents.

## Rendering Model

The fragment shader raycasts up to 64 evenly indexed depth planes. For every valid plane intersection it:

1. Applies object rotation and per-depth XY drift.
2. Evaluates the selected form as a depth-dependent signed distance crop.
3. Builds the parallel line ridge field and optional pattern field.
4. Evaluates travel coordinates for the selected motion mode.
5. Applies scan timing, row masks, attack/release, plane gating, and side falloff.
6. Builds an optional broad line fringe from the moving illumination only.
7. Colors the contribution using phosphor tint, depth duotone, and edge accent.
8. Adds the transparent contribution to the accumulated stack.

`Clean` uses zero effect strength and therefore follows the original shader path. Effects are composed before accumulation, so overlapping planes genuinely layer color and brightness.

Stroke Layout selects the base stroke coordinate. Horizontal Lines use plane-local Y. Concentric Rings use normalized radial distance, producing nested circles on square planes and fitted ellipses when plane width and height differ. Pattern segmentation switches from X to polar angle in ring mode, so Blocks and Dashes wrap around each circumference. Line Travel also switches to polar angle and row sequencing switches to radius, making illumination move around rings rather than cutting across them. Sphere cropping remains depth dependent, so every plane receives a differently sized circular slice.

## Motion And Camera

The motion clock is independent from camera motion. Pause freezes illumination while auto rotation can continue for inspection. Auto rotation is disabled by default, accepts negative speed for reverse orbit, and suspends while the pointer or keyboard is actively controlling the camera.

`Light Glow` is also independent from the base grid. Glow Strength adds an illumination-only halo; Glow Spread lowers the ridge sharpness of that halo so it expands around lit lines. A value of zero preserves the original crisp rendering, and neither control softens idle lines, spec outlines, or procedural scene edges.

Edge accents have their own motion and halo path. `Perimeter Sweep` computes a clockwise coordinate around rectangular boundaries and a polar coordinate around curved forms. Its independent clock moves a luminous head around that coordinate while Edge Trail Length retains part of the path behind it. `Static Edge Base` optionally keeps the full outline visible underneath; the moving trail then adds brightness on top instead of replacing it. Edge Loop Duration, Edge Sweep Feather, Reverse Edge Path, and Edge Plane Stagger do not depend on the interior illumination clock. The shared feather softens both the leading head and trailing release. `Edge Glow Strength` and `Edge Glow Spread` add a colored halo around both contributions, evaluated just outside the form crop as well as inside it. `Edge Chase` starts with an 18 percent static base.

Motion presets are deterministic but restricted to Motion-owned state. Applying Band Sweep, Line Cascade, Double Sweep, or Ladder Sweep no longer resets the selected form, stroke layout, scene recipe, grade, camera, or inspect state. Scene recipes and motion presets can therefore be layered in either order.

The camera uses a stable target-orbit model. The Front view removes object tilt and uses a narrow lens so it reads as orthographic-like rather than a skewed perspective view.

Every camera preset now owns a complete view, including the object rotation needed for that composition. Moving from Front back to Default therefore restores the initial tilt instead of leaking Front's zero-tilt state into the next view. Preset buttons expose the active view; manual orbit, pan, zoom, or auto rotation clears the indicator to communicate a custom camera.

## Interface System

The adjustment panel uses a 304px smoked-glass surface with a 22px backdrop blur, 78 percent material alpha, and 12px corner radius. Tuning rows use 36px heights, 12px labels, 10px monospaced values, and 2px range tracks. Motion, Scene, and Inspect each have a tab. The separate bottom toolbar holds playback and export controls.

At 760px and below, the inspector sits above the bottom toolbar. Coarse pointers expand rows to 44px. The `prefers-reduced-transparency` setting gives the panel a solid surface.

Accessibility work includes a skip link, semantic main/complementary/toolbar regions, labeled tab panels, Arrow/Home/End tab navigation, pressed states for segmented controls and presets, named inputs, slider value text, visible focus outlines, an always-visible canvas focus ring, 24px minimum targets, live rendering/export status, touch-safe camera interaction, and reduced-motion startup behavior. Muted body text now clears WCAG AA contrast over both the black shell and charcoal widgets. Space pauses or resumes from the canvas; Escape closes inspection and returns focus to the scene.

Spec labels use native buttons when they highlight a selectable scene part. Their layout runs a deterministic collision pass against the other labels, the control rail, and the transport bar. The full 11-label desktop overview now remains readable without overlaps while focused selection still reduces the view to one callout.

Camera input updates only camera-owned controls during drag, wheel, and held-key navigation. Arrow keys on focused tabs are isolated from global camera shortcuts, and losing window focus clears held keys.

## Verification

Playwright QA was run at 1280 x 720 and 390 x 844. The full release matrix is in `QA-REPORT.md`.

- No console or page errors.
- WebGL canvas nonblank at both sizes.
- Panel and bottom transport remain inside the mobile viewport.
- No document overflow at the mobile viewport.
- All six effect recipes report the correct pressed state and render distinct nonblank fields.
- Sphere + Concentric Rings + Edge Chase survives motion-preset changes.
- Edge Chase changes across frames with interior Light Strength set to zero.
- Tab arrow navigation produces zero camera-yaw drift; canvas arrows still orbit.
- Reduced-motion startup reports a paused animation clock.
- All 64 range inputs expose formatted value text; there are no unlabeled inputs, unnamed buttons, duplicate IDs, broken `aria-controls` references, or visible targets below 24px.
- The complete 11-label Spec Mode overview has zero label-to-label, label-to-panel, or label-to-transport collisions at 1280 x 800.
