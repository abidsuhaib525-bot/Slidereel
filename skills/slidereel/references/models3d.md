# 3D models: a real object as the deck's protagonist

PowerPoint 365 / 2019+ can hold a real 3D model (`.glb`) and **morph** it: same name on the next slide,
and the camera orbits, tilts and zooms smoothly. Use this when the topic *is* an object you could turn
in your hands: a product, a device, an organ model, a vehicle, a building, an animal, an artefact. Kit:
`model-orbit` (family `object`). Low-level: `scripts/model3d.py`.

## 1. Getting a model (ask first, at intake)
1. **The user has one:** `.glb` only. If they have `.fbx`, `.obj`, `.blend`, `.usdz` or `.gltf`, ask
   them to export `.glb` from Blender (File → Export → glTF Binary).
2. **Khronos sample models** download reliably: `python3 model3d.py samples`, then `fetch <Name>`
   (Fox, Duck, Avocado, DamagedHelmet, FlightHelmet, Lantern, WaterBottle, BoomBox, ToyCar,
   SheenChair, ABeautifulGame, AntiqueCamera, CesiumMilkTruck…). Each model has its own licence
   (CC0 / CC-BY / others); the script prints it. Say it to the user.
3. **Other sources** for a topic-specific model: Sketchfab (filter Downloadable + glTF), Poly Pizza
   (CC0 low-poly). Search or suggest 2–3 candidates with their licence, and download only after the
   user confirms. A site that needs a login means the user downloads it and sends the file.
4. Check it: `python3 model3d.py info model.glb` shows size, triangles, textures and whether it is
   draco-compressed. Keep models under ~10 MB: the deck embeds one copy per slide.

## 2. Camera language (the kit applies these automatically)
| shot | frame | rotx | when |
|---|---|---|---|
| establishing / beauty | L, centred (~720–760 px) | 5–8 | cover, closing |
| close-up backdrop | XL (~1900 px), cropped by the frame, text over a scrim | 0–5 | feature highlight, quote |
| side profile | M (~600–820 px), one side | 0 | form, silhouette |
| bird's eye | M | 25–35 | structure, overview |
| low angle | L, bleeding off an edge | −15 to −25 | power, drama |
| over-the-shoulder | S (~400 px) in a corner | 10 | data-heavy slides |

- **Orbit** (`roty`) one direction only, 30–90° per step (less looks like jitter, more disorients),
  180–360° across the deck.
- **Tilt** (`rotx`) between −25 and +40°, changing by at most ~20° per step.
- **Size contrast:** the next frame's area is ≥ 1.5× or ≤ 0.67× the previous one. Never two similar sizes
  in a row.
- **Never repeat a layout pattern** on consecutive slides (centred, backdrop, right, bleed, corner, left).
- **Characters and animals are never cropped** (`"character": true`): use size and tilt for rhythm
  instead of bleed.
- Text never overlaps the model frame (gap ≥ 50 px), except the backdrop shot, which has a scrim.

## 3. Build rules
- Add the model **fresh on every slide** with the same name (`add_model3d(s, "!!model", …)`). Never copy
  slide XML that already contains a model; PowerPoint deletes duplicated models when it repairs the file.
- One hero model per slide. `check_deck` warns about more than one, about renamed models, about
  flat camera moves and about jumps over 90°.
- Previews: LibreOffice/Google Slides show a still image, which `model3d.py` renders from the mesh in the
  same pose. In PowerPoint the model is live 3D and morphs.
- Plan JSON: `{"kit": "model-orbit", "data": {"model": "DamagedHelmet", "title": "…",
  "shots": [{"title": "…", "body": "…"}], "character": false}}`. `model` can be a path, an image-plan
  slot or a sample name.

Ported from OfficeCLI (Apache-2.0): the am3d XML structure, the bounding-box centring and the camera
rules. See `NOTICE.md`.
