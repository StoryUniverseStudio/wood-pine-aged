# Aged pine: notes for AI agents

Old pine boards for Blender and Cycles: a worn floor, grey weathered siding, and wood that is grey outside and brown inside. There are no models here. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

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
- **The colour of cut ends** is matched to the boards by `CUT_ENDS` in `make.py`, before the ageing.
- **Node groups:** `Wood age` does the ageing. `Varied grain` shuffles the wood and places the knots. Knot positions in the source picture are listed in `KNOTS` in `make.py`, so change them if you change the picture.
- **Variation comes from Object Info > Random,** so it changes if an object is renamed.
- **The pictures are linked** from [Pine wood](https://github.com/StoryUniverseStudio/wood-pine). Keep that folder beside this one.

## Change it

The script is `wood-pine-aged/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Look at it close up and from a few metres away.
