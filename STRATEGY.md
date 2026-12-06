# Strategy — Draw the Cutest Puppy

**The brief, in one line:** a program that draws the cutest puppy it can,
from code alone.

## The approach

1. **The program is the artist.** The entry is a small signed-distance
   rasteriser in pure Python (no dependencies): every shape — ear, eye,
   tennis ball — is a distance field, anti-aliased at the edge, layered
   on a gradient background, and written out as a deterministic PNG.
   Two runs produce byte-identical files.
2. **Three puppies, one winner.** Three scenes were built and rendered
   locally: a golden puppy on grass with a tennis ball, a white puppy at
   the beach with a starfish, and a chocolate puppy on a rug with a rope
   toy. They were compared on charm per pixel: the golden won — the
   warmest palette, a puppy caught mid-play with one paw raised, and the
   tennis ball for scale and story.
3. **Cuteness is engineering.** The winning scene stacks the proven
   signals: oversized glossy eyes with double highlights, floppy ears, a
   spot behind one eye, tongue out, raised happy brows, blush, and a
   wagging tail — each one a deliberate shape in the code, not an
   accident.

## Why this should win

Anyone can prompt a picture; this entry *writes* one, in code a judge can
read, and the puppy it writes is the one mid-game, mid-wag, mid-joy —
the exact moment a real puppy is at its cutest.
