# Stage R03 · FOH review

Candidate only. Includes Stage R02’s small-console side facade and corrects one ground antenna on the FOH signal rig. The dish, rim, spokes, base and braces move as one assembly; height and the surrounding towers are unchanged. Center projection error fell from about 43 px in both evaluation views to 15.2 and 9.1 px. Remaining issues: whole signal cluster, rooftop dish spacing, opposite face graphics, and desktop orbit performance. No source photographs or Blender binary are committed here; full binary delivered separately.

Run this from the Stage R02 review blend using Blender 5.2:

```sh
blender -b Tomorrow-Arc-Stage-R02-FOH-Review.blend --python-exit-code 1 --python signal_candidate.py -- Tomorrow-Arc-Stage-R03-FOH-Review.blend
```

Binary SHA-256: `afa0d596e298dca0f96b17f53be65649ca79e2da69599f45153fad29b9127177`.
