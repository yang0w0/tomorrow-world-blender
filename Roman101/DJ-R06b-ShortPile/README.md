# 动磁哒磁 · R06b short-pile material revision

Editable material review candidate, built on the verified DJ R05b selected baseline. All 64 original mesh geometry hashes match after reopening. No proportions, placements, or face designs were changed. Existing leg pile retained; added 94,841 short surface-attached fibres in 19 editable render-only curve objects, reduced specular response, and controlled coloured sheen to preserve the original palette. Front, detail, side and rear were rendered in Blender 5.2; identical virtual front/detail camera before and after used for material review. The physical photo was material guidance only, not a calibrated geometry validation. No private reference images, PDFs, or crops are included.

Model SHA256: `6917f9e9c9768eba1f2a8b37facaf3099af0b25f674315d2fe34f383da64081f`.

To reproduce, place the unchanged `DJ-R05b-PDF-Editable.blend` from the root of this branch next to the script. Run Blender 5.2 in background with the baseline and `--python refine_short_pile.py`. `verify.py` checks original mesh hashes, new fibre count and privacy; `render_compare.py` renders identical virtual camera comparisons.
