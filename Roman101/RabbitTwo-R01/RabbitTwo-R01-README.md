# 蓝波兔 Rabbit Two • R01
Editable Blender 5.2 reconstruction candidate of Roman City mascot 17. The rectangular cyan plush body, asymmetric positive/negative eye embroidery, mint forehead and ECG patches, ivory cheeks/fangs, blue limbs, and dual fuchsia pixel cushions are editable separately. The antenna stalks and limbs are curved cloth meshes rather than rigid primitives. The landings of the soles are planar; the underside is not reconstructed from a physical photo. The dark ECG trace is authored as a separate 3D embroidery curve, readable even with the fibers hidden. Pile curves are hidden in viewport by default and visible in render.

## Reference hierarchy
1. [Official studio costume photo](https://www.sina.cn/news/detail/5251697153671887.html), row 9 left. Primary evidence for the cloth texture and visible front identity. The body is slightly rotated and the raised pose and frame occlude parts of the outlines. No quantitative alignment to an uncontrolled camera is claimed.
2. [Official studio ID card](https://www.sina.cn/news/detail/5187681327777075.html), official front / rear / side drawing. Used to organize main proportions and plausible thickness and to infer the side/back motifs and leg decorations. It is not a second independently photographed physical costume.
3. [First-impression physical clip](https://www.bilibili.com/video/BV1SCixB1EAo/?p=18) is listed as a follow-up reference; do not treat it as verified unless actual frames have been inspected and notes updated.
4. The available 11-page private PDF extract was inspected by the team; it did not cover Rabbit Two. No images from it are embedded or published.

## QA and reproduce
- Candidate matches the principal distinctive motifs; reference proportions estimated from the unobscured ID-card front with the physical silhouette taking precedence. Design-card-only details live in a separately togglable collection.
- Four fixed orthographic studio cameras support front, three-quarter, side, rear review. No matched physical source camera, independent physical holdout, or measured costume dimensions; photo acceptance is **not passed**.
- Dependencies: Blender 5.2; no image textures or linked libraries. Front faces negative Y, Z-up. Keep all five collections if staging and excluding lights/cameras as needed; the mascot itself is collections 01–04.
- Rebuild: `blender -b -t 4 --python-exit-code 1 -P build_rabbit.py`.
- After rebuilding: `blender -b RabbitTwo-R01.blend -t 4 --python-exit-code 1 -P render_review.py`.
