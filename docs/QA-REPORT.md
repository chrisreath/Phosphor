# Phosphor V2 QA Report

Release-candidate pass completed 2026-07-09 against the standalone project served at `http://localhost:8978`.

The coverage below records the July 9 release-candidate pass. The panel styling changed on July 10. The updated build passed a JavaScript syntax check, and screenshot QA was pending at the time.

## Coverage

| Area | Result |
|---|---|
| JavaScript syntax | Pass |
| WebGL2 shader compilation | Pass |
| Uniform bindings | 81 declared / 81 bound / 0 missing |
| Console and page errors | 0 |
| Scene recipes | 6/6 selected correctly and rendered distinct nonblank fields |
| Form/layout composition | Sphere + Concentric Rings + Edge Chase persisted through Band Sweep and Line Cascade |
| Independent edge motion | 137,946 pixels changed across two frames with interior Light Strength at `0` |
| Static edge layering | Edge Chase exposed `18%` Static Edge Base under the moving perimeter trail |
| Tab keyboard isolation | Inspect selected; camera yaw delta exactly `0 deg` |
| Canvas keyboard camera | ArrowRight changed yaw by `-2.9 deg` during the test interval |
| Reduced motion | Animation started paused; transport reported `Play` / `Resume animation` |
| Desktop canvas | 1280 x 720, nonblank |
| Mobile canvas | 390 x 844, nonblank |
| Mobile overflow | None; document width remained exactly 390px |
| Mobile panel / transport | Both remained fully inside the viewport |
| Panel end-of-scroll | Final Camera row remained fully visible at desktop and 390px mobile widths |
| Numeric output width | Signed camera degrees rendered without truncation or overflow |
| Desktop rail | Reduced from 448px to 384px with no visible text clipping or horizontal control overflow |
| Control semantics | 0 unlabeled inputs, unnamed buttons, duplicate IDs, or broken `aria-controls` targets |
| Slider announcements | 64/64 ranges expose formatted `aria-valuetext` |
| Target size | 0 visible controls below 24px at 1280 x 800 or 390 x 844 |
| Spec callout layout | 11 visible labels; 0 label, panel, or transport collisions at 1280 x 800 |
| Mobile transport | 374px wide inside a 390px viewport; no clipped button text |

## Scene Recipe Metrics

The values below are grayscale whole-canvas measurements. They are regression signals, not aesthetic targets.

| Recipe | Nonblack pixels | Mean | Std. dev. |
|---|---:|---:|---:|
| Clean | 415,671 | 28.698 | 52.400 |
| Electric Edge | 397,168 | 31.310 | 57.501 |
| Edge Chase | 485,667 | 53.067 | 79.759 |
| Rhythmic Blocks | 453,204 | 32.807 | 55.621 |
| Radial Moire | 424,177 | 33.310 | 60.227 |
| Hybrid | 381,688 | 27.997 | 52.582 |

## Review Fixes

| Before | After | Why |
|---|---|---|
| Circular strokes still used straight X/Y travel | Line Travel uses ring angle and row sequencing uses radius | Illumination now follows the geometry it claims to describe |
| Band Sweep copied the entire default state | Motion presets reset only Motion-owned parameters | Scene effects, forms, grade, and camera remain composable |
| Scene/Camera edits cleared Motion preset state | Only Motion-owned edits clear the active Motion preset | Selection state now reflects actual ownership |
| Camera input resynced every control | Camera input updates seven camera controls only | Removes unnecessary DOM work during continuous interaction |
| Arrow keys on tabs also reached camera shortcuts | Interactive controls are excluded from global camera keys | Keyboard tab navigation no longer moves the scene |
| Perimeter trail had a hard leading seam | Edge Sweep Feather softens head and tail | The loop reads as a traveling illumination rather than a cutout |
| Ring-mode spec labels described left/right lines | Labels and highlights use stroke/radius/angle language | Spec Mode remains trustworthy in both layouts |
| Outer panel and inner scroll used separate height formulas | Panel is now a flex column with one constrained scroll region | Removes the hidden 35px strip that clipped final controls |
| Camera degrees used the long `deg` suffix | Compact degree symbol plus a wider output track | Signed values remain readable without ellipsis |
| Desktop panel remained 448px wide | Reduced rail to 384px and rebalanced label/slider/output tracks | Recovers scene space while preserving readable values |
| Muted text used 50 percent opacity | Raised to 60 percent | Clears AA contrast for 14px support text over the dark widgets |
| Front camera changed tilt but other presets did not restore it | Every camera preset owns its intended tilt and exposes pressed state | Prevents view-order state leakage and clarifies custom camera movement |
| Clickable spec annotations were generic elements | Selectable annotations are native buttons with pressed state | Restores keyboard operation and scene-part semantics |
| Spec labels could pile up near the lower plane | Deterministic placement avoids labels, rail, and transport collisions | Overview mode remains readable before choosing a focused part |
| Pause/Play used toggle pressed semantics despite changing commands | Dynamic action label announces Pause or Resume | Matches the control's actual command model |

## Residual Constraints

- 64 planes is the deliberate shader ceiling; high plane counts plus wide edge glow remain GPU-intensive.
- Additive accumulation can clip at intentionally aggressive settings. Exposure, Edge Accent, Edge Glow, and Static Edge Base are the intended controls.
- PNG is the only built-in export. Looping GIF/video export remains future work.
