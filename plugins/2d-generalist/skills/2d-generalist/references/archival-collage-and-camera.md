# Newspaper Archives, Collage, 3D Projector and Camera Finishing (2D / 2.5D / 3D)

<!-- skill-navigation:start -->
## Reading Map

- [Newspaper Archives, Collage, 3D Projector and Camera Finishing (2D / 2.5D / 3D)](#newspaper-archives-collage-3d-projector-and-camera-finishing-2d--25d--3d)
- [1. Historical Newspapers: Flickering Zoom, Hand-Drawn Circles and Magnifier (#01, #29, #46, #66)](#1-historical-newspapers-flickering-zoom-hand-drawn-circles-and-magnifier-01-29-46-66)
- [2. Collage, 3D Paper Unfold and Cut-Paper Animation (#15, #32, #43, #63)](#2-collage-3d-paper-unfold-and-cut-paper-animation-15-32-43-63)
- [3. Turning a Still Photo into a 2.5D Parallax Scene with Depth Titles (#05, #07, #30)](#3-turning-a-still-photo-into-a-25d-parallax-scene-with-depth-titles-05-07-30)
- [4. Vintage 3D Slide Projector and Film Dust (#14)](#4-vintage-3d-slide-projector-and-film-dust-14)
- [5. Ink Smoke Transitions, Film Burn and Custom Brush Strokes (#41, #42, #49)](#5-ink-smoke-transitions-film-burn-and-custom-brush-strokes-41-42-49)
- [6. The Master Vox Finishing Stack](#6-the-master-vox-finishing-stack)
- [7. Desk Collage and Its Camera, Measured (Vox History Videos, 2026-12)](#7-desk-collage-and-its-camera-measured-vox-history-videos-2026-12)
<!-- skill-navigation:end -->

> **Measured against real Vox, 2026-11-09:** 2.5D parallax (§3) is confirmed: keystoned planes, background defocus,
> the camera moving every frame at 24 fps. A slow ease-in newspaper push is confirmed, but the accelerating
> 15-to-3-frame flicker stack (§1A), the 3D slide projector (§4) and torn paper (§2) were not seen in six videos.
> Newspaper shots cut 1.75-5.5 s apart. Treat the unseen effects as stylised options, not the Vox look.

## 1. Historical Newspapers: Flickering Zoom, Hand-Drawn Circles and Magnifier (#01, #29, #46, #66)

### A. Flickering Newspaper Keyword Zoom (#29)
Use this to show that an event covered whole front pages. For example, the keyword *"MOON"* appears on dozens of newspapers.
1. **Remove the newspaper background.** Put the newspaper over a `Crumpled Paper Texture`. Set the newspaper to the `Multiply` blend mode. You can also use `Extract` / `LumaKeyer` and pull `White Point` down to remove the white background, so the crumpled paper grain shows through the text.
2. **Lock the zoom centre on the keyword.** Create a `Null Object` with its centre exactly on the keyword. Parent the newspaper layers to the `Null` and animate `Scale` to zoom in on that keyword.
3. **Cut in an accelerating rhythm (Accelerating Match-Cut Stack).**
   - In the first part, cut the layer every `15 to 19 frames`. Shorten the gap to `8 -> 5 -> 3 frames` in the last part. Replace each cut with another newspaper so that **the keyword sits at the same position on every newspaper**.
   - At each newspaper change, shift or rotate the crumpled paper layer underneath a little. You can also use the expression `posterizeTime(2); wiggle(10, 600)` on an oversized paper layer. The paper grain then jumps with every newspaper.
4. **Finish with a highlight.** On the last newspaper, run a yellow highlighter stroke (`Multiply` + `Roughen Edges` + `Trim Paths`) over the keyword. At the same time, turn on an `Adjustment Layer` with `Gaussian Blur` and an `Inverted Feathered Mask` cut around the headline. This blurs all the small text around it (#27, #29).

### B. Dynamic Colour Highlight and Dispersing Magnifier (Dynamic Color & Lens Highlight, #46)
Use this to circle and magnify several details on a technical drawing or newspaper page.
1. Duplicate the document layer into 2 copies:
   - The lower copy (`Black & White Base`): lower the contrast/brightness when the circles appear.
   - The upper copy (`Color Highlight Layer`): use `Set Matte` / `Track Matte` to cut it by a `Circle Shape Layer`. Link the `Tint` or `Hue/Saturation` colour directly to the circle colour. The lines inside the circle then switch to the matching deep colour automatically.
2. Add the **`CC Lens`** effect (or a convex lens `Displace`). Put an expression on its `Center` that follows the circle `Position` (`Size: 0 -> 20`). This looks like a magnifying lens gliding over the paper.

---

## 2. Collage, 3D Paper Unfold and Cut-Paper Animation (#15, #32, #43, #63)

### A. Multi-Angle Collage and Face Flicker (Vox Collage Flicker, #32)
1. **Mix photo materials.** Collect 4 to 6 pictures of the same person or subject at a similar face angle but in different materials (colour photo, black and white photo, old engraving, oil painting).
2. **Cut odd polygon masks.** Use the Pen Tool to cut the pieces as asymmetric polygons (eyes, half a face, shoulders) instead of even rectangles.
3. **Give each piece its own wiggle rhythm.** Put the expression `wiggle(1, 15)` (with `Posterize Time`) on each cut piece. Do the same for the scribbled lines (a `Squiggly Stroke` with `Roughen Edges` at different thicknesses: `7px`, `9px`, `12px`) that run across the collage.
4. **Make the eye and face flicker.** Cut the central photo layer into 4 to 5 short segments (`3 to 5 frames` each). Replace them with different photos, all aligned on the eye position. At the same time, the master `Null` scales gently from `85% -> 100%`.

### B. 3D Paper Unfold / Pop-Up Book Effect (#43)
Use this to make a building, character or banknote burst open like a 3D pop-up book.
1. **Bake the paper texture (Baked Paper Pre-comp).** Put a crumpled paper layer (`Multiply` + `Tint`) over the cutout photo. Cut it by the photo's **Alpha Track Matte**, then `Pre-compose` it. The paper grain then stays stuck to the object when it folds.
2. **Split the folds with Mask Intersect/Subtract.**
   - Divide the object into parts: centre body, left wing, right wing, top section.
   - Turn all the pieces into **3D Layers** (or 3D planes joined by hinges in Blender/Three.js).
   - Put the pivot (`Anchor Point`) of each piece **exactly on the fold line**.
3. **Animate the 3D hinge rotation (`X / Y Rotation`).**
   - The two side wings rotate on the `Y` axis from `±90°` (or `±160°`) open to `0°`, like butterfly wings. The top section rotates on the `X` axis from `-90°` up to `0°`, `6 frames` later (`Easy Ease` + `Motion Blur`).
   - Add ribbons or banknotes that curl and fly out from behind with `Wave Warp` (`Sine`, `Wave Height: 8`, `Wave Width: 220`, `Direction: Horizontal`) along a curved path (`Bezier Position Path`).

---

## 3. Turning a Still Photo into a 2.5D Parallax Scene with Depth Titles (#05, #07, #30)

Use this when you have only one historical photo but need a gripping 5 to 8 second shot.
1. **Split 3 depth layers (Foreground / Midground / Background).**
   - Cut the foreground subject (a person, a monument) and the midground out of the background.
   - Fill the missing background behind the subject with Inpainting / Clone Stamp. If the camera move is small, you can also scale the background up `8% to 12%` and blur it slightly.
2. **Arrange the layers in Z-space and place text between them (#05, #07).**
   - Push the background far away (positive `Z` in AE, negative `Z` in Blender and Three.js). Keep the midground at `Z = 0`. Pull the foreground close to the camera.
   - Put the **large title text between the Foreground and Background layers**. The foreground subject then hides a small part of the text when the `35mm` camera moves. This gives an instant sense of 3D space.

---

## 4. Vintage 3D Slide Projector and Film Dust (#14)

This is one of the most typical Vox effects. Use it to flip quickly through many maps or archive photos.

1. **Foreground slide frame (Foreground Slide Frame).**
   - Create an ivory or light grey solid. Cut a rounded rectangle hole in the middle (`Rounded Rectangle Mask` in `Subtract` mode) to make the border of a projected frame (Polaroid / 35mm Slide Mount).
   - Turn on **3D Layer** and pull this frame **closer to the Camera** than the plane that holds the photos underneath.
2. **Reverse depth of field (Out-of-Focus Foreground Frame).**
   - Turn on **Camera Depth of Field** on the `35mm` lens. Lock the focus distance (`Focal Distance`) on the **plane of the photo behind the frame**. The photo or map inside stays perfectly sharp. The white border near the camera gets a soft bokeh blur at its edge.
3. **Animate the frame push with a mechanical bounce (`X-Rotation Bounce`).**
   - When the slide frame slides up into the middle of the screen, add `X` rotation keyframes (`+12° -> -1° overshoot -> 0° settle`). It looks like a mechanical projector tray snapping into place.
   - Inside the frame, stack and cut 6 to 10 maps or archive photos. Flip to the next one every `8 to 12 frames` (`0.3s to 0.5s`) and stop on the main photo.
4. **Projector lens optics.**
   - Put these on top: `CC Lens` (`Size ~ 300` gives a slight barrel curve at the 4 corners) + `Chromatic Aberration` (`Red: +3, Green: +2, Blue: -1`) + film dust and scratches (`Screen` / `Add`) + a warm, yellowish vintage `Lumetri` grade.

---

## 5. Ink Smoke Transitions, Film Burn and Custom Brush Strokes (#41, #42, #49)

### A. Multi-Plane Smoke Luma Reveal (#41)
- Use a video of white smoke on black (raise the contrast with `Curves` and speed it up with `Time Stretch: 50%`) as a **Luma Matte**. It gradually reveals the photo of a historical figure (with `Saturation` lowered and `Contrast` raised).
- Place the main figure, the side figures and the handwritten document at different `Z` depths in 3D space. Each plane uses a smoke layer that moves in the opposite direction. The main plane has smoke rising from the top down, and the side plane has smoke rising from the bottom up. Add ember particles (`Embers` in `Color Dodge` mode) and a `35mm` Camera with DOF.

### B. Film Burn and Independent Wiggle Outline (#42)
- **A white outline that wiggles independently of the subject.** Duplicate the figure photo. On the lower layer, apply a negative `Simple Choker` (`-10` to `-20`) + an ivory `Fill`. Add the expression `wiggle(0.7, 8)` **only on the lower outline layer** and parent it to the upper photo layer. The white outline around the figure then drifts in gentle waves, independent of the photo. This makes the collage feel alive.
- **Film burn (`CC Film Burn` / Radial Luma Burn).** Apply a burn that spreads from the centre outwards (`Easy Ease`). Apply it in sync on the title text (`Overlay`) and on the castle or archive background behind it. This gives one consistent transition language.

### C. Custom Procedural Brush Stroke (#49)
Use this when you do not use a ready brush PNG and want a dynamic brush stroke with an adjustable ink dryness.
1. Create a `1000x1000` brush-head comp that holds `Turbulent Noise` (raise `Contrast` very high and use the `Brightness` slider to set how dense or hollow the bristles are). Cut it with a diagonal `Mask`.
2. Bring the brush head into the main comp and animate `Position` gliding sideways along a gentle curve.
3. Create an `Adjustment Layer` with the **`Echo`** effect (a very small `Echo Time: -0.002s`). Raise `Number of Echoes` until the copies join from start to end into one long brush stroke.
4. Apply `Tint` (to change colour) + `Roughen Edges` (`Rusty` type) + `Directional Blur` (`90°` horizontal, to smooth the bristle streaks) + a second `Roughen Edges` layer at the edge. Use this brush stroke as a background or as an **Alpha Matte** that reveals the title text.

---

## 6. The Master Vox Finishing Stack

Whether you build in **Remotion + Three.js**, **DaVinci Resolve Fusion** or **Blender 5.2**, always put these effects in the **last step** (on an Adjustment Layer / Post-Processing / Compositor). This keeps the edit fast and locks in the Vox quality.

| Order (bottom to top) | Finishing pass | Standard settings |
| --- | --- | --- |
| **Pass 1** | **Selective Focus / 35mm Depth of Field** (#27, #34, #66) | Lock focus on the main information area. In 2D, use an `Adjustment Layer` + `Fast Box Blur (3 to 5px)` or `Camera Lens Blur` with a freehand `Mask` (`Inverted` + `Feather: 150 to 300px`). |
| **Pass 2** | **Unsharp Mask / Tactile Crispness** (#32, #40, #48) | Raise edge sharpness slightly (`Amount: 25 to 45`, `Radius: 1.5 to 2.0`) to bring out the paper grain and ink grain. |
| **Pass 3** | **Subtle Chromatic Aberration & Lens Distortion** (#14, #48, #64) | Split the RGB channels slightly at the frame edge (`0.5px to 2.0px`) to remove the look of a perfect digital render. |
| **Pass 4** | **Vignette & S-Curve Grade** (#36, #41, #48) | Darken the 4 corners slightly (`Vignette`) + a gentle S-shaped `Curves`. Work at **16-bit per channel** (#36) if there is a gradient background (`Gradient Ramp`), to prevent banding. |
| **Pass 5** | **Static / Low-Speed Film Grain** (#27, #29, #39, #62) | Small film grain (`Intensity: 0.8 to 1.6`, `Animation Speed: 0` for still paper or `0.5` for archive film). Never leave the grain jumping wildly at the default speed. |
| **Pass 6** | **Posterize Time (`12 fps`)** (#01, #34, #39, #62) | Bring the rhythm of the graphics, collage and texture layers to `8 to 12 fps` (the 16mm editing standard). Keep the large camera pan/zoom moves smooth. |

---

## 7. Desk Collage and Its Camera, Measured (Vox History Videos, 2026-12)

The Vox history videos that tell a story from archive material use a desk collage, not a modern flat theme. A
user called the flat theme with chips and glow "AI slop" and asked for this look instead. Torn paper is part of
this look, so the 2026-11-09 note above does not apply here. Of seven Vox history videos sampled in 2026-12, only
two are paper-desk collages. The others lead with footage or a digital map, so read the camera numbers below as
the channel's style and the paper motions in B2 as the desk look's style.

### A. The look

- A near-black desk (about `#141416`) with a soft vignette and fine grain. The desk is the only background.
- Real archival prints: a scan on an aged paper border (about 3.5 % of the long side), a torn, deckled edge, and a
  soft contact shadow baked into the PNG. Desaturate photos about 75 % toward a warm grey. Keep charts in colour.
- Marks in two inks only: a red pen (about `#c0272d`, multiply, two passes for an uneven edge, slight wobble from
  seeded sines, never random per frame) and a yellow highlighter (about `#f1e23a`, multiply, uneven edges).
- Text is typed on a paper slip in a typewriter face, or set in a serif. No UI chips, glow, duotone or gradients.
- Look A puts prints on the desk under one camera. Look C lays a second print over the first, sliding in from a
  side. Use A for the beat and C as the insert that names a ship, a place or a person.

### B. Element motion

| Element | Curve and length |
| --- | --- |
| Print put down | `cubic-bezier(0.2, 0.9, 0.25, 1)`, 0.55 s, settling from a 4 degree turn |
| Print lifted away | `cubic-bezier(0.5, 0, 0.75, 0)`, 0.4 s, leaving to a side. A curve whose y stays below 1 at x = 1 makes the print jump at the end |
| Pen stroke | `cubic-bezier(0.45, 0.05, 0.25, 1)`. A strike-through lasts 0.18 s plus 1 s per 2600 px of line |
| Pen ring | 1.22 turns, so the end overshoots the start like a hand, 0.5 s |
| Highlighter | linear wipe, 0.5 s, then held |
| Typing | 18 characters a second |

A typewriter face is often proportional. Measure the typed width in the browser (`canvas.measureText`) before you
size a strike or a highlight. Do not estimate it from the character count.

### B2. Paper motion vocabulary

A cut where every sheet enters the same way reads as dull and repetitive, whatever the camera does. A user said
so of a render where every print slid up and every shot pushed in. Give each beat a different entrance and use
every direction. Seen in the Vox paper-desk videos (measured from frame strips):

- Place: the sheet slides in from any side (left, right, up, down) tilted 10 to 15 degrees and turns flat as it
  lands, 0.6 s, `cubic-bezier(0.2, 0.9, 0.25, 1)`. Scale it up 2 to 3 % while it is in the air.
- Lift-off reveal: the top sheet is lifted away to a side and shows the sheet under it, 0.4 s, ease-in.
- Page flip, a rough-edged wipe on a label, and a sheet that peeks in from behind a border.
- Pan across a row of prints with zero zoom while a year tag swaps, and a card that slides in vertically.
- Colour is stamped (red stamp, highlight, ring) only after the sheet has landed.

Stylised options, not seen in Vox, that a user asked for. Use each one at most once or twice in a cut:

- Unfold: the sheet arrives folded on a horizontal crease. The lower half lies flat and the upper half swings over
  on its hinge, showing the plain paper back first. Put `perspective()` inside the flap's own transform (an
  ancestor's `rotate` flattens `preserve-3d`), hide back faces, and shade the flap by `sin` of its angle. Start
  0.3 s after the slide lands, 0.8 s, slow start and soft landing, no bounce. A folded sheet carries its crease
  from the first frame, while it is still folded, and keeps it for the rest of the shot. A crease that appears as
  the flap lands, or a dark one, reads as fake (a user said so twice). Keep it faint: about half strength, so it
  reads only up close. Put the line just below the hinge, or it splits into dashes while the flap turns. Draw:
  - a valley line about 0.2 % of the sheet width thick that drifts 2 to 4 px irregularly (random heights at about
    ten knots joined smoothly, plus fine jitter). A line on slow sines reads as ruled at full frame,
  - a pale lit lip just under it in its own layer without `multiply`, because a light stroke under multiply
    vanishes,
  - soft shading on each half toward the valley, with every edge of the band fading to 0, or the band shows as a
    second hard strip,
  - a stroke gradient along the line that is darkest near the ends, where the fibres are crushed, and fades out just
    inside the paper edge, so no stub sticks past the sheet.
  Shade in warm brown (about `#5a3d1e`), not black, for a warm handmade feel. The crease relaxes by about a fifth
  over the 1.2 s after the flap lands.
- Torn join (avoid): two halves cut by `clip-path` polygons along one tear line come together from both sides,
  0.75 s. A user said two torn halves that meet read as fake. Do not use it as an entrance.
  Draw the tear as a few slow sine waves plus small seeded fibre steps (a regular zigzag looks like a saw). Show
  the paper's pale core as a thin polyline on the tear only, clipped to the sheet. A `drop-shadow` outline on
  the whole shape gives a white halo.
- Tear exit: the halves drift a hand's width apart, turn a few degrees and stay, 1.0 s. Use it on the payoff.

Every motion is a pure function of time. Never leave a blank sheet on screen during a transition: start typing as
the memo lands, and place the first print of a beat before a cover or pan brings it in.

No paper appears or vanishes in one frame, ever: every sheet moves, slides or is covered in and out. A user
called a neighbour sheet that vanished suddenly a glitch. The usual cause is the end of a join, when the join
layer is swapped for the plain beat: anything that differs between the two (a mirrored desk, a print that
overflowed the frame, a sheet that only the join drew) jumps. The jump check in D catches it.

### C. Camera

Measure the reference with `watch-video` (`references/measure-camera.md`). Seven Vox history videos gave:

- Moves last 1.0 to 3.7 s (median per video). Speed peaks at 0.29 to 0.47 of the move, near
  `cubic-bezier(0.5, 0, 0.35, 1)`. Linear moves are rare.
- 28 to 62 % of marks and print moves happen while the camera moves, and only 0 to 11 % in still holds. Start a
  move with the mark it follows (the pen line, the print that slides in) and let it land after the mark.
- Holds are mostly still in two videos and mostly drifting in five, at 0.004 to 0.016 frame widths per second
  with zoom counted as its relative change. If a hold feels frozen, give it a move or a mark, not more drift. A
  render that drifted at about 0.014 had no holds at all when measured. Drift at 0.004 to 0.006 at most.
- Gestures (push-in, pull-out, pan) across the seven: pan 40 to 69 %, push-in 21 to 47 %, pull-out 10 to 30 %.
  Give each beat one main gesture and never the same one in two neighbouring beats. Mix in true still holds
  (drift 0) and tilts down to a memo. A user found a cut "boring and repetitive" because every shot slowly pushed
  in. The cause was a camera helper whose zoom drift defaulted to a push: default zoom drift to 0 and pick a
  push only where the voice-over narrows to one thing.

Build each shot camera as a slow drift for the whole shot plus eased moves added on top. Each move adds its own
change scaled by its own ease, so moves can overlap and the speed never jumps. Blend zoom in log space. Presets per
footage type:

| Footage | Move length | Ease | Drift | Zoom drift |
| --- | --- | --- | --- | --- |
| Chart or map | 2.2 s | `cubic-bezier(0.5, 0, 0.3, 1)` | 0.002 fw/s | 0.25 %/s |
| Photo | 1.6 s | `cubic-bezier(0.5, 0, 0.3, 1)` | 0.002 fw/s | 0, or 0.35 %/s when this beat's gesture is a push |
| Document or memo | 1.1 s | `cubic-bezier(0.45, 0, 0.35, 1)` | 0.0015 fw/s | 0.2 %/s |

Never upscale a scan: at the deepest zoom, keep one screen pixel per source pixel or less. When a push goes into a
small part of a big chart (an island on an ocean chart), bake that part again from the full-size scan as its own
print and lay it over the chart as the camera arrives (look C).

### C2. Joins between beats

Vary the join too, and never use the same join twice in a row:

- Cut: on a hard beat in the voice-over.
The desk never moves in a lift or a cover: only paper does. A user saw the dark desk "fly with the transition"
when the whole beat, desk and all, was lifted or slid. Draw one still desk, then both beats without their desks,
and keep both beats moving for the whole join. Then no print of the next beat pops into a gap, and no print of the
old beat is left on screen when the join ends. A lift or a cover keeps the desk of the beat before it.

- Lift: the old prints are swept off to an upper corner with a growing shadow, and the next prints slide in under
  them from the opposite lower corner, 0.9 s. The throw must take every corner of the old prints off screen.
- Cover: the next prints slide up over the old ones, which are pushed up and out more slowly underneath, with a
  shadow on the new prints' leading edge, 0.65 s. The new prints must already carry their first mark.
- Start a join after the last mark of the old beat has been readable for at least 1 s. A typed line that left the
  screen 0.8 s after it appeared read as "changed before I could look". Type the line earlier, on the word that
  sets it up, and start the join on the next beat's first word, not before it.
- Pan across the desk: the camera travels one frame width. Move a desk twice as wide (the desk plus a mirrored
  copy) together with both beats, so the grain moves with the prints, 1.2 s. The beat a pan brings in keeps the
  mirrored desk until its own end, or the grain flips when the join ends. Clip the old beat at its edge that faces
  the new one, so a zoomed print that overflowed its frame does not vanish when the join ends.

### C3. Maps

A map should move the story, not sit as a backdrop. Two looks work in the desk collage:

- A real period chart (a scanned 1941 sea chart). Draw the route with the red pen and let a small print of the
  fleet ride the pen tip. The camera tracks the tip with overlapping moves (1.3 s long, a new one every 0.6 s),
  so it follows without stopping. Ring the start and the end. Type each place name as the line reaches it.
- A chart drawn from real geography (Natural Earth coast lines, the historical track) printed as an old chart:
  paper texture, a sepia wash and darker edges, tan land with hatching, water lining (a few thin coast lines
  fading out to sea), rhumb lines from a compass rose, a double frame and typed labels. Without the aging it
  reads as a digital map.

Keep the push into the map for the one beat where the place matters most. Label only what the voice-over names.

### C4. Hold boil: a still sheet stays alive

A frame that holds still reads as frozen. Hand-drawn animation answers this with "boil": the line wobbles a
little on every drawing. Give a settled sheet the same life, very lightly (the owner asked for a super-light
wobble with a sketchy-animation feel, 2026-12-09).

- Displace the whole sheet with SVG `feTurbulence` (fractalNoise, `baseFrequency` about 0.018, 2 octaves) into
  `feDisplacementMap`, at most 1.2 px. More reads as a broken lens, and ink lines start to shimmer. Shown 0.6,
  1.2 and 2.0 px at full size, the owner picked 1.2: alive, and not tiring to watch.
- Step the noise seed on twos or threes (12 fps on a 30 fps cut), never every frame: drawn boil changes per
  drawing, and a per-frame change reads as video noise.
- Boil only when nothing else moves. Ramp it in over about 0.35 s once the camera is under about 0.35 px per frame
  and the sheet has landed, and ramp it out before a join or an exit. Paper in motion never boils.
- Keep the filter on the sheet at scale 0 instead of adding it when the boil starts. Adding or removing a filter
  changes how the browser rasterizes the sheet, and that shows as a one-frame jump. Hold its noise seed still
  while the scale is 0: a stepping seed on an idle filter still redraws the page (see D).
- Never boil captions, the camera or the desk: the words must stay crisp, and a boiling desk reads as an earthquake.
- A half-scale preview halves the displacement: at 540p, 0.6 px and 1.2 px rendered almost the same (mean
  difference 0.16 of 255), and only 2.0 px showed. Judge boil strength on a full-size clip of one held shot.
- Measured on a hold: the mean frame change rose from 0.5 to about 1.0 (0 to 255 scale) on boil steps. Vox holds
  measured 0.2 to 1.2, so this stays inside the reference.

### C5. 2.5D on an action beat

An attack or any action beat gets one simple animated element, not a new scene, and the 2D camera becomes 2.5D
(the owner, 2026-12-09).

- Cut the subject (the plane, the ship) out of its print into its own layer: `scripts/cut_layer.py <print.png>
  --layer plane --polygon "x,y ..."`. Trace the outline by hand from a gridded crop. Threshold matting failed on a
  dark plane against smoke: it gave a ragged blob. Straight scissor facets with a cream rim read as cut paper.
- The tool also writes the print with the hole filled. Lay the cut-out on that filled print, aligned pixel for
  pixel, so at rest the print looks untouched.
- Give the layer depth: it shrinks faster than the print during a pull-out (scale 1.07 to 1.0 against a 1.3 to
  1.0 camera), drifts forward along its heading (about 3 % of the print width), climbs a little, and casts a
  shadow on the print that grows as it rises. A small, dark shadow did not read: use an offset of about 14 to 22 px
  at 1080 width and 0.6 opacity.
- Keep the drift small. A long move shows the filled hole, and fills look smeared at full size.
- Write the layer as a pure function of the cut's time, so a join and the beat draw it alike. An SVG `<image>` does
  not hold a Remotion render the way `<Img>` does: wait for the file with `delayRender`, or early frames miss it.

A small drift alone is not enough. A user asked why the planes did not fly and the ships did not explode when the
voice said "the first planes dived in" and "hit all eight battleships". Every action the voice names gets visible
action, still in the paper look:

- Planes: crop the cut-out to its bounding box and fly copies across the frame in screen space, in a loose
  formation (3 planes, each trailing the leader by 0.1 to 0.2 s), nose along the heading, a slight bank, and a
  shadow offset of about 12 % of the plane width. A number ("353 planes") gets a second, wider wave of smaller
  planes. Keep the paths above the caption band.
- An attack shows both sides firing. A user asked where the bombs and the gunfire were in an attack with planes and
  tears. Drop a cut-out bomb onto every tear the planes cause: seen from above it shrinks from about 2.6 to 0.6 times
  its size over 0.2 to 0.3 s, accelerating, while its shadow slides in under it, and it lands on the blast frame.
  The bomb is a real photo, never drawn: a user called the drawn bomb ugly and fake. Cut a museum photo of the
  period bomb (OpenCV GrabCut from its box, since grey paint shades from white to black and no threshold holds;
  then drop warm wood pixels of the stand), turn it nose down, and give it a cream rim. An ordnance manual plate
  reads as a diagram, not a bomb. Place it in the print's own coordinates so it lands on the hull. The defenders fire
  back in the sky layer: tracer streams (rows of cut orange paper slivers, about 40 by 12 px at 1080 width, racing up
  a line from the frame edge toward the planes) and flak bursts (dark torn paper puffs with a small orange torn core
  for 0.2 s, spreading, then shrinking away within about 0.7 s). Flak is gone when its planes leave the frame: puffs
  that hang on an empty sky read as leftover stickers. Size flak to the planes it surrounds, never twice their size.
- Smoke, flak, tracers, ash and bombs are paper too. A user asked for them in the same collage look as the prints.
  Cut each from a torn outline (the hole generator, not a star: alternating corners read as cogs), fill it opaque with
  paper grain multiplied in, edge it with a thin pale rim and a cast shadow, and step it on twos. No blur, no glow,
  no `screen` blend: a blurred puff read as a grey blob, a glowing dash as a laser, a flat orange disc as a sticker.
  Paper never fades out, so end each piece by shrinking it as it drifts.
- Explosions tear the photo open where the ship is: a real hole in the print with an irregular torn outline, a thin
  cream fibre rim (`feTurbulence` displacement) and a scorched brown band outside it. A user asked why a blast
  "through the paper" did not go through: a dark fill only paints a hole. Cut the print itself with a CSS mask (an
  SVG data URI with the hole polygon and the same fibre filter as the rims, so edge and rim line up), so the desk or
  the print beneath shows, and lay a soft shadow of the torn edge inside the hole for depth. Pieces of
  the photo itself (the print clipped to wedges around the hole) fly out over 0.5 s, spin, drop a shadow, land and
  stay. About one piece in five shows its cream back. A soft radial flash (0.1 to 0.18 s, on most hits, never a flat
  disc) and a soot gradient around the hole finish it.
- Blasts come in kinds, and neighbours differ. A user found the same blast every time boring. Mix three: a tear
  (shards fly), a burn (no shards: the hole eats outward from a pinprick over about 0.9 s behind a glowing edge),
  and a plume (a real burst photo, cut by brightness inside a torn oval, pops up out of the hole and sinks back).
  Assign them by hand so no two hits in a row share a kind.
- Fire is rare and restrained. A user called flat flame tongues in every hole fake and said fire should not show
  every time. Pick the fire per hit from its seed: about half the hits only smoulder (an orange burning edge creeps
  round the hole and goes out, the way paper burns), a quarter carry a few small soft flames, the rest are char
  only. Draw flames as narrow teardrops with a vertical gradient (pale yellow base to transparent red tip), blurred,
  broken up by turbulence and added with `screen`, never as flat three-colour fills. Force flames only on the hit the
  story needs burning.
- Random details never repeat. A user noted that fire and tears are random by nature, so no two may look alike.
  Draw every random choice (corner count, outline harmonics, stretch and tilt of the hole, shard sizes and flight,
  flame count, flicker rate, flash) from a hashed random of the seed, such as `fract(sin(seed * 127.1 + i * 311.7) *
  43758.5)`. A sum of sines is smooth in the seed, so neighbouring seeds drew the same shapes. Seeding a flicker as
  `seed + step` made seed 52 replay seed 51 one step late: multiply the seed before adding the step.
  A user rejected stuck-on bursts and asked for ships that tear the photo open at random spots, and Vox's own collage videos
  show violence only with archival stills and red map marks, so the tear is this pack's own design.
- The outline is the whole read. Corners that alternate long and short draw a star, and a frame check called it a
  sticker. Use about 28 corners, each with its own reach (0.75 to 1.0 of the radius) plus a slow 3 and 5 lobe
  wobble around the ring. Flames drawn as concentric star polygons read as a sunburst, and ellipses read as beads.
- Size the hole on screen: at least about 150 px across on a 1080 frame, larger on the hook. A 70 px hole read
  as a sticker at preview size. Smoke tone follows the photo (pale on dark, mid grey on light). Step flames and
  smoke on twos (12 fps).
- Read the photo on a grid first and put the hole on a hull, not on smoke the photo already shows.
- Every ship, plane and person print is the one it names, photographed in the period. A grid of eight battleships
  used one Arizona photo eight times, and the hero Arizona was a 1930 photo taken before her rebuild, with the wrong
  masts for 1941. A user asked for sources nobody can pick holes in. Take the lead photo of each ship's Wikipedia
  article or a dated NHHC, NARA or Navy photo from Commons, check its date against refits (Kaga before 1935 had three
  flight decks), record the exact file in the bake script and the credits, and order the grid so the prints that sink
  are the ships that sank.
- A count of losses is a grid of small prints of the ship, not a typed list: eight battleship prints land in a fast
  run, each tears in a chain 0.07 s apart, and the sunk ones heel over 30 degrees or more, drop, shrink by about
  15 % and darken. A tilt of 15 degrees and a light tint read as "damaged", not "sinking". Darken only the photo
  inside the paper border: a whole sheet darkened read as a stray dark slab.
- Parallax sells the depth of an attack while the camera moves. A user asked for parallax and stronger technique.
  Give the shot's camera to depth layers: a layer at depth d scales by (zoom now / zoom at anchor)^d and slides d
  times the board's slide, and shows exactly as laid out at its anchor time, so place its children for that moment.
  The sky (planes with the flak and tracers around them, one layer per formation, anchored mid-pass) sits at about
  1.3. A few charred paper ash flakes sit nearer, at about 1.7, crisp, never blurred: a blurred depth-of-field layer
  brings back the grey blobs. Bombs, tears and smoke roots stay in print coordinates so they land on the hull. Use
  depth only in shots whose camera moves, and never add idle floating layers to a still hold. Check the first frame of
  each shot: a near layer at a 1.3 start zoom scales past 1.4 and can push sprites off the frame.
- Finish the whole cut with one full-frame look under the captions: a user shown an old archive print, newsprint
  halftone and desk-lamp light picked the archive print. It is a warm soft-light paper tone (about 30 %), a soft
  vignette, grain multiplied in and re-seeded on twos, and a few dust specks and the odd hair that live a few frames
  at random places. No gate weave and no exposure flicker: both read as shake. Show such looks side by side on the
  same seconds, since one dark-desk thumbnail hides the difference.
- One blast gets its own layered sound at its frame (C6), each tracer stream a burst of machine gun fire and each
  flak burst a dull, low-passed gun shot, all real recordings. Pick period-right sources when you can (a Browning
  burst for the American defenders). A falling bomb gets no whistle: a user heard both a synthesized and a recorded
  whistle as a cartoon. Give the drop only a light, low-passed rush of air under the voice, ending on the blast. Blasts less than 0.5 s apart get short boom and rumble tails, and a
  long engine or swarm rumble under them is high-passed at about 300 Hz. Otherwise the lows stack into one wash, and
  every cue after it is flagged weak on a phone.

### C5b. No empty meaningful moment

The hook keeps a fast pace, and so does the rest of a Short: in the first 5 s something new lands or moves about
every 0.4 to 0.6 s (planes cross, the photo tears twice, a portrait, a second photo, a pen ring). A user asked for
a fast, dense run of animation and noted that a Short keeps it to the end.

When the voice names a side, a winner, a number or a loss, put it on the page. A user asked for the flag on "on
paper, Japan won" even though the claim turns out false: show the claim, then answer it.

- A side or a country: the official flag of the period, exactly as specified, printed like every other sheet so it
  tears, ages and casts a shadow. Check which spec was in force in the story's year: the Hinomaru of 1870 to 1999
  (Proclamation No. 57) is 7 high by 10 wide with a disc of 3/5 the height shifted 1/100 of the width toward the
  hoist, while the centred 2:3 flag is the 1999 law's. A user caught the modern flag in a 1941 story. The Rising Sun
  ensign was the navy's flag, never the national one. The US flag of 1941 and 1942 has 48 stars. Never draw on a national flag, never strike it through, and never
  invent a variant. A user rejected a struck-out flag as made-up and asked for the real flag. To answer a false claim,
  slide the flag out and show the evidence that refutes it.
- Pick the pen mark by what it means, and vary it across the cut. A user found a cut with eight rings and one arrow
  samey. Use the ring for "this one" at most twice. Use an X for a target or a loss (a run of X marks on the ships
  sunk in the payoff), and a pressed dot where a route starts. Point at a small spot on a big map with a curved arrow
  from empty paper. Put a question mark on a wrong guess, tally strokes for a count (one per item, as each is hit),
  a dashed box round something left untouched, and a highlighter on printed labels. Count the marks per kind before
  the preview: no kind more than three times unless it is a deliberate run. Never draw on a national flag.
- Prefer an object to text. A user asked for as little text as possible and for objects that show the idea instead.
  Show a count as repeated prints, a delay as a tear-off calendar whose leaves fly off, a
  verdict as a red rubber stamp that lands with an overshoot, a person as their portrait. Keep captions as the only
  running text.
- Real people fill gaps and carry the story: the commanders and the people the voice names, as public-domain
  portraits from Wikimedia Commons, cut out as prints that slide in on their line. A solo portrait reads; a group
  photo did not read as one person at 200 px. The viewer knows only what the voice says and the screen shows, so a
  face needs its name: a small typed slip under the print (name, and a two- or three-word role when the voice does
  not give it), kept clear of the captions through the camera move. When the voice names a country, not a person,
  show its flag on the word: a user could not tell who an unnamed admiral was on "for Japan".
- A desk prop (a fountain pen, a ruler) belongs to one scene and lies on the board beside that scene's prints, so it
  moves and scales with the camera. A pen pinned to the screen showed in every scene and through every zoom, and a
  user called it irrational. Keep it whole in frame and off the papers, and give it a colour that stands off the desk:
  a black pen on a dark desk disappeared. A red pen beside red rings also says who drew them.
- Ink stays on paper. A user pointed out that a pen ring or ink mark past the paper edge stains the desk, which
  nobody draws on. Clip every pen line, ring and highlighter to the paper area of the sheet it was drawn on, size
  rings to fit inside it, and put a stamp wholly on one sheet.
- Keep every stamp, tag and calendar above the caption band in the last frame of its beat, and bring it in from the
  side, not up through the captions. A tear-off calendar tears a fixed number of leaves (about 14) at ease-in times,
  each taking a clump of days, keeps at most three in the air, and draws every leaf from its tear until it has left
  the frame. Leaves derived per frame from a rounded day count popped in and out and doubled.

### C6. Sound for the collage

- Every visible paper event gets its own sound at its frame: a slide lands about 0.1 s after the sheet starts
  (where it looks settled), an unfold plays from the start of the flap, a typed line gets a typewriter slice as
  long as the line, a pen strike gets a short pencil stroke, a highlight a marker squeak. Joins get a soft whoosh.
- Build the cue list by script from the scene's own times (`openAt`, `typeAt`, `strikeAt`, join starts), never by
  ear, so a retimed beat moves its sound too.
- Attack beats: a propeller pass for each formation that flies, and for each tear a layered blast: a sharp crack
  that a phone can play (a fireworks bang has about 75 % of its energy above 200 Hz), a far rumble under it, a paper
  rip for the tear, and only a little of a sub boom. A distant-bomb recording has almost nothing above 200 Hz:
  played loud it flagged WEAK ON PHONE on every blast and ate the loudness budget, so keep it about 28 dB down.
  A run of tears gets a run of cracks from different slices.
- Background beds make the world: sea and gulls in the harbour, open sea under the route, radio hiss at the radar,
  plane engines in the attack, fire after the hits, a working navy yard under the repair. Each bed starts and
  stops with its shot, fades in and out over about 0.6 s, and goes in its own `bed` stem in `mix.json`, about 15 LU
  under the voice. A user called the cue-only track too thin. Pick beds by file name and
  the listen sheet, CC0 first (BigSoundBank via `fetch_bigsoundbank.py`).
- Repeats of one recording take the next pitch step and a different slice of long recordings. Mix with
  design-sound `mix.py` and keep the voice first.

### D. Check

- Freeze check: `ffmpeg -i cut.mp4 -vf freezedetect=n=0.0008:d=0.5 -f null -` must report no freeze. The hold
  boil (C4) hides freezes from this check: run it on a render with the boil off, or check holds by eye.
- Camera check: run `measure_motion.py` and `style_profile.py` on your own render and compare move lengths and
  speed peaks with the reference profile. Add `--max-run 3` to fail when more than three camera moves in a row
  share one gesture. The gesture metric does not see repeated element entrances: list each beat's entrance and
  join and check that no two neighbours match.
- Jump check: `watch-video/scripts/pop_check.py cut.mp4 --cuts <hard cut times>` must report nothing. Render the
  checked cut with `--concurrency=1`: parallel tabs gave black and stale frames on this heavy page. If a jump is
  still reported, render stills around it. Stills that change smoothly mean a renderer fault. A jump in the stills
  is a paper that appears or vanishes: fix it in the scene. Two causes seen: a lift whose sheet still showed a
  corner when the join ended, and SVG gradient ids repeated in two copies of one sheet (use `useId`).
- When the stills change smoothly and the video still jumps, compare each video frame with the still of the same
  frame: the frames that differ show what the video drew wrong. Two renderer faults seen, both only in video
  renders: `backface-visibility: hidden` culled the front face of a 3D flap for the last frames of every unfold
  (the top half vanished, then popped back), so render one face at a time, picked from the angle; and an idle SVG
  filter whose seed kept stepping redrew the page and made a folding sheet jump on alternate frames, so step a
  boil seed only while it boils.
- Render frame strips around every entrance and join (stills at 0.1 s steps), because single stills cannot show
  a stutter or a blank sheet mid-transition.
- Read the chart labels you mark from a gridded copy before you place a ring or a highlight, and mark only what
  the voice-over says. A chart that does not show the named things (all eight ships, the fuel tanks) is the wrong
  chart for that mark. Use a typed list instead.
