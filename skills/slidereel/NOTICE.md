# Notices

## OfficeCLI morph-ppt / morph-ppt-3d (Apache License 2.0)
Copyright 2026 OfficeCLI (https://OfficeCLI.AI), https://github.com/iOfficeAI/OfficeCLI

Parts of SlideReel are derived from OfficeCLI's `skills/morph-ppt`, `skills/morph-ppt-3d` and
`src/officecli/Handlers/Pptx/PowerPointHandler.Add.Model3D.cs` (also redistributed in the
`lidge-jun/cli-jaw-skills` and `gerald-ica/opencode-config-snapshot` repositories):

- `scripts/model3d.py`: the PowerPoint 3D-model XML (am3d:model3d with camera, trans, raster,
  viewport and lights), the GLB bounding-box centring, and the meter-per-model-unit and camera-distance
  formulas, ported from C# to Python. The mesh preview renderer is original.
- `references/models3d.md`: the camera-language and layout rules for 3D models, adapted.
- `references/morph_craft.md`: morph discipline rules (scene/actor/content roles, ghost
  re-parking, spatial-variety thresholds, staggering via keyframes, rhythm, opacity layers,
  contrast formula, narrative structures), adapted and rewritten for this skill.
- `references/style_worlds.md`: a distilled index of the 51 visual styles in OfficeCLI's style library
  (moods, palette seeds, signature gestures). No build scripts or coordinates were copied.
- `scripts/ambient.py` and `kits/library_kits.py`: the deck-wide scene-actor idea, the Swiss block
  reflow and the 3D camera choreography, re-implemented for morphkit.

Licensed under the Apache License, Version 2.0: http://www.apache.org/licenses/LICENSE-2.0.
Changes: translated from the OfficeCLI CLI workflow to python-pptx/morphkit, merged with this
skill's own kits and QA, and rewritten.

## Fonts
Bundled and downloaded fonts are Google Fonts under the SIL Open Font License 1.1 or Apache 2.0.
Licences ship inside `assets/fonts/` and in each deck's `Fonts.zip`.

## Icons
Lucide icons (ISC licence).

## 3D sample models
Khronos glTF-Sample-Assets are downloaded on demand, never bundled. Each model has its own licence,
which `model3d.py samples` prints.

## Gallery images
The fox shown in `docs/images` is the Khronos glTF sample "Fox". The model is by PixelMannen (CC0);
rigging and animation are by tomkranis, and glTF conversion by AsoboStudio and scurest (CC BY 4.0).
