# Aged pine

Old pine boards for Blender and Cycles: a worn floor, grey weathered siding, and wood that is grey outside and brown inside.

This repository has materials only, with no models.

![Indoor, worn and weathered boards](images/preview.jpg)

## Files

| File | Textures |
|---|---|
| `Aged pine.blend` | 8K, for close-ups |
| `Aged pine - 4K.blend` | 4K, for normal shots |
| `Aged pine - 1K.blend` | 1K, for backgrounds |

## What it needs

The pictures stay in [Pine wood](https://github.com/StoryUniverseStudio/wood-pine), so that folder has to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/wood-pine-aged
python3 asset-format/asset_tool.py fetch wood-pine-aged
```

## How to use it

1. Link or append the material you want:

| Material | For |
|---|---|
| **Worn pine** | Floors people have walked on for years |
| **Weathered pine** | Outside walls, fences and sheds |
| **Half-weathered pine** | Window and door frames, weathered only where you say |
| **Indoor pine** | Trim and shelves that have stayed indoors |

2. Give your model a UV map called `UVMap`, scaled so that 1 UV unit is 1 metre.

Each has a matching **end grain** material, such as **Worn pine end grain**, for cut ends. [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) already has the right UVs.

**Knots don't repeat.** Each board is built from clear wood, shuffled. Then knots are placed one at a time, with their own size and position. Every object is different, even copies of the same model. To have more or fewer, append the material and change **Knots** on the **Varied grain** node.

**For Half-weathered pine,** give your model a point attribute called `weather`: 0 indoors and 1 outdoors.

![A worn floor](images/floor.jpg)

![Weathered siding, and a window frame](images/outside.jpg)

### Optional: wear and dirt

If your model has these point attributes, from 0 to 1, the material responds to them. Without them, it looks clean.

| Attribute | Shows |
|---|---|
| `wear` | Rubbed places |
| `cavity` | Dark cracks and joints |
| `grime` | Dirt |
| `weather` | Half-weathered pine only: where rain and sun reach |
| `soot` | Smoke stains |

**To change how old it looks,** append it and change **Grey**, **Tone**, **Dirt**, **Streaks** and **Raised grain** on the **Wood age** node.

Made and tested in Blender 5.3 with Cycles. Older versions haven't been tested.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures below come from [Pine wood](https://github.com/StoryUniverseStudio/wood-pine). The ageing uses no images.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.3:** now lists Pine wood 1.0.3. The Blender files are the same
- **1.0.2:** the script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The materials are the same
- **1.0.1:** cut ends match the colour of the boards, and are a little darker. They were too yellow before
- **1.0.0:** first version
