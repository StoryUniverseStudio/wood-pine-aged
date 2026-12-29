# Aged pine: notes for AI agents

Old pine boards for Blender and Cycles: a worn floor, grey weathered siding, and wood that is grey outside and brown inside. There are no models here. `README.md` explains it to people. This file covers what you need to use or change it.

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Aged pine.blend", link=True, relative=False) as (src, dst):
    dst.materials = ['Worn pine', 'Weathered pine', 'Half-weathered pine', 'Indoor pine']
material = dst.materials[0]
```

## What to rely on

- **Materials:** **Worn pine**, **Weathered pine**, **Half-weathered pine**, **Indoor pine**. The names are the same in every file.
- **UVs:** it reads a UV map called `UVMap`, where 1 unit is 1 metre.
- **Optional point attributes, 0 to 1:** `wear`, `cavity`, `grime`, `weather`, `soot`.
- **End grain:** each name also exists with ` end grain` on the end.
- **The colour of cut ends** is matched to the boards by `CUT_ENDS` in `source/build.py`, before the ageing.
- **Node groups:** `Wood age` does the ageing. `Varied grain` shuffles the wood and places the knots. Knot positions in the source picture are listed in `KNOTS` in `source/build.py`, so change them if you change the picture.
- **Variation comes from Object Info > Random,** so it changes if an object is renamed.
- **The pictures are linked** from [Pine wood](https://github.com/StoryUniverseStudio/wood-pine). Keep that folder beside this one.

## Change it

1. Edit `source/build.py`. It makes every file here, so don't edit the `.blend` files by hand.
2. Get what it needs with `asset_tool.py fetch wood-pine-aged --build`, then rebuild:
   ```
   blender -b --factory-startup --python-exit-code 1 -P source/build.py
   ```
3. Test it on a model, close up and from a few metres away.

- Keep the material and attribute names the same, because other scenes use them by name.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
