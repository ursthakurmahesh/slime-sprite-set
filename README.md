# Slime character refinement and sprite set

A refined version of the QuadB slime, animated as engine-ready sprite strips.

Nothing here is hand-painted. Every frame is drawn by `build_sprites.py`, so the set is
reproducible: change a parameter, run the file, and the frames, strips, GIF previews and
manifest are rebuilt.

## What is in the folder

| File | What it is |
| --- | --- |
| `frames/idle_00.png` … `idle_07.png` | idle loop, individual frames, 128×128, transparent |
| `frames/hop_00.png` … `hop_07.png` | hop cycle, individual frames, 128×128, transparent |
| `idle_strip.png`, `hop_strip.png` | horizontal strips, frames left to right, 1024×128 |
| `idle.gif`, `hop.gif` | previews at the intended timing |
| `manifest.json` | frame size, pivot, frame counts, fps, loop flags, palette |
| `shadow_strip.png` | optional ground shadow, separate from the character frames |
| `comparison.png` | the original game screenshot beside the refined idle frame |
| `build_sprites.py` | the generator |

## What was kept, and what changed

Kept, because the brief says these define the character:

- the rounded, gooey blob silhouette, wider than it is tall;
- the near-black body colour family;
- the face: two white eyes, same spacing, same angry expression.

Changed, with a reason each:

- **Proportions.** The original sits low and wide with its widest point at the ground. The
  refined version keeps that ratio but pulls the top in slightly so the outline reads as a
  blob rather than a dome, which is easier to squash without the corners pinching.
- **Base.** The bottom is rounded rather than cut flat, and a soft contact shadow is baked
  into each frame so it sits on the ground instead of floating.
- **Shading.** A vertical gradient from a lighter charcoal at the top to near-black at the
  base, a rim light on the upper right and one specular highlight on the upper left. The
  original's shading is flat with a single broad highlight.
- **Eyes.** Same shape language (white crescents, sharp inner points) but tilted so the inner
  ends sit lower, which is what makes the face read as angry at 128 px.
- **Outline weight.** None. The original has no outline; a hard outline would fight the
  shading at small sizes, so the silhouette is carried by the gradient and the rim light.

## Animation

- **Idle:** 8 frames, 9 fps, looping. A single breath: squash 6% wider and 7% shorter, then
  stretch back through the middle of the cycle. The eyes move with the body because they are
  drawn into the same frame, not layered separately.
- **Hop:** 8 frames, 11 fps, looping. Crouch, launch, rise, apex, fall, touchdown, land squash,
  recover. Vertical travel is baked into the frames, so it plays in place; an engine that wants
  the travel in code can strip the offset using the pivot in `manifest.json`.

Pivot is bottom-centre at (64, 112) on a 128×128 frame, which is where the character meets the
ground in every frame.

## Importing

The strips are plain RGBA PNGs on transparency, so they drop into Unity as a Sprite (Multiple)
with the sprite editor's automatic slice, or into any 2D engine that takes a horizontal strip.
`manifest.json` carries the numbers if the engine wants them from data.

## Honest note on quality

This is clean, consistent and engine-ready, and it keeps the silhouette, palette and face of
the original. It is also procedural: the shading is simple, there is no inner bubble or drip
detail, and the expression range is one face, because the brief asks for a character that reads
at small sizes rather than a fully expressive one. A hand-drawn pass would beat it on charm.
